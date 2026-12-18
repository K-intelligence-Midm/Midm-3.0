# Tutorial · Build a Sales Report with Mi:dm

Use a synthetic sales workbook to see how Mi:dm K 3.0 Pro selects an extra breakdown and chooses charts, and how Python turns the figures and charts into an HTML report. The demo itself has a Korean interface.

## 1. Set up the example

Use Python 3.10 or later. Run these commands from the `tutorial/demo-1-sales-report/` directory.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Set `OPENROUTER_API_KEY` in the environment used to start the app. [OpenRouter API keys](https://openrouter.ai/settings/keys)

## 2. Generate a report from the sample

```bash
python src/web.py
```

1. Open the [local web app](http://127.0.0.1:8779/).
2. Leave the file and date inputs blank and click the report generation button. The app uses `samples/sample_sales_detailed.xlsx` and its latest date, December 8, 2026.
3. In the results section, review the selected charts, rendered images, and report layout. Open the shareable HTML to see the finished report.

## 3. Inspect what the model chose

Each web run writes to `runs/web/<run-id>/output/`.

| File | What to look for |
|---|---|
| `metrics.json` | `extra_analysis.dimension` and `measure` show the selected pair. `groups` contains the breakdown computed by Python. |
| `run.json` | `extra_analysis_selection.id` identifies the selection request. `selection` and `writing` record the requests for chart selection and report writing. |
| `daily_brief.html` | The summary incorporates the additional analysis alongside charts and commentary. |

In one model run, Mi:dm selected **discount rate by product category**. Python computed an average of **7.06%** for safety equipment. The model's selection may vary between runs.

## 4. Change the report date

Set the date to `2026-12-07` and generate another report. Compare the selected pair and computed values with the previous result. To run the same experiment from the command line, specify a new output directory.

```bash
python src/pilot.py samples/sample_sales_detailed.xlsx runs/tutorial-dec07 --date 2026-12-07
```

To check workbook processing and HTML rendering without making a model request, run:

```bash
python src/pilot.py samples/sample_sales_detailed.xlsx runs/tutorial-offline --offline
```

For Korean chart labels, macOS uses Apple SD Gothic Neo when available. On other systems, install Noto Sans CJK KR.

## Follow the requests in the code

1. [extra_analysis.py](./src/extra_analysis.py) sends eligible column pairs and aggregation methods, validates the returned pair, and computes the breakdown.
2. [prompts.py](./src/prompts.py) defines the instructions for selecting an analysis, selecting charts, and writing the report.
3. [pilot.py](./src/pilot.py) sends computed results and chart candidates to the model, then assembles the validated response and chart images.
4. [openrouter_client.py](./src/openrouter_client.py) sets the model ID and JSON response format, and records the request ID and usage.
