"""
Figure 3 - Depression rate by individual factor (dropdown bar chart).

<<<<<<< HEAD
=======
For each category we compute the depression rate separately in each of the
30 cities, then draw a box plot of those 30 city rates: the line is the median
city, the box holds the middle half of cities, the whiskers reach the rest and
dots mark unusual cities.

>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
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
<<<<<<< HEAD
=======

# Clean the city column: fix the "Khaziabad" typo and keep only real cities
# with enough respondents (drops stray values such as names and degrees).
df['City'] = df['City'].str.strip().replace({'Khaziabad': 'Ghaziabad'})
city_counts = df['City'].value_counts()
df = df[df['City'].isin(city_counts[city_counts >= 100].index)]

>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
factors = [
    'Academic Pressure',
    'Financial Stress',
    'Sleep Duration',
    'Dietary Habits',
    'Study Satisfaction',
    'Family History of Mental Illness'
]

factor_data = df.melt(
<<<<<<< HEAD
    id_vars = ['Depression'],
=======
    id_vars = ['City', 'Depression'],
>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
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

<<<<<<< HEAD
factor_data = factor_data.groupby(
    ['Factor', 'Category']
).agg(
    depression_rate = ('Depression', 'mean'),
    respondents = ('Depression', 'count')
).reset_index()

=======
# Step 1: depression rate for every factor / category / city combination.
city_rates = factor_data.groupby(
    ['Factor', 'Category', 'City']
).agg(
    city_rate = ('Depression', 'mean'),
    city_n = ('Depression', 'count')
).reset_index()

# Drop very small city cells so one or two students can't swing a city's rate.
city_rates = city_rates[city_rates['city_n'] >= 10]

# Median city rate per category, attached to every city row so the box can be
# colored by it (one value per box keeps the box plot's grouping intact).
city_rates['median_rate'] = city_rates.groupby(
    ['Factor', 'Category']
)['city_rate'].transform('median')

# Step 2: summary per category, used for the label above each box.
factor_data = city_rates.groupby(
    ['Factor', 'Category']
).agg(
    median_rate = ('city_rate', 'median'),
    q1 = ('city_rate', lambda r: r.quantile(0.25)),
    q3 = ('city_rate', lambda r: r.quantile(0.75)),
    min_rate = ('city_rate', 'min'),
    max_rate = ('city_rate', 'max'),
    respondents = ('city_n', 'sum')
).reset_index()


>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
input_dropdown = alt.binding_select(
    options = factors,
    name = 'Explore factor: '
)

selection = alt.param(
    name = 'SelectedFactor',
    value = 'Academic Pressure',
    bind = input_dropdown
)

<<<<<<< HEAD
bars = alt.Chart(factor_data).mark_bar(
    cornerRadiusTopLeft = 4,
    cornerRadiusTopRight = 4,
    size = 75
=======
y_title = 'Depression Rate (across 30 cities)'

boxes = alt.Chart(city_rates).mark_boxplot(
    size = 60,
    extent = 1.5,
    median = alt.MarkConfig(color = '#222222', strokeWidth = 2),
    rule = alt.MarkConfig(color = '#555555'),
    ticks = alt.MarkConfig(color = '#555555', size = 24),
    outliers = alt.MarkConfig(color = '#333333', size = 30, opacity = 0.7)
>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
).encode(
    x = alt.X(
        'Category:N',
        title = None,
        sort = category_order,
        axis = alt.Axis(labelAngle = 0)
    ),
    y = alt.Y(
<<<<<<< HEAD
        'depression_rate:Q',
        title = 'Depression Rate',
=======
        'city_rate:Q',
        title = y_title,
>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
        scale = alt.Scale(domain = [0, 1]),
        axis = alt.Axis(format = '.0%')
    ),
    color = alt.Color(
<<<<<<< HEAD
        'depression_rate:Q',
        title = 'Depression Rate',
=======
        'median_rate:Q',
        title = 'Median city depression rate',
>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
        scale = alt.Scale(
            scheme = 'yelloworangered',
            domain = [0, 1]
        ),
<<<<<<< HEAD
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
=======
        legend = None
    ),
    tooltip = [
        alt.Tooltip('City:N', title = 'City'),
        alt.Tooltip('city_rate:Q', title = 'Depression rate', format = '.1%')
    ]
)

# Draw the median as its own dark tick: the box plot's built-in median line
# takes the box color and vanishes on the darker boxes.
medians = alt.Chart(factor_data).mark_tick(
    color = '#222222',
    thickness = 2.5,
    size = 60
).encode(
    x = alt.X('Category:N', sort = category_order),
    y = alt.Y('median_rate:Q', title = y_title),
    tooltip = [
        alt.Tooltip('Category:N', title = 'Category'),
        alt.Tooltip('median_rate:Q', title = 'Median city rate', format = '.1%'),
        alt.Tooltip('q1:Q', title = '25th percentile city', format = '.1%'),
        alt.Tooltip('q3:Q', title = '75th percentile city', format = '.1%'),
        alt.Tooltip('min_rate:Q', title = 'Lowest city', format = '.1%'),
        alt.Tooltip('max_rate:Q', title = 'Highest city', format = '.1%'),
        alt.Tooltip('respondents:Q', title = 'Number of respondents', format = ',.0f')
    ]
)

labels = alt.Chart(factor_data).mark_text(
    dy = -10,
    baseline = 'bottom',
    fontSize = 13,
    fontWeight = 'bold',
    color = '#333333'
).encode(
    x = alt.X('Category:N', sort = category_order),
    y = alt.Y('max_rate:Q', title = y_title),
    text = alt.Text('median_rate:Q', format = '.1%')
>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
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

<<<<<<< HEAD
plot = (bars + labels).transform_filter(
    alt.datum.Factor == selection
=======
by_factor = alt.datum.Factor == selection

plot = alt.layer(
    boxes.transform_filter(by_factor),
    medians.transform_filter(by_factor),
    labels.transform_filter(by_factor)
>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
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
<<<<<<< HEAD
            'Select a factor to explore its relationship with depression.',
            'Hover over a bar to see the number of respondents.'
=======
            'Each box summarizes the depression rate across 30 cities; the line inside is the median city.',
            'Select a factor to explore its relationship with depression. Hover over a box for its exact values.'
>>>>>>> 680234f76aca3f649183ad21f7e605d191b7426a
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
