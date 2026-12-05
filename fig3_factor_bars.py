"""
Figure 3 - Depression rate by individual factor (dropdown bar chart).

Run from the repository root:
    python fig3_factor_bars.py

Writes fig3_factor_bars.json, which the website embeds.
"""
from pathlib import Path

import altair as alt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Student_Depression_Dataset.csv"
OUT = ROOT / "fig3_factor_bars.json"

df = pd.read_csv(DATA)
factors = [
    'Academic Pressure',
    'Financial Stress',
    'Sleep Duration',
    'Dietary Habits',
    'Study Satisfaction',
    'Family History of Mental Illness'
]

factor_data = df.melt(
    id_vars = ['Depression'],
    value_vars = factors,
    var_name = 'Factor',
    value_name = 'Category'
)

factor_data = factor_data.dropna()

factor_data['Category'] = (
    factor_data['Category'].astype(str)
    .str.strip()
    .str.replace(r'\.0$', '', regex=True)
)

factor_data = factor_data[
    ~factor_data['Category'].isin(['Others', '0'])
]

category_order = [
    '1', '2', '3', '4', '5',
    'Less than 5 hours',
    '5-6 hours',
    '7-8 hours',
    'More than 8 hours',
    'Healthy', 'Moderate', 'Unhealthy',
    'No', 'Yes'
]

factor_data = factor_data.groupby(
    ['Factor', 'Category']
).agg(
    depression_rate = ('Depression', 'mean'),
    respondents = ('Depression', 'count')
).reset_index()

input_dropdown = alt.binding_select(
    options = factors,
    name = 'Explore factor: '
)

selection = alt.param(
    name = 'SelectedFactor',
    value = 'Academic Pressure',
    bind = input_dropdown
)

bars = alt.Chart(factor_data).mark_bar(
    cornerRadiusTopLeft = 4,
    cornerRadiusTopRight = 4,
    size = 75
).encode(
    x = alt.X(
        'Category:N',
        title = None,
        sort = category_order,
        axis = alt.Axis(labelAngle = 0)
    ),
    y = alt.Y(
        'depression_rate:Q',
        title = 'Depression Rate',
        scale = alt.Scale(domain = [0, 1]),
        axis = alt.Axis(format = '.0%')
    ),
    color = alt.Color(
        'depression_rate:Q',
        title = 'Depression Rate',
        scale = alt.Scale(
            scheme = 'yelloworangered',
            domain = [0, 1]
        ),
        legend = alt.Legend(
            orient = 'bottom',
            direction = 'horizontal',
            format = '.0%',
            gradientLength = 250
        )
    ),
    tooltip = [
        alt.Tooltip('Factor:N', title = 'Factor'),
        alt.Tooltip('Category:N', title = 'Category'),
        alt.Tooltip(
            'depression_rate:Q',
            title = 'Depression Rate',
            format = '.1%'
        ),
        alt.Tooltip(
            'respondents:Q',
            title = 'Number of Respondents',
            format = ',.0f'
        )
    ]
)

labels = bars.mark_text(
    dy = -10,
    fontSize = 13,
    fontWeight = 'bold'
).encode(
    text = alt.Text(
        'depression_rate:Q',
        format = '.1%'
    ),
    color = alt.value('#333333')
)

axis_label = alt.Chart(
    pd.DataFrame({'label': ['']})
).transform_calculate(
    axis_text = """
    SelectedFactor == 'Academic Pressure' ||
    SelectedFactor == 'Financial Stress' ||
    SelectedFactor == 'Study Satisfaction'
    ? SelectedFactor + ' (Scale of 1–5)'
    : SelectedFactor
    """
).mark_text(
    fontSize = 13,
    fontWeight = 'bold'
).encode(
    x = alt.value(375),
    y = alt.value(485),
    text = 'axis_text:N'
)

plot = (bars + labels).transform_filter(
    alt.datum.Factor == selection
)

chart = (plot + axis_label).add_params(
    selection
).properties(
    width = 750,
    height = 450,
    padding = {
        'left': 5,
        'right': 5,
        'top': 5,
        'bottom': 45
    },
    title = alt.TitleParams(
        text = 'Exploring Factors Associated with Student Depression',
        subtitle = [
            'Select a factor to explore its relationship with depression.',
            'Hover over a bar to see the number of respondents.'
        ],
        anchor = 'start',
        fontSize = 20,
        subtitleFontSize = 12,
        subtitlePadding = 8
    )
).configure_view(
    stroke = None
).configure_axis(
    titleFontSize = 13,
    labelFontSize = 12,
    titlePadding = 12
).configure_legend(
    titleFontSize = 12,
    labelFontSize = 11,
    fillColor = 'white',
    strokeColor = '#CCCCCC',
    cornerRadius = 6,
    padding = 15,
    offset = 50
)


chart.save(str(OUT))
print(f"Saved {OUT.relative_to(ROOT)}")
