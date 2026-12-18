"""Choose and aggregate a breakdown using supported Sales columns."""

from collections import Counter
from datetime import date, datetime
from math import isfinite

from openpyxl import load_workbook

from openrouter_client import ask_model
from prompts import EXTRA_ANALYSIS_PROMPT

DIMENSIONS = {
    "store": "영업거점",
    "category": "품목군",
    "channel": "판매 채널",
    "delivery_type": "배송 유형",
}
MEASURES = {
    "sales_krw": ("순매출", "원", "sum"),
    "gross_krw": ("할인 전 매출", "원", "sum"),
    "discount_krw": ("할인액", "원", "sum"),
    "discount_rate": ("주문 라인별 할인율", "%", "mean"),
    "quantity": ("판매 수량", "개", "sum"),
}


def add_extra_analysis(path, report_date, key):
    """Return a validated plan and aggregates for the report date, if eligible."""
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        values = iter(workbook["Sales"].values)
        header = next(values)
        date_index = header.index("date")
        columns = {name: header.index(name) for name in (*DIMENSIONS, *MEASURES) if name in header}
        rows = []
        for row in values:
            if all(value is None for value in row):
                continue
            value = row[date_index]
            day = value.date() if isinstance(value, datetime) else date.fromisoformat(str(value))
            if day.isoformat() == report_date:
                rows.append(row)
    finally:
        workbook.close()

    dimensions = {}
    for name, label in DIMENSIONS.items():
        if name in columns:
            items = [row[columns[name]] for row in rows]
            if all(isinstance(item, str) and item.strip() for item in items) and 2 <= len({item.strip() for item in items}) <= 20:
                dimensions[name] = label
    measures = {}
    for name, (label, unit, operation) in MEASURES.items():
        if name in columns and all(
            type(row[columns[name]]) in (int, float) and isfinite(row[columns[name]])
            and 0 <= row[columns[name]] and (name != "discount_rate" or row[columns[name]] <= 1)
            for row in rows
        ):
            measures[name] = {"label": label, "unit": unit, "operation": operation}

    candidates = [
        {"dimension": dimension, "measure": measure}
        for dimension in dimensions for measure in measures
        if dimension not in ("store", "category") or measure != "sales_krw"
    ]
    if not candidates:
        return None, None

    if key:
        plan, usage = ask_model(key, EXTRA_ANALYSIS_PROMPT, {
            "date": report_date, "dimensions": dimensions, "measures": measures, "candidates": candidates,
        }, stage="추가 분석 선택")
    else:
        example = {"dimension": "channel", "measure": "discount_rate"}
        plan = example if example in candidates else candidates[0]
        usage = None
    if plan not in candidates:
        raise ValueError("추가 분석에 사용할 수 있는 열 조합을 선택하세요.")

    dimension, measure = plan["dimension"], plan["measure"]
    totals, counts = Counter(), Counter()
    for row in rows:
        label = row[columns[dimension]].strip()
        totals[label] += row[columns[measure]]
        counts[label] += 1
    operation = measures[measure]["operation"]
    groups = [
        {"group": label, "value": round(totals[label] / counts[label] * 100, 2) if operation == "mean" else totals[label],
         "line_count": counts[label]}
        for label in sorted(totals)
    ]
    return {**plan, "dimension_label": dimensions[dimension], **measures[measure], "groups": groups}, usage
