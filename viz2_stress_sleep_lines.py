"""
Visualization 2 - Does sleep change how academic pressure relates to depression,
across financial-stress levels? (faceted line chart)

Converted from ProjectDataVisualization.ipynb.

Run:  python viz2_stress_sleep_lines.py
Writes viz2_stress_sleep_lines.json next to this script.
"""
from pathlib import Path

import altair as alt
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "Student_Depression_Dataset.csv"
OUT = HERE / "viz2_stress_sleep_lines.json"

SLEEP_ORDER = ["Less than 5 hours", "5-6 hours", "7-8 hours", "More than 8 hours"]
COLORS = ["#D55E00", "#E69F00", "#56B4E9", "#0072B2"]  # Okabe-Ito

# 1. Load + clean
df = pd.read_csv(DATA)
df["City"] = df["City"].replace("Khaziabad", "Ghaziabad")
df = df[df["Profession"] == "Student"]
df = df[df["Financial Stress"].astype(str) != "?"]
df = df.dropna(subset=["Financial Stress"])
df["Financial Stress"] = df["Financial Stress"].astype(float).astype(int)
df["Sleep Duration"] = df["Sleep Duration"].str.strip("'\"")
df = df[df["Sleep Duration"] != "Others"]

# Group financial stress into three levels for the panels
df["Stress group"] = pd.cut(df["Financial Stress"], bins=[0, 2, 3, 5],
                            labels=["Low (1-2)", "Medium (3)", "High (4-5)"])

# 2. Depression rate and count per group
g = (df.groupby(["Stress group", "Academic Pressure", "Sleep Duration"], observed=True)
       .agg(rate=("Depression", "mean"), n=("Depression", "size"))
       .reset_index())
g = g[g["n"] >= 30].copy()  # hide small groups
g["Stress group"] = g["Stress group"].astype(str)

# 3. Chart
chart = (
    alt.Chart(g)
    .mark_line(point=True, strokeWidth=2.5)
    .encode(
        x=alt.X("Academic Pressure:O", title="Academic pressure (1 = low, 5 = high)",
                axis=alt.Axis(labelAngle=0)),
        y=alt.Y("rate:Q", title="Depression rate", axis=alt.Axis(format="%"),
                scale=alt.Scale(domain=[0, 1])),
        color=alt.Color("Sleep Duration:N", title="Sleep duration", sort=SLEEP_ORDER,
                        scale=alt.Scale(domain=SLEEP_ORDER, range=COLORS)),
        tooltip=["Stress group", "Academic Pressure", "Sleep Duration",
                 alt.Tooltip("rate:Q", format=".0%", title="Depression rate"),
                 alt.Tooltip("n:Q", title="Students")],
    )
    .properties(width=220, height=260)
    .facet(column=alt.Column("Stress group:N", title="Financial stress level",
                             sort=["Low (1-2)", "Medium (3)", "High (4-5)"]))
    .properties(title="Does Sleep Change How Stress Relates to Depression?")
)

if __name__ == "__main__":
    chart.save(str(OUT))
    print(f"Wrote {OUT}")
