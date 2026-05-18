"""SentinelQuant AI — Volatility Monitoring Dashboard"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import numpy as np
import pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.market_data.historical import HistoricalDataManager
from core.analytics.volatility import VolatilityAnalyzer

st.set_page_config(page_title="Volatility | SentinelQuant AI", page_icon="📈", layout="wide")
st.markdown("# 📈 Volatility Monitoring Dashboard")

data_mgr = HistoricalDataManager()
analyzer = VolatilityAnalyzer()

symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"])
df = data_mgr.generate_synthetic_data(symbol, days=180, timeframe="1h")
returns = np.log(df["close"] / df["close"].shift(1)).dropna()

# Volatility report
report = analyzer.full_volatility_report(df)

# Top metrics
c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Realized Vol (30d)", f"{report['current_volatility']['realized_30d']:.2%}")
with c2:
    st.metric("Parkinson Vol", f"{report['current_volatility']['parkinson_30d']:.2%}")
with c3:
    st.metric("Garman-Klass Vol", f"{report['current_volatility']['garman_klass_30d']:.2%}")
with c4:
    regime = report["regime"]
    color = "🔴" if regime == "extreme" else "🟠" if regime == "high" else "🟢"
    st.metric("Volatility Regime", f"{color} {regime.upper()}")

# Multi-estimator comparison
st.markdown("### Volatility Estimator Comparison")
rv = analyzer.realized_volatility(returns, 30)
pv = analyzer.parkinson_volatility(df, 30)
gkv = analyzer.garman_klass_volatility(df, 30)

fig = go.Figure()
fig.add_trace(go.Scatter(x=rv.index, y=rv, name="Realized", line=dict(color="#818cf8", width=1.5)))
fig.add_trace(go.Scatter(x=pv.index, y=pv, name="Parkinson", line=dict(color="#22c55e", width=1.5)))
fig.add_trace(go.Scatter(x=gkv.index, y=gkv, name="Garman-Klass", line=dict(color="#f59e0b", width=1.5)))
fig.update_layout(height=400, template="plotly_dark", yaxis_title="Annualized Volatility",
                   paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

# Volatility regime chart
st.markdown("### Volatility Regime Timeline")
regime_series = analyzer.volatility_regime(returns, 30)
regime_map = {"low": 0, "normal": 1, "high": 2, "extreme": 3}
regime_colors = {"low": "#22c55e", "normal": "#818cf8", "high": "#f97316", "extreme": "#ef4444"}
regime_numeric = regime_series.map(regime_map)

fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=regime_numeric.index, y=regime_numeric, mode="lines",
                            fill="tozeroy", fillcolor="rgba(129,140,248,0.2)",
                            line=dict(color="#818cf8", width=1.5)))
fig2.update_layout(height=250, template="plotly_dark", yaxis=dict(tickvals=[0,1,2,3], ticktext=["Low","Normal","High","Extreme"]),
                    paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig2, use_container_width=True)

# Spike detection
st.markdown("### ⚡ Volatility Spikes Detected")
spikes = analyzer.detect_volatility_spikes(returns, threshold_sigma=2.0)
if len(spikes) > 0:
    st.dataframe(spikes.tail(20), use_container_width=True)
else:
    st.success("No volatility spikes detected in the current window.")
