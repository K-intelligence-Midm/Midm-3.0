"""Local browser interface for the daily sales pilot."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from time import monotonic
from uuid import uuid4

from flask import Flask, Response, abort, render_template_string, request, send_from_directory, stream_with_context

from pilot import REPORT_LAYOUTS

SRC = Path(__file__).resolve().parent
ROOT = SRC.parent
SAMPLES = ROOT / "samples"
RUNS = ROOT / "runs" / "web"
app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

PAGE = """
<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Sales Pilot · 믿:음 K 3.0 Pro</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#edf4f2;color:#17354a;font:16px/1.6 system-ui,sans-serif}
main{max-width:960px;margin:auto;padding:36px 20px}header{background:#123842;color:white;padding:24px;border-radius:14px}
h1,h2{margin:0}header p{margin:6px 0 0;color:#dcece9}form,section{padding:22px;background:white;margin-top:16px;border-radius:14px}
label{display:block;margin-bottom:14px}input[type=file],input[type=date]{display:block;margin-top:5px}
button{border:0;border-radius:9px;padding:10px 18px;color:white;background:#087f73;font:inherit;cursor:pointer}
button:disabled{opacity:.65}a{color:#08665e}iframe{width:100%;height:620px;margin-top:16px;border:1px solid #dde9e6;border-radius:8px}
.table-scroll{overflow-x:auto}.chart-plan{width:100%;border-collapse:collapse;font-size:14px}
.chart-plan th,.chart-plan td{text-align:left;padding:10px;border-bottom:1px solid #dde9e6;vertical-align:top}
.chart-plan th{background:#edf4f2}.chart-plan td:nth-child(2){min-width:130px}.chart-plan td:nth-child(3){min-width:145px}
.chart-grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(195px,1fr));gap:12px}
.chart-grid img{width:100%;display:block;border:1px solid #dde9e6;border-radius:8px}.chart-grid figure{margin:0}
.error{color:#9a211a}.flow{list-style:none;counter-reset:step;padding:0;margin:14px 0 0;display:grid;grid-template-columns:repeat(4,1fr);gap:9px}
.flow li{counter-increment:step;background:#edf4f2;border-radius:9px;padding:12px;font-size:14px}
.flow li::before{content:counter(step,decimal-leading-zero);display:block;color:#08665e;font-weight:700}
.flow li.active{background:#edf4f2;outline:2px solid #087f73}.flow li.complete{background:#dcefe9}.flow .stage-status{font-weight:700;margin-top:5px}.flow span{display:block;color:#486173;font-size:13px}.hint{margin:5px 0 14px;color:#486173}
.form-grid{display:grid;grid-template-columns:1.5fr 1fr;gap:12px}.downloads{display:flex;flex-wrap:wrap;gap:8px;margin-top:10px}
.downloads a{background:#edf4f2;padding:5px 10px;border-radius:7px}
@media(max-width:680px){.flow{grid-template-columns:repeat(2,1fr)}.form-grid{grid-template-columns:1fr}}

</style></head><body><main>
<header><h1>산업용 소모품 일일 매출</h1>
<p>믿:음 K 3.0 Pro가 매출 집계값을 바탕으로 차트를 고르고 공유용 보고서를 작성합니다.</p></header>
<section aria-labelledby="workflow"><h2 id="workflow">보고서 생성 흐름</h2>
<ol class="flow">
<li><b>차트 선택</b><span>라인·막대·파이·산점도 중 선택</span></li>
<li><b>차트 생성</b><span>Python으로 개별 PNG 저장</span></li>
<li><b>분석·보고서 구성</b><span>분석과 차트의 배치 결정</span></li>
<li><b>공유 문서 생성</b><span>분석과 차트를 HTML로 저장</span></li>
</ol>
</section>
<form method="post" action="{{ url_for('generate') }}" enctype="multipart/form-data">
<h2>보고서 만들기</h2>
<div class="form-grid">
<label>매출 엑셀 <input type="file" name="excel" accept=".xlsx"><a href="{{ url_for('sample') }}" download>샘플 엑셀 받기</a></label>
<label>기준일 <input type="date" name="date"><small>비워 두면 엑셀의 가장 최근 날짜를 사용합니다.</small></label>
</div>
{% if not has_key %}<p class="hint">보고서를 생성하려면 OpenRouter API 키를 설정한 터미널에서 웹 서버를 시작하세요.</p>{% endif %}
<button type="submit" {% if not has_key %}disabled{% endif %}>보고서 생성</button> <span id="status" role="status"></span>
</form>
<div id="output"></div>
<script>
const form = document.querySelector('form');
const output = document.querySelector('#output');
const status = document.querySelector('#status');
const button = form.querySelector('button');
const stages = [...document.querySelectorAll('.flow li')];
const names = stages.map(stage => stage.querySelector('b').textContent);
const badges = stages.map(stage => {
  const badge = document.createElement('span');
  badge.className = 'stage-status';
  stage.append(badge);
  return badge;
});

function showProgress(completed, done, error) {
  stages.forEach((stage, index) => {
    const active = index === completed && !done;
    stage.classList.toggle('complete', index < completed);
    stage.classList.toggle('active', active);
    badges[index].textContent = index < completed ? '완료' :
      active ? '진행 중' : done && error && index === completed ? '중단' : '대기';
  });
  status.textContent = done ? (error ? '보고서 생성 중단' : '보고서 생성 완료') :
    (names[completed] ? names[completed] + ' 중' : '보고서 저장 확인 중');
}

form.addEventListener('submit', async event => {
  event.preventDefault();
  button.disabled = true;
  output.replaceChildren();
  let completed = 0;
  showProgress(completed, false, false);
  try {
    const response = await fetch(form.action, {method: 'POST', body: new FormData(form)});
    if (!response.ok || !response.body) {
      throw new Error(response.status === 413 ? '엑셀 파일은 10MB까지 업로드할 수 있습니다.' :
        '보고서 생성 요청을 처리하지 못했습니다.');
    }
    const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
    let buffer = '';
    let done = false;
    while (true) {
      const chunk = await reader.read();
      if (chunk.done) break;
      buffer += chunk.value;
      const lines = buffer.split('\\n');
      buffer = lines.pop();
      for (const line of lines) {
        const update = JSON.parse(line);
        completed = update.completed;
        done = update.done;
        showProgress(completed, done, update.error);
        if (update.html !== null) output.innerHTML = update.html;
      }
    }
    if (!done) throw new Error('실행 결과 연결이 끊겼습니다.');
  } catch (error) {
    showProgress(completed, true, true);
    const notice = document.createElement('section');
    notice.className = 'error';
    notice.setAttribute('role', 'alert');
    notice.textContent = error.message;
    output.prepend(notice);
  } finally {
    button.disabled = false;
  }
});
</script></main></body></html>
"""

RESULTS = """
{% if error %}<section class="error" role="alert">{{ error }}</section>{% endif %}
{% if run %}
<section id="results"><h2>단계별 산출물</h2>
{% if charts %}
<h3>1. 믿:음이 선택한 차트</h3>
<div class="table-scroll"><table class="chart-plan">
<thead><tr><th>차트 종류</th><th>제목</th><th>축</th><th>주요 내용</th></tr></thead>
<tbody>{% for chart in charts %}<tr><td>{{ chart.type_name }}</td><td>{{ chart.title }}</td>
<td>{{ chart.axes }}</td><td>{{ chart.purpose }}</td></tr>{% endfor %}</tbody>
</table></div>
{% endif %}
{% if previews %}
<h3>2. 생성된 차트</h3>
<div class="chart-grid">{% for name, title in previews %}<figure>
<a href="{{ url_for('artifact', run=run, name=name) }}"><img alt="{{ title }}" src="{{ url_for('artifact', run=run, name=name) }}"></a>
<figcaption>{{ title }}</figcaption></figure>{% endfor %}</div>
{% endif %}
{% if analysis %}
<h3>3. 믿:음 분석·보고서 구성</h3>
<p>{{ analysis.summary }}</p>
<ol>{% for item in analysis.sections %}<li><b>{{ item.heading }}</b> · {{ chart_titles[item.chart_id] }} · {{ layouts[item.layout] }}
<p>{{ item.text }}</p></li>{% endfor %}</ol>
<p><b>다음 확인</b> {{ analysis.next_check }}</p>
{% endif %}
{% if report %}
<h3>4. 공유 문서</h3>
<iframe title="일간 매출 공유 문서" src="{{ url_for('artifact', run=run, name='daily_brief.html') }}"></iframe>
{% endif %}
<div class="downloads">{% for filename, label in files %}<a download href="{{ url_for('artifact', run=run, name=filename) }}">{{ label }}</a>{% endfor %}</div>
</section>
{% endif %}
"""

ARTIFACTS = {
    "daily_brief.html": "공유 문서",
    "trend.png": "일간 추이 PNG",
    "store.png": "영업거점별 PNG",
    "category.png": "품목군별 PNG",
    "channel.png": "채널별 매출 비중 PNG",
    "quantity.png": "수량과 매출 산점도 PNG",
    "store_change.png": "거점별 증감액 PNG",
    "render_charts.py": "차트 코드",
    "chart_data.json": "차트 데이터",
    "metrics.json": "집계 데이터",
    "analysis.json": "분석·보고서 구성 JSON",
}


@app.get("/")
def index():
    return render_template_string(PAGE, has_key=bool(os.environ.get("OPENROUTER_API_KEY")))


def progress_event(completed, *, done=False, error=None, html=None):
    return json.dumps({"completed": completed, "done": done, "error": error, "html": html},
                      ensure_ascii=False) + "\n"


@app.post("/generate")
def generate():
    if not os.environ.get("OPENROUTER_API_KEY"):
        error = "OpenRouter API 키를 설정한 터미널에서 웹 서버를 시작하세요."
        return Response(progress_event(0, done=True, error=error, html=render_template_string(RESULTS, error=error)),
                        mimetype="application/x-ndjson")
    excel = request.files.get("excel")
    if excel and not excel.filename.lower().endswith(".xlsx"):
        error = ".xlsx 파일을 선택하세요."
        return Response(progress_event(0, done=True, error=error, html=render_template_string(RESULTS, error=error)),
                        mimetype="application/x-ndjson")

    run = uuid4().hex
    workspace = RUNS / run
    workspace.mkdir(parents=True)
    source = SAMPLES / "sample_sales_detailed.xlsx"
    if excel:
        filename = Path(excel.filename).name
        source = workspace / filename
        excel.save(source)
    output = workspace / "output"
    cmd = [sys.executable, str(SRC / "pilot.py"), str(source), str(output)]
    if report_date := request.form.get("date"):
        cmd.extend(["--date", report_date])
    return Response(stream_with_context(stream_report(cmd, output, run)), mimetype="application/x-ndjson",
                    headers={"Cache-Control": "no-store", "X-Accel-Buffering": "no"})


def stream_report(cmd, output, run):
    deadline = monotonic() + 400
    yield progress_event(0)
    completed = 0
    with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True) as process:
        try:
            while True:
                remaining = deadline - monotonic()
                try:
                    _, stderr = process.communicate(timeout=max(0, min(0.4, remaining)))
                except subprocess.TimeoutExpired:
                    if remaining <= 0:
                        process.kill()
                        process.communicate()
                        error = "보고서 생성 시간이 초과되었습니다."
                        completed, html = report_progress(output, run, error=error)
                        yield progress_event(completed, done=True, error=error, html=html)
                        return
                    current, html = report_progress(output, run)
                    if current != completed:
                        completed = current
                        yield progress_event(completed, html=html)
                    continue
                error = None
                if process.returncode:
                    error = stderr.strip().splitlines()[-1] if stderr.strip() else "보고서 생성에 실패했습니다."
                current, html = report_progress(output, run)
                if current != completed:
                    yield progress_event(current, html=html)
                completed, html = report_progress(output, run, error=error, finished=True)
                if not error and completed != 4:
                    error = "최종 공유 문서를 찾을 수 없습니다."
                    completed, html = report_progress(output, run, error=error)
                yield progress_event(completed, done=True, error=error, html=html)
                return
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate()


def report_progress(output, run, *, error=None, finished=False):
    def read_artifact(name):
        try:
            return json.loads((output / name).read_text(encoding="utf-8"))
        except (FileNotFoundError, ValueError):
            return None

    charts = read_artifact("chart_data.json") or []
    previews = [(f'{chart["id"]}.png', chart["title"]) for chart in charts
                if (output / f'{chart["id"]}.png').is_file()]
    analysis = read_artifact("analysis.json")
    report = finished and not error and (output / "daily_brief.html").is_file()
    files = [(name, label) for name, label in ARTIFACTS.items()
             if (report or name != "daily_brief.html") and (output / name).is_file()]
    stages = (bool(charts), bool(charts) and len(previews) == len(charts), bool(analysis), report)
    completed = next((index for index, done in enumerate(stages) if not done), len(stages))
    return completed, render_template_string(
        RESULTS, error=error, run=run if files else None, files=files,
        charts=charts, previews=previews, layouts=REPORT_LAYOUTS,
        chart_titles={chart["id"]: chart["title"] for chart in charts},
        analysis=analysis, report=report,
    )


@app.get("/sample.xlsx")
def sample():
    return send_from_directory(SAMPLES, "sample_sales_detailed.xlsx", as_attachment=True)


@app.get("/runs/<run>/<name>")
def artifact(run, name):
    if not re.fullmatch(r"[a-f0-9]{32}", run) or name not in ARTIFACTS:
        abort(404)
    return send_from_directory(RUNS / run / "output", name)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8779)
