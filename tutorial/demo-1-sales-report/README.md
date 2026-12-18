# Hands-on Guide · Build a Sales Report with Mi:dm

**Use case** · A sales team receives a spreadsheet each day and needs to decide what to compare, highlight the results, and share a daily report.

The application gives Mi:dm K 3.0 Pro a set of eligible columns and aggregation methods, computed metrics, and candidate charts. Python reads the workbook locally and computes the breakdown the model selects, then combines the model's analysis and the rendered charts in an HTML report.

## What the model can do

| Task | Inputs to Mi:dm | Model output | Application responsibility |
|---|---|---|---|
| Select an additional analysis | Report date, eligible grouping and measure columns, and aggregation methods | One grouping column and measure pair | Validate the pair and aggregate rows for the report date |
| Select charts | Computed metrics and candidate charts | Three or four chart IDs, their order, and the reason for each choice | Validate the selection and render PNGs |
| Write the report | Computed metrics, selected charts, and permitted layouts | Summary, chart commentary, layout, and a follow-up item | Validate the response and build a self-contained HTML report |

## Walk through a model decision

1. **Give Mi:dm a bounded choice.** Before it sees the additional breakdown, the model receives the report date and eligible column pairs. One candidate is `category` with `discount_rate`.
2. **Use the response to drive a calculation.** For example, if Mi:dm selects discount rate by product category, it returns this pair.

   ```json
   {"dimension": "category", "measure": "discount_rate"}
   ```

3. **Use the calculated result in the report.** Python computes the grouped values, then includes them in the inputs for chart selection and report writing. Mi:dm can use those figures to describe differences in average discount rates across product categories.

## Where to look in the code

- [extra_analysis.py](./src/extra_analysis.py) · Build candidate pairs, validate the model selection, and compute the breakdown.
- [prompts.py](./src/prompts.py) · Prompts for selecting an analysis, selecting charts, and writing the report.
- [pilot.py](./src/pilot.py) · Aggregate sales, render charts, and assemble the report.
- [Run the example](./RUN.md) · Setup and output reference.
