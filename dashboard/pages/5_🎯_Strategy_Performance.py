"""SentinelQuant AI — Strategy Performance Dashboard"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np, pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.market_data.historical import HistoricalDataManager
from core.analytics.regime_detection import RegimeDetector

st.set_page_config(page_title="Strategy | SentinelQuant AI", page_icon="🎯", layout="wide")
st.markdown("# 🎯 Strategy Performance Dashboard")

data_mgr = HistoricalDataManager()

symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT"])
df = data_mgr.generate_synthetic_data(symbol, days=365)

# Regime analysis
detector = RegimeDetector(n_regimes=3)
regime_summary = detector.regime_summary(df)

c1, c2, c3 = st.columns(3)
with c1:
    st.metric("Current Regime", regime_summary["current_label"].replace("_", " ").title())
with c2:
    st.metric("Stability Score", f"{regime_summary['stability_score']:.2%}")
with c3:
    st.metric("Regime Shifts (30d)", regime_summary["regime_transitions_30d"])

# Regime probabilities
st.markdown("### 🎲 Regime Probabilities")
probs = regime_summary["regime_probabilities"]
fig = go.Figure(go.Bar(x=list(probs.keys()), y=list(probs.values()),
                         marker_color=["#22c55e", "#818cf8", "#ef4444"]))
fig.update_layout(height=300, template="plotly_dark", yaxis_title="Probability",
                   paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

# Price with regime overlay
st.markdown("### 📊 Price with Regime Overlay")
regimes = detector.predict(df)
fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=df.index, y=df["close"], line=dict(color="#818cf8", width=1.5), name="Price"))
# Color background by regime
for regime_val in regimes.unique():
    mask = regimes == regime_val
    colors = {0: "rgba(34,197,94,0.1)", 1: "rgba(129,140,248,0.1)", 2: "rgba(239,68,68,0.1)"}
    dates = df.index[mask]
    if len(dates) > 0:
        fig2.add_vrect(x0=dates[0], x1=dates[-1], fillcolor=colors.get(regime_val, "rgba(128,128,128,0.1)"),
                        layer="below", line_width=0)
fig2.update_layout(height=400, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig2, use_container_width=True)
