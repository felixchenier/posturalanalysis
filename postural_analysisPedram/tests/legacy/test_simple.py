import dash
from dash import dcc, html, Input, Output
import plotly.graph_objs as go
import pandas as pd
import base64
import io

# Simple test app
app = dash.Dash(__name__)

def parse_excel_contents(contents):
    if contents is None:
        return None
    try:
        content_type, content_string = contents.split(',')
        decoded = base64.b64decode(content_string)
        df = pd.read_excel(io.BytesIO(decoded))
        print(f"✅ File parsed successfully! Shape: {df.shape}")
        print(f"📊 Columns: {list(df.columns)}")
        return df
    except Exception as e:
        print(f"❌ Error parsing Excel: {e}")
        return None

def create_simple_figure(df=None):
    if df is None:
        fig = go.Figure()
        fig.update_layout(title="No data loaded", height=400)
        return fig
    
    fig = go.Figure()
    
    # Add Time column if missing
    if 'Time' not in df.columns:
        df['Time'] = [i / 100.0 for i in range(len(df))]
        print("⏰ Added Time column")
    
    # Find any numeric columns to plot
    numeric_cols = df.select_dtypes(include=['float64', 'int64']).columns.tolist()
    if 'Time' in numeric_cols:
        numeric_cols.remove('Time')
    
    print(f"📈 Numeric columns found: {numeric_cols}")
    
    # Plot first 2 numeric columns
    colors = ['blue', 'red', 'green', 'orange']
    for i, col in enumerate(numeric_cols[:2]):
        fig.add_trace(go.Scatter(
            x=df['Time'],
            y=df[col],
            mode='lines',
            name=col,
            line=dict(color=colors[i % len(colors)])
        ))
        print(f"📊 Added trace for {col}")
    
    # Add a simple vertical line
    if len(df) > 0:
        mid_time = df['Time'].iloc[len(df)//2]
        fig.add_vline(x=mid_time, line_dash="dash", line_color="red", line_width=2)
        print(f"📍 Added vertical line at {mid_time:.3f}s")
    
    fig.update_layout(
        title="📊 Test Graph",
        xaxis_title="Time (s)",
        yaxis_title="Values",
        height=500
    )
    
    return fig

app.layout = html.Div([
    html.H1("🧪 Simple Test Dashboard"),
    
    dcc.Upload(
        id='upload-test',
        children=html.Div(['📁 Upload Excel File']),
        style={
            'width': '100%', 'height': '60px', 'lineHeight': '60px',
            'borderWidth': '1px', 'borderStyle': 'dashed', 'borderRadius': '5px',
            'textAlign': 'center', 'margin': '10px'
        }
    ),
    
    html.Div(id='info-output'),
    dcc.Graph(id='test-graph')
])

@app.callback(
    [Output('info-output', 'children'), Output('test-graph', 'figure')],
    Input('upload-test', 'contents')
)
def update_everything(contents):
    if contents is None:
        return "No file uploaded", create_simple_figure()
    
    df = parse_excel_contents(contents)
    if df is None:
        return "❌ Failed to parse file", create_simple_figure()
    
    info = html.Div([
        html.P(f"✅ File loaded: {df.shape[0]} rows, {df.shape[1]} columns"),
        html.P(f"📊 Columns: {', '.join(df.columns)}"),
        html.P(f"⏰ Time range: {df['Time'].min():.3f}s to {df['Time'].max():.3f}s" if 'Time' in df.columns else "No Time column")
    ])
    
    fig = create_simple_figure(df)
    
    return info, fig

if __name__ == '__main__':
    print("🚀 Starting Simple Test...")
    app.run(debug=False, host='127.0.0.1', port=8051)
