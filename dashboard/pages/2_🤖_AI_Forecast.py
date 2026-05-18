"""SentinelQuant AI — AI Forecast Dashboard"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.market_data.historical import HistoricalDataManager

st.set_page_config(page_title="AI Forecast | SentinelQuant AI", page_icon="🤖", layout="wide")
st.markdown("# 🤖 AI Forecast Dashboard")

data_mgr = HistoricalDataManager()

col1, col2, col3 = st.columns(3)
with col1:
    symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"])
with col2:
    horizon = st.slider("Forecast Horizon (hours)", 6, 72, 24)
with col3:
    model = st.selectbox("Model", ["Ensemble (LSTM+Transformer)", "LSTM", "Transformer"])

df = data_mgr.generate_synthetic_data(symbol, days=90, timeframe="1h")
last_price = float(df["close"].iloc[-1])
np.random.seed(42)

# Simulated forecast
drift = np.cumsum(np.random.normal(0.0002, 0.005, horizon))
predictions = last_price * (1 + drift)
upper = predictions * (1 + np.linspace(0.01, 0.04, horizon))
lower = predictions * (1 - np.linspace(0.01, 0.04, horizon))
confidence = np.clip(np.linspace(0.92, 0.6, horizon), 0.5, 0.95)

forecast_dates = pd.date_range(start=df.index[-1], periods=horizon + 1, freq="1h")[1:]

# Combined chart
fig = go.Figure()
fig.add_trace(go.Scatter(x=df.index[-100:], y=df["close"].iloc[-100:], name="Historical",
                          line=dict(color="#818cf8", width=2)))
fig.add_trace(go.Scatter(x=forecast_dates, y=predictions, name="Forecast",
                          line=dict(color="#22c55e", width=2, dash="dot")))
fig.add_trace(go.Scatter(x=forecast_dates, y=upper, name="Upper 95% CI",
                          line=dict(color="rgba(34,197,94,0.3)", width=0)))
fig.add_trace(go.Scatter(x=forecast_dates, y=lower, name="Lower 95% CI",
                          fill="tonexty", fillcolor="rgba(34,197,94,0.1)",
                          line=dict(color="rgba(34,197,94,0.3)", width=0)))

fig.update_layout(height=500, template="plotly_dark", title=f"{symbol} — {horizon}h Forecast",
                   paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

# Metrics
c1, c2, c3, c4 = st.columns(4)
with c1:
    change = (predictions[-1] / last_price - 1) * 100
    st.metric("Predicted Price", f"${predictions[-1]:,.2f}", f"{change:+.2f}%")
with c2:
    st.metric("Avg Confidence", f"{np.mean(confidence):.1%}")
with c3:
    st.metric("Prediction Range", f"${lower[-1]:,.0f} — ${upper[-1]:,.0f}")
with c4:
    direction = "📈 Bullish" if predictions[-1] > last_price else "📉 Bearish"
    st.metric("Direction", direction)

# Confidence heatmap
st.markdown("### 🎯 Confidence Decay Over Horizon")
conf_fig = go.Figure(go.Bar(x=list(range(1, horizon + 1)), y=confidence,
                              marker_color=[f"rgb({int(255*(1-c))},{int(255*c)},100)" for c in confidence]))
conf_fig.update_layout(height=250, template="plotly_dark", xaxis_title="Hours Ahead",
                        yaxis_title="Confidence", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(conf_fig, use_container_width=True)
