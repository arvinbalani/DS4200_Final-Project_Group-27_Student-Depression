"""
Visualization 1 - Depression rate by age group and gender, split by degree level.

Converted from ProjectDataVisualization.ipynb (originally matplotlib, rebuilt in
Altair so it can export a Vega-Lite JSON spec).

Run:  python viz1_age_gender_bars.py
Writes viz1_age_gender_bars.json next to this script.
"""
from pathlib import Path

import altair as alt
import pandas as pd

HERE = Path(__file__).resolve().parent
DATA = HERE / "Student_Depression_Dataset.csv"
OUT = HERE / "viz1_age_gender_bars.json"

MIN_N = 30  # hide bars with too few students
ORDER = ["Class 12", "Bachelor's", "Master's", "PhD"]
AGES = ["18-21", "22-25", "26-29", "30-34"]  # 35+ dropped: only ~60 students total
COLORS = {"Female": "#E69F00", "Male": "#0072B2"}  # Okabe-Ito

# Group the 27 degree types into 4 levels so we can have readable panels
LEVEL = {"Class 12": "Class 12", "PhD": "PhD"}
for deg in ["B.Ed", "B.Com", "B.Arch", "BCA", "B.Tech", "BHM", "BSc", "B.Pharm",
            "MBBS", "BBA", "LLB", "BE", "BA"]:
    LEVEL[deg] = "Bachelor's"
for deg in ["MSc", "MCA", "M.Tech", "M.Ed", "M.Com", "M.Pharm", "MD", "MBA", "MA",
            "LLM", "MHM", "ME"]:
    LEVEL[deg] = "Master's"

# 1. Load + clean
d = pd.read_csv(DATA)
d = d[d["Profession"] == "Student"].copy()
d["Level"] = d["Degree"].map(LEVEL)  # 'Others' (n=35) becomes NaN and is dropped
d = d.dropna(subset=["Level"])
d["AgeGroup"] = pd.cut(d["Age"], [17, 21, 25, 29, 34, 100],
                       labels=["18-21", "22-25", "26-29", "30-34", "35+"])

# 2. Aggregate
stats = (d.groupby(["Level", "AgeGroup", "Gender"], observed=True)["Depression"]
           .agg(rate="mean", n="size").reset_index())
stats["AgeGroup"] = stats["AgeGroup"].astype(str)
stats = stats[stats["AgeGroup"].isin(AGES) & (stats["n"] >= MIN_N)].copy()
stats["rate_pct"] = stats["rate"] * 100

level_n = d["Level"].value_counts()
stats["Panel"] = stats["Level"].map(lambda lv: f"{lv} (n={level_n[lv]:,})")
panel_order = [f"{lv} (n={level_n[lv]:,})" for lv in ORDER]

overall = d["Depression"].mean() * 100

# 3. Chart
# Data lives on the layered chart so every layer (bars, labels, rule) is filtered
# per panel by the facet.
base = alt.Chart().encode(
    x=alt.X("AgeGroup:N", sort=AGES, title="Age group", axis=alt.Axis(labelAngle=0)),
    xOffset=alt.XOffset("Gender:N"),
)
bars = base.mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3).encode(
    y=alt.Y("rate_pct:Q", title="Depression rate (%)", scale=alt.Scale(domain=[0, 100])),
    color=alt.Color("Gender:N", scale=alt.Scale(domain=list(COLORS), range=list(COLORS.values()))),
    tooltip=["Level", "AgeGroup", "Gender",
             alt.Tooltip("rate_pct:Q", format=".1f", title="Depression rate (%)"),
             alt.Tooltip("n:Q", title="Students")],
)
labels = base.mark_text(dy=-5, fontSize=10, color="#333333").encode(
    y="rate_pct:Q", text=alt.Text("rate_pct:Q", format=".0f"))
rule = alt.Chart().mark_rule(color="gray", strokeDash=[5, 4]).encode(y=alt.datum(overall))

chart = (
    alt.layer(bars, labels, rule, data=stats)
    .properties(width=170, height=280)
    .facet(column=alt.Column("Panel:N", sort=panel_order, title=None))
    .properties(title={
        "text": "Depression Rate by Age Group and Gender, Split by Degree Level",
        "subtitle": [f"Students in India (bars with fewer than {MIN_N} students hidden; "
                     f"dashed line = overall rate {overall:.0f}%)"],
    })
)

if __name__ == "__main__":
    chart.save(str(OUT))
    print(f"Wrote {OUT}")
