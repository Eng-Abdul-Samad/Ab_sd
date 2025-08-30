import pandas as pd
import dash
from dash import dcc, html, dash_table
from dash.dependencies import Input, Output
import plotly.express as px

# ====================================== 
# Load cleaned dataset
# ======================================
df = pd.read_csv('C:/Users/GM COMPUTERS/Desktop/Vs_work/data_visulization/project_sales_cleaning/sales_data_clean.csv')

# ======================================
# Initialize Dash app
# ======================================
app = dash.Dash(__name__)
server=app.server
app.title = "Sales Reporting Dashboard"

# ======================================
# App Layout
# ======================================
app.layout = html.Div([
    # Marquee below header, not on top
    html.Div([
        html.Marquee(
            "Welcome To Use Friendly",
            style={
                'backgroundColor': '#0015FF',
                'color': 'white',
                'fontWeight': 'bold',
                'padding': '10px',
                'fontSize': '16px',
                'marginBottom': '20px'
            }
        )
    ]),

    html.H1(" Sales Reporting Dashboard", style={'textAlign': 'center', 'color': 'white'}),

    # Filters with white text
    html.Div([
        html.Div([
            html.Label("Select Region:", style={'color': 'white'}),
            dcc.Dropdown(
                options=[{'label': r, 'value': r} for r in df['Region'].unique()],
                id='region-filter',
                multi=True,
                placeholder="Select region(s)",
                style={'color': 'black'}  # Keep dropdown text black for readability
            )
        ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px'}),

        html.Div([
            html.Label("Select Country:", style={'color': 'white'}),
            dcc.Dropdown(
                options=[{'label': c, 'value': c} for c in df['Country'].unique()],
                id='country-filter',
                multi=True,
                placeholder="Select country(s)",
                style={'color': 'black'}
            )
        ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px'}),

        html.Div([
            html.Label("Select Item Type:", style={'color': 'white'}),
            dcc.Dropdown(
                options=[{'label': i, 'value': i} for i in df['Item Type'].unique()],
                id='item-filter',
                multi=True,
                placeholder="Select item(s)",
                style={'color': 'black'}
            )
        ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px'}),

        html.Div([
            html.Label("Select Sales Channel:", style={'color': 'white'}),
            dcc.Dropdown(
                options=[{'label': s, 'value': s} for s in df['Sales Channel'].unique()],
                id='channel-filter',
                multi=True,
                placeholder="Select channel(s)",
                style={'color': 'black'}
            )
        ], style={'width': '24%', 'display': 'inline-block', 'padding': '10px'}),
    ], style={'display': 'flex', 'flexWrap': 'wrap'}),

    html.Hr(style={'borderColor': 'white'}),

    # KPI Metrics
    html.Div(id='kpi-cards', style={'display': 'flex', 'justifyContent': 'space-around'}),

    html.Hr(style={'borderColor': 'white'}),

    # Charts
    html.Div([
        dcc.Graph(id='revenue-by-region', style={'width': '48%', 'display': 'inline-block'}),
        dcc.Graph(id='monthly-sales-trend', style={'width': '48%', 'display': 'inline-block'})
    ]),

    html.Div([
        dcc.Graph(id='item-type-treemap', style={'width': '48%', 'display': 'inline-block'}),
        dcc.Graph(id='shipping-distribution', style={'width': '48%', 'display': 'inline-block'})
    ]),

    html.Hr(style={'borderColor': 'white'}),

    # Table
    html.H3("📋 Top 10 Orders (by Revenue)", style={'color': 'white'}),
    dash_table.DataTable(
        id='top-orders-table',
        columns=[{"name": col, "id": col} for col in df.columns],
        page_size=10,
        style_table={'overflowX': 'auto'},
        style_cell={'textAlign': 'center', 'color': 'black', 'backgroundColor': 'white'}
    )
], style={'backgroundColor': '#3F704D', 'minHeight': '100vh', 'padding': '20px'})

# ======================================
# Callbacks
# ======================================
@app.callback(
    [Output('kpi-cards', 'children'),
     Output('revenue-by-region', 'figure'),
     Output('monthly-sales-trend', 'figure'),
     Output('item-type-treemap', 'figure'),
     Output('shipping-distribution', 'figure'),
     Output('top-orders-table', 'data')],
    [Input('region-filter', 'value'),
     Input('country-filter', 'value'),
     Input('item-filter', 'value'),
     Input('channel-filter', 'value')]
)
def dashboard(region, country, item, channel):
    # Filter Data
    filtered = df.copy()
    if region:
        filtered = filtered[filtered['Region'].isin(region)]
    if country:
        filtered = filtered[filtered['Country'].isin(country)]
    if item:
        filtered = filtered[filtered['Item Type'].isin(item)]
    if channel:
        filtered = filtered[filtered['Sales Channel'].isin(channel)]

    # KPI Metrics
    total_revenue = filtered['Total Revenue'].sum()
    total_profit = filtered['Total Profit'].sum()
    units_sold = filtered['Units Sold'].sum()
    profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0

    kpis = [
        html.Div([html.H3("💰 Total Revenue"), html.H4(f"${total_revenue:,.0f}")],
                 style={'padding': '20px', 'background': '#f9f9f9', 'borderRadius': '10px'}),
        html.Div([html.H3("📈 Total Profit"), html.H4(f"${total_profit:,.0f}")],
                 style={'padding': '20px', 'background': '#f1f1f1', 'borderRadius': '10px'}),
        html.Div([html.H3("📦 Units Sold"), html.H4(f"{units_sold:,.0f}")],
                 style={'padding': '20px', 'background': '#f9f9f9', 'borderRadius': '10px'}),
        html.Div([html.H3("📊 Profit Margin"), html.H4(f"{profit_margin:.2f}%")],
                 style={'padding': '20px', 'background': '#f1f1f1', 'borderRadius': '10px'})
    ]

    # Charts
    region_df = filtered.groupby('Region', as_index=False)['Total Revenue'].sum()
    fig_region = px.bar(region_df, x='Region', y='Total Revenue', title="Revenue by Region")

    filtered['YearMonth'] = pd.to_datetime(filtered['Order Date']).dt.to_period('M').astype(str)
    trend_df = filtered.groupby('YearMonth', as_index=False)['Total Revenue'].sum()
    fig_trend = px.line(trend_df, x='YearMonth', y='Total Revenue', title="Monthly Sales Trend")

    # Fix for single item type selection: show bar instead of treemap
    if item and len(item) == 1:
        item_sum = filtered.groupby('Item Type', as_index=False)['Total Revenue'].sum()
        fig_item = px.bar(
            item_sum,
            x='Item Type',
            y='Total Revenue',
            title="Item Type Contribution",
            color_discrete_sequence=['#3F704D']  # Use your specific green color here
        )
    else:
        fig_item = px.treemap(
            filtered,
            path=['Item Type'],
            values='Total Revenue',
            title="Item Type Contribution"
        )

    fig_ship = px.histogram(filtered, x='Shipping Time', nbins=30, title="Shipping Time Distribution")

    top_orders = filtered.nlargest(10, 'Total Revenue')

    return kpis, fig_region, fig_trend, fig_item, fig_ship, top_orders.to_dict('records')


# ======================================
# Run app
# ======================================
if __name__ == '__main__':
    app.run(debug=True)