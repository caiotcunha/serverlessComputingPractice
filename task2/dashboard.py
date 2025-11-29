import streamlit as st
import redis
import json
import time
import pandas as pd
import plotly.graph_objs as go

REDIS_HOST = '192.168.121.171' 
REDIS_PORT = 6379
REDIS_KEY = "2020006434-proj3-output"

try:
    redis_client = redis.Redis(host=REDIS_HOST, port=REDIS_PORT, db=0)
    redis_client.ping()
except redis.exceptions.ConnectionError:
    st.error(f"redis fail")
    st.stop()

st.set_page_config(layout="wide", page_title="System Metrics Dashboard")
st.title("System Metrics Dashboard")

cpu_chart_placeholder = st.empty()
metrics_chart_placeholder = st.empty()
status_text_placeholder = st.empty()

def fetch_data():
    """Fetches and parses JSON data from Redis."""
    raw_data = redis_client.get(REDIS_KEY)
    if raw_data:
        return json.loads(raw_data.decode('utf-8'))
    return None

def create_cpu_chart(data):
    """Creates the CPU Utilization Bar Chart."""
    # Filter for CPU keys
    cpu_data = {k: v for k, v in data.items() if 'avg-util-cpu' in k}
    
    if not cpu_data:
        return go.Figure()

    fig = go.Figure(data=[
        go.Bar(
            x=list(cpu_data.keys()),
            y=list(cpu_data.values()),
            marker_color='#3366CC'
        )
    ])
    fig.update_layout(
        title='CPU Utilization (Last 60 seconds)',
        xaxis_title='CPUs',
        yaxis_title='Utilization (%)',
        yaxis=dict(range=[0, 100])
    )
    return fig

def create_metrics_chart(data):
    """Creates the Other Metrics Bar Chart."""
    traffic = data.get('percent-network-egress', data.get('outgoingTraffic', 0))
    caching = data.get('percent-memory-cache', data.get('memoryCaching', 0))

    fig = go.Figure(data=[
        go.Bar(
            x=['Outgoing Traffic', 'Memory Caching'],
            y=[traffic, caching],
            marker_color=['#109618', '#FF9900']
        )
    ])
    fig.update_layout(
        title='Outgoing Traffic and Memory Caching',
        xaxis_title='Metrics',
        yaxis_title='Percentage (%)',
        yaxis=dict(range=[0, 100])
    )
    return fig

while True:
    data = fetch_data()
    
    if data:
        status_text_placeholder.caption(f"Last updated: {time.strftime('%H:%M:%S')}")
        
        # Update CPU Chart
        with cpu_chart_placeholder:
            st.plotly_chart(create_cpu_chart(data), use_container_width=True)

        # Update Metrics Chart
        with metrics_chart_placeholder:
            st.plotly_chart(create_metrics_chart(data), use_container_width=True)
    else:
        status_text_placeholder.warning(f"No data found in Redis key: {REDIS_KEY}")

    # Wait 5 seconds before next refresh
    time.sleep(5)
