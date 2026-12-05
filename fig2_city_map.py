"""
Figure 2 - Depression rates across Indian cities (map).

Run from the repository root:
    python fig2_city_map.py

Writes fig2_city_map.json, which the website embeds.
"""
from pathlib import Path

import altair as alt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "Student_Depression_Dataset.csv"
OUT = ROOT / "fig2_city_map.json"

df = pd.read_csv(DATA)
df['City'] = df['City'].str.strip()
df['Depression'] = pd.to_numeric(df['Depression'], errors='coerce')
df.loc[~df['Depression'].isin([0, 1]), 'Depression'] = float('nan')

city_data = df.groupby('City').agg(
    respondents=('City', 'size'),
    depression_rate=('Depression', 'mean')
).reset_index()

coordinates = {
    'Agra': (27.18, 78.01),
    'Ahmedabad': (23.02, 72.57),
    'Bangalore': (12.97, 77.59),
    'Bengaluru': (12.97, 77.59),
    'Bhopal': (23.26, 77.41),
    'Chennai': (13.08, 80.27),
    'Delhi': (28.61, 77.21),
    'New Delhi': (28.61, 77.21),
    'Faridabad': (28.41, 77.32),
    'Ghaziabad': (28.67, 77.45),
    'Hyderabad': (17.39, 78.49),
    'Indore': (22.72, 75.86),
    'Jaipur': (26.91, 75.79),
    'Kalyan': (19.24, 73.13),
    'Kanpur': (26.45, 80.33),
    'Kolkata': (22.57, 88.36),
    'Lucknow': (26.85, 80.95),
    'Ludhiana': (30.90, 75.86),
    'Meerut': (28.98, 77.71),
    'Mumbai': (19.08, 72.88),
    'Nagpur': (21.15, 79.09),
    'Nashik': (19.99, 73.79),
    'Patna': (25.59, 85.14),
    'Pune': (18.52, 73.86),
    'Rajkot': (22.30, 70.80),
    'Srinagar': (34.08, 74.80),
    'Surat': (21.17, 72.83),
    'Thane': (19.22, 72.98),
    'Vadodara': (22.31, 73.18),
    'Varanasi': (25.32, 82.97),
    'Vasai-Virar': (19.39, 72.83),
    'Visakhapatnam': (17.69, 83.22),
    'Chandigarh': (30.73, 76.78),
    'Guwahati': (26.14, 91.74),
    'Ranchi': (23.34, 85.31),
    'Mysore': (12.30, 76.64),
    'Kochi': (9.93, 76.27)
}

coordinates_df = pd.DataFrame.from_dict(
    coordinates,
    orient='index',
    columns=['latitude', 'longitude']
).reset_index().rename(columns={'index': 'City'})

city_data = city_data.merge(
    coordinates_df,
    on='City',
    how='left'
)

missing_cities = city_data[city_data['latitude'].isna()]

if not missing_cities.empty:
    print("Cities missing coordinates:")
    print(missing_cities['City'].tolist())

city_data = city_data.dropna(
    subset=['latitude', 'longitude', 'depression_rate']
)

state_labels_data = pd.DataFrame([
    ['Rajasthan', 26.0, 73.5],
    ['Gujarat', 23.5, 71.5],
    ['Maharashtra', 19.5, 76.0],
    ['Madhya Pradesh', 24.0, 78.5],
    ['Uttar Pradesh', 27.5, 81.0],
    ['Bihar', 26.2, 86.0],
    ['Punjab', 31.3, 74.8],
    ['Haryana', 29.5, 75.8],
    ['Karnataka', 15.0, 76.0],
    ['Tamil Nadu', 10.8, 78.5],
    ['Kerala', 10.0, 76.2],
    ['Telangana', 18.5, 79.5],
    ['Andhra Pradesh', 15.5, 79.5],
    ['Odisha', 20.5, 84.5],
    ['Chhattisgarh', 21.5, 82.0],
    ['Jharkhand', 23.5, 85.5],
    ['West Bengal', 24.5, 88.0],
    ['Assam', 26.2, 93.0],
    ['Uttarakhand', 30.2, 79.2],
    ['Himachal Pradesh', 32.0, 77.0],
    ['Arunachal Pradesh', 28.0, 94.5],
    ['Nagaland', 26.0, 94.5],
    ['Manipur', 24.7, 93.9],
    ['Mizoram', 23.2, 92.8],
    ['Meghalaya', 25.5, 91.3],
    ['Tripura', 23.7, 91.7],
    ['Sikkim', 27.5, 88.5]
], columns=['State', 'latitude', 'longitude'])

india_states = alt.Data(
    url='https://raw.githubusercontent.com/geohacker/india/master/state/india_state.geojson',
    format=alt.DataFormat(
        type='json',
        property='features'
    )
)

base = alt.Chart(india_states).mark_geoshape(
    fill='#F2F2F2',
    stroke='#BBBBBB',
    strokeWidth=0.7
)

state_labels = alt.Chart(state_labels_data).mark_text(
    fontSize=10,
    fontWeight='normal',
    color='#888888',
    opacity=0.85
).encode(
    longitude='longitude:Q',
    latitude='latitude:Q',
    text='State:N'
)

min_rate = float(city_data['depression_rate'].min())
max_rate = float(city_data['depression_rate'].max())

circles = alt.Chart(city_data).mark_circle(
    opacity=0.85,
    stroke='white',
    strokeWidth=1.2
).encode(
    longitude='longitude:Q',
    latitude='latitude:Q',

    size=alt.Size(
        'respondents:Q',
        scale=alt.Scale(
            domain=[0, int(city_data['respondents'].max())],
            range=[0, 850]
        ),
        legend=alt.Legend(
            title='Number of respondents',
            orient='bottom',
            direction='horizontal',
            values=[500, 1000, 1500],
            format=',.0f',
            symbolFillColor='#888888'
        )
    ),

    color=alt.Color(
        'depression_rate:Q',
        scale=alt.Scale(
            scheme='yelloworangered',
            domain=[min_rate, max_rate],
            zero=False
        ),
        legend=alt.Legend(
            title='Depression rate',
            orient='bottom',
            direction='horizontal',
            gradientLength=250,
            gradientThickness=15,
            tickCount=5,
            format='.0%'
        )
    ),

    order=alt.Order(
        'respondents:Q',
        sort='descending'
    ),

    tooltip=[
        alt.Tooltip('City:N', title='City'),
        alt.Tooltip(
            'respondents:Q',
            title='Number of respondents',
            format=',.0f'
        ),
        alt.Tooltip(
            'depression_rate:Q',
            title='Depression rate',
            format='.1%'
        )
    ]
)


crowded_cities = [
    'Faridabad',
    'Ghaziabad',
    'Meerut',
    'New Delhi',
    'Thane',
    'Kalyan',
    'Vasai-Virar'
]

label_data = city_data[
    ~city_data['City'].isin(crowded_cities)
    & (city_data['respondents'] >= 0.3 * city_data['respondents'].max())
]

rate_labels = alt.Chart(label_data).mark_text(
    fontSize=10,
    fontWeight='bold'
).encode(
    longitude='longitude:Q',
    latitude='latitude:Q',

    text=alt.Text(
        'depression_rate:Q',
        format='.0%'
    ),

    color=alt.condition(
        alt.datum.depression_rate > (min_rate + max_rate) / 2,
        alt.value('white'),
        alt.value('#333333')
    ),

    tooltip=[
        alt.Tooltip('City:N', title='City'),
        alt.Tooltip(
            'respondents:Q',
            title='Respondents',
            format=',.0f'
        ),
        alt.Tooltip(
            'depression_rate:Q',
            title='Depression rate',
            format='.1%'
        )
    ]
)

india_map = alt.layer(
    base,
    state_labels,
    circles,
    rate_labels
).project(
    type='mercator'
).properties(
    width=800,
    height=850,

    title=alt.TitleParams(
        text='Depression Across Indian Cities',
        subtitle=[
            'Depression rates among survey respondents',
            'Hover over a circle to explore individual cities'
        ],
        fontSize=22,
        subtitleFontSize=12,
        subtitleColor='#666666',
        subtitlePadding=8,
        anchor='start',
        offset=20
    )
).configure_view(
    stroke=None
).configure_legend(
    titleFontSize=12,
    titleFontWeight='bold',
    labelFontSize=11,

    fillColor='white',
    strokeColor='#CCCCCC',
    cornerRadius=6,
    padding=15,
    offset=15,
    titlePadding=10
).configure(
    background='white'
)

india_map.save(str(OUT))
print(f"Saved {OUT.relative_to(ROOT)}")
