#!/usr/bin/env python3
"""
Simple test to verify graph display functionality
"""

import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

import dash
from dash import html, dcc, Input, Output, State
import plotly.graph_objs as go
import pandas as pd
import numpy as np

# Create simple test data
time = np.linspace(0, 10, 1000)
ap_data = np.sin(time) + 0.1 * np.random.randn(1000)
ml_data = np.cos(time) + 0.1 * np.random.randn(1000)

app = dash.Dash(__name__)

app.layout = html.Div([
    html.H1("Simple Graph Test"),
    dcc.Graph(id='test-graph'),
    html.Div(id='debug-info')
])

@app.callback(
    Output('test-graph', 'figure'),
    Output('debug-info', 'children'),
    Input('test-graph', 'id')
)
def update_graph(_):
    fig = go.Figure()
    
    # Add AP trace
    ap_trace = go.Scatter(
        x=time,
        y=ap_data,
        mode='lines',
        name='AP Data',
        line=dict(color='blue', width=3),
        showlegend=True,
        visible=True,
        opacity=1.0
    )
    fig.add_trace(ap_trace)
    
    # Add ML trace
    ml_trace = go.Scatter(
        x=time,
        y=ml_data,
        mode='lines',
        name='ML Data',
        line=dict(color='red', width=3),
        showlegend=True,
        visible=True,
        opacity=1.0
    )
    fig.add_trace(ml_trace)
    
    # Add vertical lines
    for i, pos in enumerate([2, 4, 6, 8]):
        line = go.Scatter(
            x=[pos, pos],
            y=[-2, 2],
            mode='lines',
            line=dict(color='gray', width=2, dash='dash'),
            name=f'Phase {i+1}',
            showlegend=False
        )
        fig.add_trace(line)
    
    fig.update_layout(
        title="Test Graph - Should Show Data Lines and Phase Lines",
        xaxis_title="Time (s)",
        yaxis_title="Value",
        hovermode='x unified',
        height=600,
        yaxis=dict(range=[-2.5, 2.5])
    )
    
    debug_info = f"""
    Debug Info:
    - AP trace points: {len(ap_trace.x)}
    - ML trace points: {len(ml_trace.x)}
    - Total traces in figure: {len(fig.data)}
    - Y range: {min(min(ap_data), min(ml_data)):.3f} to {max(max(ap_data), max(ml_data)):.3f}
    """
    
    return fig, html.Pre(debug_info)

if __name__ == '__main__':
    print("🧪 Starting simple graph test...")
    print("🌐 Open: http://127.0.0.1:8053")
    app.run(debug=True, host='127.0.0.1', port=8053)
