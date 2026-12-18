"""Produce an internal daily sales brief from an industrial distributor's Excel export."""
import argparse
import base64
from collections import Counter
from datetime import date, datetime, timedelta
from html import escape
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

from openpyxl import load_workbook

from extra_analysis import add_extra_analysis
from openrouter_client import ask_model
from prompts import CHART_SELECTION_PROMPT, REPORT_WRITING_PROMPT

ROOT = Path(__file__).resolve().parent
CHART_CATALOG = {
    "trend": {"type": "line", "title": "최근 일간 매출 추이", "dimension": "날짜",
              "type_name": "라인", "axes": "X축 일자 / Y축 매출(만원)"},
    "store": {"type": "bar", "title": "기준일 영업거점별 매출", "dimension": "영업거점",
              "type_name": "가로 막대", "axes": "X축 매출(만원) / Y축 영업거점"},
    "category": {"type": "bar", "title": "기준일 품목군별 매출", "dimension": "품목군",
              "type_name": "가로 막대", "axes": "X축 매출(만원) / Y축 품목군"},
    "channel": {"type": "pie", "title": "기준일 판매 채널별 매출 비중", "dimension": "판매 채널",
              "type_name": "도넛형 파이", "axes": "범례 판매 채널 / 조각 매출 비중(%)"},
    "quantity": {"type": "scatter", "title": "판매 수량과 매출의 관계", "dimension": "영업거점 × 품목군",
              "type_name": "산점도", "axes": "X축 판매 수량 / Y축 순매출(만원) / 색상 품목군"},
    "store_change": {"type": "delta", "title": "영업거점별 전일 대비 매출 증감액", "dimension": "영업거점",
              "type_name": "증감 막대", "axes": "X축 증감액(만원) / Y축 영업거점"},
}


def read_sales(path, report_date):
    sheet_name = "Sales"
    workbook = load_workbook(path, read_only=True, data_only=True)
    daily, stores, categories = Counter(), Counter(), Counter()
    previous_stores, channels = Counter(), Counter()
    pair_quantities, pair_sales = Counter(), Counter()
    channel_complete = quantity_complete = True
    rows = []
    try:
        data = workbook[sheet_name].values
        header = next(data, ())
        fields = [header.index(key) for key in ("date", "store", "category", "sales_krw")]
        channel_index = header.index("channel") if "channel" in header else None
        quantity_index = header.index("quantity") if "quantity" in header else None
        for line, row in enumerate(data, 2):
            if all(value is None for value in row):
                continue
            day, store, category, amount = (row[column] for column in fields)
            try:
                day = day.date() if isinstance(day, datetime) else date.fromisoformat(str(day))
                if not all(isinstance(label, str) and label.strip() for label in (store, category)):
                    raise ValueError
                if type(amount) is not int or amount < 0:
                    raise ValueError
            except (TypeError, ValueError):
                raise ValueError(f"{sheet_name} 시트 {line}행의 날짜, 분류 또는 매출 금액을 확인하세요.") from None
            channel = row[channel_index] if channel_index is not None else None
            quantity = row[quantity_index] if quantity_index is not None else None
            rows.append((day, store.strip(), category.strip(), amount, channel, quantity))
    finally:
        workbook.close()
    if not rows:
        raise ValueError(f"{sheet_name} 시트에 매출 데이터가 없습니다.")
    report_date = report_date or max(row[0] for row in rows)
    previous = report_date - timedelta(days=1)
    for day, store, category, amount, channel, quantity in rows:
        if day <= report_date:
            daily[day] += amount
        if day == previous:
            previous_stores[store] += amount
        if day == report_date:
            stores[store] += amount
            categories[category] += amount
            if isinstance(channel, str) and channel.strip():
                channels[channel.strip()] += amount
            else:
                channel_complete = False
            if type(quantity) is int and quantity >= 0:
                pair_quantities[store, category] += quantity
                pair_sales[store, category] += amount
            else:
                quantity_complete = False
    if report_date not in daily:
        raise ValueError("기준일에 해당하는 매출 행이 없습니다.")
    prior_amount = daily.get(previous)
    total = daily[report_date]
    datasets = {
        "trend": [(day.isoformat(), amount) for day, amount in sorted(daily.items())
                  if day >= report_date - timedelta(days=13)],
        "store": stores.most_common(),
        "category": categories.most_common(),
    }
    positive_channels = [(name, amount) for name, amount in channels.most_common() if amount > 0]
    if channel_complete and len(positive_channels) >= 2:
        if len(positive_channels) > 6:
            remainder = sum(amount for _, amount in positive_channels[5:])
            positive_channels = positive_channels[:5] + [("그 외 채널 합계", remainder)]
        datasets["channel"] = positive_channels
    if quantity_complete and len(pair_quantities) >= 2:
        datasets["quantity"] = [
            {"store": store, "category": category, "quantity": quantity,
             "sales_krw": pair_sales[store, category]}
            for (store, category), quantity in sorted(pair_quantities.items())
        ]
    if prior_amount is not None:
        deltas = [(store, stores[store] - previous_stores[store]) for store in stores.keys() | previous_stores.keys()]
        datasets["store_change"] = sorted(deltas, key=lambda item: (-abs(item[1]), item[0]))
    return {
        "date": report_date.isoformat(),
        "source_sheet": sheet_name,
        "sales_krw": total,
        "previous_sales_krw": prior_amount,
        "day_over_day_pct": round((total / prior_amount - 1) * 100, 1) if prior_amount else None,
        "chart_data": datasets,
    }


REPORT_LAYOUTS = {
    "text_left": "왼쪽에 글, 오른쪽에 그림",
    "chart_left": "왼쪽에 그림, 오른쪽에 글",
    "text_above": "위에 글, 아래에 그림",
    "chart_above": "위에 그림, 아래에 글",
}


def validate_report(analysis, selected):
    if not isinstance(analysis, dict):
        raise ValueError("보고서 구성은 JSON 객체여야 합니다.")
    for field in ("summary", "next_check"):
        if not isinstance(analysis.get(field), str) or not analysis[field].strip():
            raise ValueError(f"보고서 구성에서 {field} 문구가 빠졌습니다.")
    sections = analysis.get("sections")
    if not isinstance(sections, list) or len(sections) != len(selected):
        raise ValueError("보고서에는 선택한 차트마다 섹션이 한 개씩 필요합니다.")
    used = set()
    for section in sections:
        if not isinstance(section, dict) or any(
            not isinstance(section.get(field), str) or not section[field].strip()
            for field in ("heading", "text", "chart_id", "layout")
        ):
            raise ValueError("보고서 섹션의 제목, 분석, 차트 ID 또는 배치가 빠졌습니다.")
        chart_id = section["chart_id"]
        if chart_id not in selected or chart_id in used:
            raise ValueError("보고서 섹션은 선택한 차트 ID를 한 번씩 사용해야 합니다.")
        if section["layout"] not in REPORT_LAYOUTS:
            raise ValueError("보고서 섹션의 배치가 올바르지 않습니다.")
        used.add(chart_id)


def brief(output, source, metrics, charts, analysis, mode):
    cards = "".join(f"<div><small>{label}</small><strong>{value}</strong></div>" for label, value in (
        ("기준일 매출", f'{metrics["sales_krw"]:,}원'),
        ("전일 매출", "자료 없음" if metrics["previous_sales_krw"] is None else f'{metrics["previous_sales_krw"]:,}원'),
        ("전일 대비", "산출 불가" if metrics["day_over_day_pct"] is None else f'{metrics["day_over_day_pct"]:+.1f}%'),
    ))
    charts_by_id = {chart["id"]: chart for chart in charts}
    sections = []
    for index, section in enumerate(analysis["sections"], 1):
        chart = charts_by_id[section["chart_id"]]
        image = base64.b64encode((output / f'{chart["id"]}.png').read_bytes()).decode()
        title = escape(chart["title"])
        figure = (f'<figure><img alt="{title}" src="data:image/png;base64,{image}">'
                  f'<figcaption><span>그림 {index}</span> {title}</figcaption></figure>')
        text = f'<p>{escape(section["text"])}</p>'
        layout = section["layout"]
        content = figure + text if layout in {"chart_left", "chart_above"} else text + figure
        alignment = "side" if layout in {"chart_left", "text_left"} else "stack"
        sections.append(f'<section class="finding"><h2>{escape(section["heading"])}</h2>'
                        f'<div class="panel {alignment} {layout}">{content}</div></section>')
    html = f"""<!doctype html>
<html lang="ko"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>산업용 소모품 일일 매출 보고서</title>
<style>
*{{box-sizing:border-box}}
body{{margin:0;background:#eef4f3;color:#17354a;font:16px/1.65 system-ui,sans-serif}}
main{{max-width:960px;margin:auto;padding:40px 24px}}
header{{background:#123842;color:#fff;padding:28px 32px;border-radius:16px}}
h1{{margin:4px 0;font-size:clamp(24px,5vw,38px)}}h2{{margin:0;font-size:21px}}
.metadata{{display:flex;gap:8px 18px;flex-wrap:wrap;font-size:14px}}
.cards{{display:grid;gap:14px;margin:16px 0;grid-template-columns:repeat(auto-fit,minmax(180px,1fr))}}
.cards div,section{{background:#fff;border-radius:14px;padding:20px}}section{{margin:14px 0}}
.panel{{display:grid;align-items:center;gap:16px;margin-top:10px}}
.text_left{{grid-template-columns:minmax(0,2fr) minmax(0,3fr)}}
.chart_left{{grid-template-columns:minmax(0,3fr) minmax(0,2fr)}}
.panel p,figure{{margin:0;min-width:0}}
strong{{display:block;font-size:24px;font-variant-numeric:tabular-nums}}
small,footer,figcaption{{color:#486173}}
img{{display:block;width:100%;height:auto}}footer,figcaption{{font-size:13px}}
@media(max-width:650px){{.panel.side{{grid-template-columns:1fr}}}}
@media print{{body{{background:white}}figure,section{{break-inside:avoid}}}}
</style><main>
<header>
<h1>산업용 소모품 일일 매출 보고서</h1>
<div class="metadata"><span>기준일 {metrics["date"]}</span><span>{escape(mode)}</span></div>
</header>
<article>
<div class="cards">{cards}</div>
<section class="executive"><h2>주요 실적 요약</h2><p>{escape(analysis["summary"])}</p></section>
{''.join(sections)}
<section class="action"><h2>후속 확인 사항</h2><p>{escape(analysis["next_check"])}</p></section>
<footer>집계 원본 {escape(source.name)} / {escape(metrics["source_sheet"])} 시트 / 원화 매출 합계</footer>
</article>
</main></html>"""
    (output / "daily_brief.html").write_text(html, encoding="utf-8")


def save_json(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("excel", type=Path)
    parser.add_argument("output", type=Path, help="새 산출물 디렉터리")
    parser.add_argument("--date", type=date.fromisoformat)
    parser.add_argument("--offline", action="store_true", help="로컬 렌더링 검증용 예시 응답")
    args = parser.parse_args()
    key = os.getenv("OPENROUTER_API_KEY")
    if not args.offline and not key:
        parser.error("OPENROUTER_API_KEY 환경 변수가 필요합니다.")
    if args.output.exists():
        parser.error("새 산출물 디렉터리를 지정하세요.")
    trace = {"mode": "offline" if args.offline else "openrouter"}
    metrics = read_sales(args.excel, args.date)
    args.output.mkdir(parents=True)
    extra, extra_usage = add_extra_analysis(args.excel, metrics["date"], None if args.offline else key)
    if extra is not None:
        metrics["extra_analysis"] = extra
        if extra_usage is not None:
            trace["extra_analysis_selection"] = extra_usage
    save_json(args.output / "metrics.json", metrics)
    datasets = metrics["chart_data"]
    catalog = {item: CHART_CATALOG[item] for item in datasets}
    if args.offline:
        top_store, store_sales = datasets["store"][0]
        top_category, category_sales = datasets["category"][0]
        change = metrics["day_over_day_pct"]
        summary = f'{metrics["date"]} 매출은 {metrics["sales_krw"]:,}원입니다.'
        if change is not None:
            summary += f" 전일 대비 {change:+.1f}%입니다."
        if extra is not None:
            top = max(extra["groups"], key=lambda group: group["value"])
            measure_label = ("주문 라인 평균 할인율" if extra["operation"] == "mean" else extra["label"])
            summary += f' 추가 분석에서 {top["group"]}의 {measure_label}이 {top["value"]:,}{extra["unit"]}로 가장 높습니다.'
        captions = {
            "trend": summary,
            "store": f"매출 1위 거점은 {top_store}이며 순매출은 {store_sales:,}원입니다.",
            "category": f"매출 1위 품목군은 {top_category}이며 순매출은 {category_sales:,}원입니다.",
            "channel": "기준일 순매출에서 각 채널이 차지한 비중입니다.",
            "quantity": "각 점은 한 영업거점의 한 품목군을 나타냅니다.",
            "store_change": "거점별 기준일 순매출에서 전일 순매출을 뺀 값입니다.",
        }
        analysis = {
            "summary": summary,
            "sections": [{"heading": spec["title"], "text": captions[item], "chart_id": item,
                          "layout": "chart_above" if item == "trend" else "text_left"}
                         for item, spec in catalog.items()],
            "next_check": "영업거점별 매출 변동을 출고 건수와 건당 매출로 나눠 확인합니다.",
        }
        mode = "모델 미호출 · 렌더링 검증"
    else:
        plan, selection = ask_model(key, CHART_SELECTION_PROMPT, {"metrics": metrics, "chart_catalog": catalog}, stage="차트 선택")
        trace["selection"] = selection
        mode = "믿:음 K 3.0 Pro · OpenRouter"
    if args.offline:
        chosen = [{"chart_id": item, "purpose": captions[item]} for item in catalog]
    else:
        chosen = plan.get("charts") if isinstance(plan, dict) else None
    if not isinstance(chosen, list) or any(
        not isinstance(item, dict) or not isinstance(item.get("purpose"), str) or not item["purpose"].strip()
        for item in chosen
    ):
        raise ValueError("차트 선택 결과에 차트 ID와 주요 내용이 필요합니다.")
    selected = [item.get("chart_id") for item in chosen]
    limit = len(catalog) if args.offline else 4
    if (not isinstance(selected, list) or not 3 <= len(selected) <= limit
            or any(not isinstance(item, str) or item not in catalog for item in selected)
            or len(set(selected)) != len(selected)):
        raise ValueError("차트 선택 결과가 올바르지 않습니다.")
    if not args.offline:
        dimensions = {catalog[item]["dimension"] for item in selected}
        types = {catalog[item]["type"] for item in selected}
        if len(dimensions) != len(selected) or len(types) < 2:
            raise ValueError("차트 선택 단계에서 서로 다른 분석 차원과 유형을 골라야 합니다.")
    charts = [{"id": item, **catalog[item], "purpose": choice["purpose"].strip(), "values": datasets[item]}
              for item, choice in zip(selected, chosen)]
    save_json(args.output / "chart_data.json", charts)
    renderer = args.output / "render_charts.py"
    shutil.copyfile(ROOT / "chart_template.py", renderer)
    subprocess.run([sys.executable, str(renderer)], check=True)
    if not args.offline:
        analysis, writing = ask_model(key, REPORT_WRITING_PROMPT, {"metrics": metrics, "selected_charts": [{"id": item, **catalog[item]} for item in selected],
            "layouts": REPORT_LAYOUTS}, stage="분석·보고서 구성")
        trace["writing"] = writing
    validate_report(analysis, selected)
    save_json(args.output / "analysis.json", analysis)
    save_json(args.output / "run.json", trace)
    brief(args.output, args.excel, metrics, charts, analysis, mode)
    print(args.output / "daily_brief.html")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, RuntimeError) as error:
        sys.exit(str(error))
