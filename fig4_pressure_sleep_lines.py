"""
Figure 4 - Academic pressure x sleep duration x financial stress (faceted lines).

Run from the repository root:
    python scripts/fig4_pressure_sleep_lines.py

Writes charts/fig4_pressure_sleep_lines.json, which the website loads.
"""
from pathlib import Path

import altair as alt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "Student_Depression_Dataset.csv"
OUT = ROOT / "charts" / "fig4_pressure_sleep_lines.json"

SLEEP_ORDER = ["Less than 5 hours", "5-6 hours", "7-8 hours", "More than 8 hours"]
SLEEP_COLORS = ["#b2182b", "#ef8a62", "#67a9cf", "#2166ac"]  # least sleep = red, most = blue
FS_ORDER = ["Low (1-2)", "Medium (3)", "High (4-5)"]

# 1. Load + clean
df = pd.read_csv(DATA)
df = df[df["Profession"] == "Student"]
df = df[df["Academic Pressure"].between(1, 5) & df["Financial Stress"].between(1, 5)]
df = df[df["Sleep Duration"].isin(SLEEP_ORDER)]  # drops the 18 "Others" rows
df["Academic Pressure"] = df["Academic Pressure"].astype(int)
df["Financial Stress Level"] = pd.cut(df["Financial Stress"], bins=[0, 2, 3, 5], labels=FS_ORDER)

# 2. Aggregate: one row per (stress level, sleep group, pressure)
rates = (
    df.groupby(["Financial Stress Level", "Sleep Duration", "Academic Pressure"], observed=True)
    .agg(n_students=("Depression", "size"), depression_rate=("Depression", "mean"))
    .reset_index()
)
rates["Financial Stress Level"] = rates["Financial Stress Level"].astype(str)

# 3. Build the chart
sleep_sel = alt.selection_point(fields=["Sleep Duration"], bind="legend")

base = alt.Chart().encode(
    x=alt.X("Academic Pressure:O", title="Academic pressure (1 = low, 5 = high)",
            axis=alt.Axis(labelAngle=0)),
    y=alt.Y("depression_rate:Q", title="Depression rate",
            scale=alt.Scale(domain=[0, 1]), axis=alt.Axis(format="%")),
    color=alt.Color("Sleep Duration:N", sort=SLEEP_ORDER,
                    scale=alt.Scale(domain=SLEEP_ORDER, range=SLEEP_COLORS),
                    legend=alt.Legend(title="Sleep per night (click to highlight)")),
    opacity=alt.condition(sleep_sel, alt.value(1), alt.value(0.15)),
)

lines = base.mark_line(strokeWidth=2.5).add_params(sleep_sel)
points = base.mark_point(filled=True, size=60).encode(
    tooltip=[
        alt.Tooltip("Financial Stress Level:N", title="Financial stress"),
        alt.Tooltip("Sleep Duration:N", title="Sleep"),
        alt.Tooltip("Academic Pressure:O", title="Academic pressure"),
        alt.Tooltip("depression_rate:Q", title="Depression rate", format=".1%"),
        alt.Tooltip("n_students:Q", title="Students", format=","),
    ]
)

chart = (
    alt.layer(lines, points, data=rates)
    .properties(width=230, height=280)
    .facet(column=alt.Column("Financial Stress Level:N", sort=FS_ORDER, title="Financial stress"))
    .properties(title=alt.Title(
        "Academic Pressure Drives Depression; Sleep Matters Less as Pressure Rises",
        subtitle="Share of students labeled depressed, by academic pressure, sleep and financial stress",
    ))
    .configure_axis(labelFontSize=12, titleFontSize=13)
    .configure_header(labelFontSize=13, titleFontSize=13)
    .configure_title(fontSize=16, anchor="start")
)

OUT.parent.mkdir(exist_ok=True)
chart.save(str(OUT))
print(f"Saved {OUT.relative_to(ROOT)}")
