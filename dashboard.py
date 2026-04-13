import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import pandas as pd
import plotly.express as px

# Load data
URL = "https://cf-courses-data.s3.us.cloud-object-storage.appdomain.cloud/d51iMGfp_t0QpO30Lym-dw/automobile-sales.csv"
df = pd.read_csv(URL)

app = dash.Dash(__name__)
app.title = "Automobile Sales Statistics Dashboard"

# ── Color palette ──────────────────────────────────────────────
COLORS = {
    'bg':        '#0f1117',
    'card':      '#1a1d27',
    'border':    '#2e3147',
    'accent':    '#6c63ff',
    'accent2':   '#00d4aa',
    'text':      '#e8eaf6',
    'subtext':   '#9e9eb0',
    'recession': '#ff6b6b',
}

DROPDOWN_STYLE = {
    'backgroundColor': '#1e2130',
    'color': COLORS['text'],
    'border': f"1px solid {COLORS['border']}",
    'borderRadius': '8px',
    'fontSize': '15px',
}

GRAPH_LAYOUT = dict(
    paper_bgcolor='rgba(0,0,0,0)',
    plot_bgcolor='rgba(0,0,0,0)',
    font=dict(color=COLORS['text'], family='Segoe UI, sans-serif'),
    margin=dict(l=40, r=20, t=50, b=40),
    xaxis=dict(gridcolor=COLORS['border'], zeroline=False),
    yaxis=dict(gridcolor=COLORS['border'], zeroline=False),
)

# ── Layout ──────────────────────────────────────────────────────
app.layout = html.Div(style={'backgroundColor': COLORS['bg'], 'minHeight': '100vh', 'fontFamily': 'Segoe UI, sans-serif'}, children=[

    # Header
    html.Div(style={
        'background': f"linear-gradient(135deg, {COLORS['accent']} 0%, {COLORS['accent2']} 100%)",
        'padding': '30px 40px',
        'marginBottom': '30px',
        'boxShadow': '0 4px 20px rgba(108,99,255,0.4)',
    }, children=[
        html.H1("Automobile Sales Statistics Dashboard",
                style={'color': 'white', 'margin': 0, 'fontSize': '26px', 'fontWeight': '700'}),
        html.P("XYZ Automotives - Economic Recession Impact Analysis",
               style={'color': 'rgba(255,255,255,0.75)', 'margin': '6px 0 0 0', 'fontSize': '13px'}),
    ]),

    # Controls
    html.Div(style={'display': 'flex', 'gap': '20px', 'padding': '0 40px', 'marginBottom': '30px', 'flexWrap': 'wrap'}, children=[

        html.Div(style={'flex': '1', 'minWidth': '280px'}, children=[
            html.Label("REPORT TYPE", style={'color': COLORS['subtext'], 'fontSize': '12px', 'fontWeight': '600',
                                              'letterSpacing': '1px', 'marginBottom': '8px', 'display': 'block'}),
            dcc.Dropdown(
                id='dropdown-statistics',
                options=[
                    {'label': 'Recession Period Statistics', 'value': 'Recession Period Statistics'},
                    {'label': 'Yearly Statistics',           'value': 'Yearly Statistics'},
                ],
                placeholder='Select a report type...',
                style=DROPDOWN_STYLE,
            )
        ]),

        html.Div(style={'flex': '1', 'minWidth': '280px'}, children=[
            html.Label("SELECT YEAR", style={'color': COLORS['subtext'], 'fontSize': '12px', 'fontWeight': '600',
                                              'letterSpacing': '1px', 'marginBottom': '8px', 'display': 'block'}),
            dcc.Dropdown(
                id='select-year',
                options=[{'label': str(y), 'value': y} for y in sorted(df['Year'].unique())],
                placeholder='Select a year...',
                style=DROPDOWN_STYLE,
            )
        ]),
    ]),

    # Output
    html.Div(id='output-container', className='output-container',
             style={'padding': '0 40px 40px 40px'}),
])


# ── Callbacks ───────────────────────────────────────────────────
@app.callback(
    Output('select-year', 'disabled'),
    Input('dropdown-statistics', 'value')
)
def update_input_container(selected_statistics):
    return selected_statistics != 'Yearly Statistics'


def make_card(graph):
    return html.Div(style={
        'backgroundColor': COLORS['card'],
        'borderRadius': '12px',
        'border': f"1px solid {COLORS['border']}",
        'padding': '10px',
        'flex': '1',
        'minWidth': '420px',
        'boxShadow': '0 4px 15px rgba(0,0,0,0.3)',
    }, children=[graph])


@app.callback(
    Output('output-container', 'children'),
    [Input('dropdown-statistics', 'value'),
     Input('select-year', 'value')]
)
def update_output_container(selected_statistics, input_year):

    # ── Recession ──────────────────────────────────────────────
    if selected_statistics == 'Recession Period Statistics':
        recession_data = df[df['Recession'] == 1]

        yearly_rec = recession_data.groupby('Year')['Automobile_Sales'].mean().reset_index()
        fig1 = px.line(yearly_rec, x='Year', y='Automobile_Sales',
                       title="Average Automobile Sales over Recession Period",
                       color_discrete_sequence=[COLORS['recession']])
        fig1.update_traces(line_width=2.5)
        fig1.update_layout(**GRAPH_LAYOUT)

        avg_sales = recession_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        fig2 = px.bar(avg_sales, x='Vehicle_Type', y='Automobile_Sales',
                      title="Avg Vehicles Sold by Type during Recession",
                      color='Vehicle_Type',
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        fig2.update_layout(**GRAPH_LAYOUT, showlegend=False)

        exp_rec = df.groupby('Recession')['Advertising_Expenditure'].sum().reset_index()
        exp_rec['Recession'] = exp_rec['Recession'].map({0: 'Non-Recession', 1: 'Recession'})
        fig3 = px.pie(exp_rec, values='Advertising_Expenditure', names='Recession',
                      title="Advertising Expenditure Share",
                      color_discrete_sequence=[COLORS['accent2'], COLORS['recession']])
        fig3.update_layout(**GRAPH_LAYOUT)

        unemp = recession_data.groupby(['unemployment_rate', 'Vehicle_Type'])['Automobile_Sales'].mean().reset_index()
        fig4 = px.bar(unemp, x='unemployment_rate', y='Automobile_Sales', color='Vehicle_Type',
                      title="Unemployment Rate Effect on Sales",
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        fig4.update_layout(**GRAPH_LAYOUT)

        return [
            html.Div(style={'display': 'flex', 'gap': '20px', 'marginBottom': '20px', 'flexWrap': 'wrap'},
                     children=[make_card(dcc.Graph(figure=fig1)), make_card(dcc.Graph(figure=fig2))]),
            html.Div(style={'display': 'flex', 'gap': '20px', 'flexWrap': 'wrap'},
                     children=[make_card(dcc.Graph(figure=fig3)), make_card(dcc.Graph(figure=fig4))]),
        ]

    # ── Yearly ─────────────────────────────────────────────────
    elif selected_statistics == 'Yearly Statistics' and input_year:
        yearly_data = df[df['Year'] == input_year]

        yas = df.groupby('Year')['Automobile_Sales'].mean().reset_index()
        fig1 = px.line(yas, x='Year', y='Automobile_Sales',
                       title="Yearly Average Automobile Sales",
                       color_discrete_sequence=[COLORS['accent']])
        fig1.update_traces(line_width=2.5)
        fig1.add_vline(x=input_year, line_dash="dash", line_color=COLORS['accent2'], line_width=1.5)
        fig1.update_layout(**GRAPH_LAYOUT)

        mas = yearly_data.groupby('Month')['Automobile_Sales'].sum().reset_index()
        fig2 = px.line(mas, x='Month', y='Automobile_Sales',
                       title=f"Monthly Automobile Sales in {input_year}",
                       color_discrete_sequence=[COLORS['accent2']])
        fig2.update_traces(line_width=2.5, mode='lines+markers')
        fig2.update_layout(**GRAPH_LAYOUT)

        avr = yearly_data.groupby('Vehicle_Type')['Automobile_Sales'].mean().reset_index()
        fig3 = px.bar(avr, x='Vehicle_Type', y='Automobile_Sales',
                      title=f"Avg Vehicles Sold by Type in {input_year}",
                      color='Vehicle_Type',
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        fig3.update_layout(**GRAPH_LAYOUT, showlegend=False)

        exp = yearly_data.groupby('Vehicle_Type')['Advertising_Expenditure'].sum().reset_index()
        fig4 = px.pie(exp, values='Advertising_Expenditure', names='Vehicle_Type',
                      title=f"Advertising Expenditure by Type in {input_year}",
                      color_discrete_sequence=px.colors.qualitative.Pastel)
        fig4.update_layout(**GRAPH_LAYOUT)

        return [
            html.Div(style={'display': 'flex', 'gap': '20px', 'marginBottom': '20px', 'flexWrap': 'wrap'},
                     children=[make_card(dcc.Graph(figure=fig1)), make_card(dcc.Graph(figure=fig2))]),
            html.Div(style={'display': 'flex', 'gap': '20px', 'flexWrap': 'wrap'},
                     children=[make_card(dcc.Graph(figure=fig3)), make_card(dcc.Graph(figure=fig4))]),
        ]

    # ── Empty state ────────────────────────────────────────────
    return [html.Div(style={'textAlign': 'center', 'padding': '80px', 'color': COLORS['subtext']}, children=[
        html.Div("📊", style={'fontSize': '60px', 'marginBottom': '20px'}),
        html.H3("Select a report type to get started", style={'color': COLORS['text'], 'fontWeight': '400'}),
        html.P("Choose from Recession Period Statistics or Yearly Statistics above",
               style={'fontSize': '14px'}),
    ])]


if __name__ == '__main__':
    app.run(debug=True)
