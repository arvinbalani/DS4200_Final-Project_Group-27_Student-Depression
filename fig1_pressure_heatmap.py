"""
Figure 1 - Academic pressure x financial stress heatmap.

Run from the repository root:
    python scripts/fig1_pressure_heatmap.py

Writes charts/fig1_pressure_heatmap.json, which the website loads.
"""
from pathlib import Path

import altair as alt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "Student_Depression_Dataset.csv"
OUT = ROOT / "charts" / "fig1_pressure_heatmap.json"

# 1. Load + clean
df = pd.read_csv(DATA)
df = df[df["Profession"] == "Student"]  # keep only students

# Both scales should be 1-5; drop the few 0s / NaNs
df = df[df["Academic Pressure"].between(1, 5) & df["Financial Stress"].between(1, 5)]
df["Academic Pressure"] = df["Academic Pressure"].astype(int)
df["Financial Stress"] = df["Financial Stress"].astype(int)

# 2. Aggregate: one row per (pressure, stress) cell
cells = (
    df.groupby(["Academic Pressure", "Financial Stress"])
    .agg(n_students=("Depression", "size"), depression_rate=("Depression", "mean"))
    .reset_index()
)
cells["rate_label"] = (cells["depression_rate"] * 100).round(0).astype(int).astype(str) + "%"
cells["n_label"] = cells["n_students"].map("{:,}".format)

overall_rate = df["Depression"].mean()

# 3. Build the chart
base = alt.Chart(cells).encode(
    x=alt.X("Financial Stress:O", title="Financial Stress (1 = low, 5 = high)",
            axis=alt.Axis(labelAngle=0)),
    y=alt.Y("Academic Pressure:O", title="Academic Pressure (1 = low, 5 = high)",
            sort="descending"),
)

heat = base.mark_rect(stroke="white", strokeWidth=2).encode(
    color=alt.Color(
        "depression_rate:Q",
        title="Depression Rate",
        scale=alt.Scale(scheme="redblue", reverse=True, domainMid=overall_rate, domain=[0, 1]),
        legend=alt.Legend(format="%"),
    ),
    tooltip=[
        alt.Tooltip("Academic Pressure:O"),
        alt.Tooltip("Financial Stress:O"),
        alt.Tooltip("depression_rate:Q", title="Depression Rate", format=".1%"),
        alt.Tooltip("n_students:Q", title="Students", format=","),
    ],
)

# White text on the darkest cells so labels stay readable
text_color = alt.condition(
    (alt.datum.depression_rate > 0.80) | (alt.datum.depression_rate < 0.25),
    alt.value("white"), alt.value("black"),
)
rate_text = base.mark_text(fontSize=15, fontWeight="bold", dy=-7).encode(
    text="rate_label:N", color=text_color)
n_text = base.mark_text(fontSize=10, dy=10).encode(text="n_label:N", color=text_color)

chart = (
    (heat + rate_text + n_text)
    .properties(
        width=430, height=430,
        title=alt.Title(
            "How Academic Pressure and Financial Stress Relate to Student Depression",
            subtitle="Each cell shows the share of students labeled depressed within that group",
        ),
    )
    .configure_axis(labelFontSize=12, titleFontSize=13)
    .configure_title(fontSize=16, anchor="start")
)

OUT.parent.mkdir(exist_ok=True)
chart.save(str(OUT))
print(f"Saved {OUT.relative_to(ROOT)}")
