"""Render the selected charts from chart_data.json."""
from datetime import date, timedelta
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.ticker import StrMethodFormatter

root = Path(__file__).resolve().parent
payload = json.loads((root / "chart_data.json").read_text())
mac_font = Path("/System/Library/Fonts/AppleSDGothicNeo.ttc")
if mac_font.exists():
    font_manager.fontManager.addfont(mac_font)
    plt.rcParams["font.family"] = font_manager.FontProperties(fname=mac_font).get_name()
else:
    plt.rcParams["font.family"] = ["Noto Sans CJK KR", "DejaVu Sans"]

palette = ["#087F73", "#497EAC", "#D28B43", "#8C6DA8", "#66A99F", "#AAB9CC"]
color = palette[0]

for chart in payload:
    chart_type = chart.get("type", "line" if chart["id"] == "trend" else "bar")
    values = chart["values"]
    height = max(2.5, 1 + len(values) * 0.42) if chart_type in {"bar", "delta"} else 3.4
    size = (8.4 if chart_type == "line" else 5.4, height)
    fig, ax = plt.subplots(figsize=size, layout="constrained")
    if chart_type != "scatter":
        labels, amounts = zip(*values)
        amounts = [amount / 10000 for amount in amounts]
    if chart_type == "line":
        by_date = dict(zip(map(date.fromisoformat, labels), amounts))
        first, last = min(by_date), max(by_date)
        dates = [first + timedelta(days=i) for i in range((last - first).days + 1)]
        x = range(len(dates))
        amounts = [by_date.get(day, float("nan")) for day in dates]
        labels = [day.isoformat() for day in dates]
        ax.plot(x, amounts, color=color, linewidth=2.5, marker="o", markersize=5)
        ax.fill_between(x, amounts, color=color, alpha=0.10)
        ticks = sorted(set(x[::2]) | {x[-1]})
        ax.set_xticks(ticks, [labels[i][5:] for i in ticks])
        ax.set_ylabel("만원")
        ax.set_ylim(bottom=0)
        ax.grid(axis="y", color="#E1E9E8")
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    elif chart_type == "pie":
        wedges, _, percentages = ax.pie(amounts, colors=palette[:len(labels)], startangle=90,
                              counterclock=False, autopct="%1.1f%%", pctdistance=0.79,
                              wedgeprops={"width": 0.42, "edgecolor": "white"})
        for wedge, text in zip(wedges, percentages):
            red, green, blue, _ = wedge.get_facecolor()
            text.set_color("white" if 0.2126 * red + 0.7152 * green + 0.0722 * blue < 0.45 else "#17354A")
        ax.legend(wedges, labels, loc="center left", bbox_to_anchor=(0.98, 0.5), frameon=False)
    elif chart_type == "scatter":
        for index, category in enumerate(dict.fromkeys(point["category"] for point in values)):
            points = [point for point in values if point["category"] == category]
            ax.scatter([point["quantity"] for point in points],
                       [point["sales_krw"] / 10000 for point in points],
                       color=palette[index % len(palette)], label=category, s=38, alpha=0.8)
        ax.set_xlabel("판매 수량")
        ax.set_ylabel("순매출(만원)")
        ax.grid(color="#E1E9E8")
        ax.legend(frameon=False, fontsize=8, ncols=2)
        ax.yaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    else:
        delta = chart_type == "delta"
        colors = [color if amount >= 0 else "#C45B54" for amount in amounts] if delta else (
            [color] + ["#80B7B0"] * (len(labels) - 1)
        )
        bars = ax.barh(labels, amounts, color=colors, height=0.55)
        ax.invert_yaxis()
        numbers = [f"{v:+,.1f}" if delta else f"{v:,.1f}" for v in amounts]
        ax.bar_label(bars, labels=numbers, padding=6, color="#17354A")
        if delta:
            span = max(1, max(map(abs, amounts)) * 1.35)
            ax.set_xlim(-span, span)
            ax.axvline(0, color="#9AAEB5", linewidth=0.8)
        else:
            ax.set_xlim(0, max(1, max(amounts) * 1.28))
        ax.set_xlabel("만원")
        ax.grid(axis="x", color="#E1E9E8")
        ax.xaxis.set_major_formatter(StrMethodFormatter("{x:,.0f}"))
    ax.set_axisbelow(True)
    ax.spines[:].set_visible(False)
    ax.tick_params(length=0, pad=7, colors="#486173")
    ax.set_title(chart["title"], loc="left", color="#17354A", weight="bold", pad=14)
    path = root / f'{chart["id"]}.png'
    temporary = path.with_suffix(".png.tmp")
    fig.savefig(temporary, format="png", dpi=170, facecolor="white")
    temporary.replace(path)
    plt.close(fig)
