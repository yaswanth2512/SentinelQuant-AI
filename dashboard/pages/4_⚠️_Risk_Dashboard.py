"""SentinelQuant AI — Risk Monitoring Dashboard"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np, pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.market_data.historical import HistoricalDataManager
from core.analytics.risk_metrics import RiskMetricsEngine

st.set_page_config(page_title="Risk Monitor | SentinelQuant AI", page_icon="⚠️", layout="wide")
st.markdown("# ⚠️ Risk Monitoring Dashboard")

data_mgr = HistoricalDataManager()
risk_engine = RiskMetricsEngine()

symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"])
df = data_mgr.generate_synthetic_data(symbol, days=365)
returns = df["close"].pct_change().dropna()
report = risk_engine.full_risk_report(returns)

# Top metrics
c1, c2, c3, c4, c5 = st.columns(5)
with c1: st.metric("Sharpe Ratio", f"{report['sharpe_ratio']:.3f}")
with c2: st.metric("Sortino Ratio", f"{report['sortino_ratio']:.3f}")
with c3: st.metric("Max Drawdown", f"{report['max_drawdown']:.2%}")
with c4: st.metric("VaR (95%)", f"{report['var_95']:.4%}")
with c5: st.metric("Win Rate", f"{report['win_rate']:.2%}")

# Drawdown chart
dd_info = risk_engine.max_drawdown(returns)
dd_series = dd_info["drawdown_series"]
fig = go.Figure()
fig.add_trace(go.Scatter(x=dd_series.index, y=dd_series, fill="tozeroy",
                          fillcolor="rgba(239,68,68,0.2)", line=dict(color="#ef4444", width=1.5), name="Drawdown"))
fig.update_layout(height=300, template="plotly_dark", title="Drawdown Profile",
                   yaxis_title="Drawdown", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig, use_container_width=True)

# Rolling Sharpe
st.markdown("### Rolling Sharpe Ratio")
rolling_sr = risk_engine.rolling_sharpe(returns, 30)
fig2 = go.Figure()
fig2.add_trace(go.Scatter(x=rolling_sr.index, y=rolling_sr, line=dict(color="#818cf8", width=1.5)))
fig2.add_hline(y=0, line_dash="dash", line_color="red", opacity=0.5)
fig2.add_hline(y=1, line_dash="dash", line_color="green", opacity=0.3)
fig2.update_layout(height=300, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig2, use_container_width=True)

# Return distribution
st.markdown("### Return Distribution")
fig3 = go.Figure()
fig3.add_trace(go.Histogram(x=returns, nbinsx=100, marker_color="#818cf8", opacity=0.7, name="Returns"))
fig3.add_vline(x=report["var_95"], line_dash="dash", line_color="red", annotation_text="VaR 95%")
fig3.add_vline(x=report["var_99"], line_dash="dash", line_color="orange", annotation_text="VaR 99%")
fig3.update_layout(height=300, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig3, use_container_width=True)

# Risk table
st.markdown("### 📋 Comprehensive Risk Metrics")
risk_df = pd.DataFrame([{k: v for k, v in report.items() if k != "drawdown_series"}]).T
risk_df.columns = ["Value"]
st.dataframe(risk_df, use_container_width=True)
