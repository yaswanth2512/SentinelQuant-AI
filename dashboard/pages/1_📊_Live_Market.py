"""SentinelQuant AI — Live Market Dashboard"""
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from core.market_data.historical import HistoricalDataManager
from core.analytics.technical_indicators import TechnicalIndicatorEngine

st.set_page_config(page_title="Live Market | SentinelQuant AI", page_icon="📊", layout="wide")
st.markdown("# 📊 Live Market Dashboard")

data_mgr = HistoricalDataManager()

col1, col2 = st.columns([1, 3])
with col1:
    symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT"])
    timeframe = st.selectbox("Timeframe", ["1h", "4h", "1d"])
    days = st.slider("History (days)", 30, 365, 90)
    show_indicators = st.multiselect("Indicators", ["SMA 20", "SMA 50", "SMA 200", "Bollinger Bands", "VWAP"], default=["SMA 20", "SMA 50"])

# Generate data
df = data_mgr.generate_synthetic_data(symbol, days=days, timeframe=timeframe)
enriched = TechnicalIndicatorEngine.compute_all(df)

with col2:
    # Candlestick chart
    fig = make_subplots(rows=3, cols=1, shared_xaxes=True, vertical_spacing=0.03,
                         row_heights=[0.6, 0.2, 0.2],
                         subplot_titles=["Price", "Volume", "RSI"])
    
    fig.add_trace(go.Candlestick(x=df.index, open=df["open"], high=df["high"],
                                   low=df["low"], close=df["close"], name="OHLC",
                                   increasing_line_color="#22c55e", decreasing_line_color="#ef4444"), row=1, col=1)
    
    if "SMA 20" in show_indicators:
        fig.add_trace(go.Scatter(x=enriched.index, y=enriched["sma_20"], name="SMA 20",
                                  line=dict(color="#818cf8", width=1.5)), row=1, col=1)
    if "SMA 50" in show_indicators:
        fig.add_trace(go.Scatter(x=enriched.index, y=enriched["sma_50"], name="SMA 50",
                                  line=dict(color="#f59e0b", width=1.5)), row=1, col=1)
    if "SMA 200" in show_indicators:
        fig.add_trace(go.Scatter(x=enriched.index, y=enriched["sma_200"], name="SMA 200",
                                  line=dict(color="#ef4444", width=1.5)), row=1, col=1)
    if "Bollinger Bands" in show_indicators:
        fig.add_trace(go.Scatter(x=enriched.index, y=enriched["bb_upper"], name="BB Upper",
                                  line=dict(color="rgba(99,102,241,0.3)", dash="dash")), row=1, col=1)
        fig.add_trace(go.Scatter(x=enriched.index, y=enriched["bb_lower"], name="BB Lower",
                                  fill="tonexty", fillcolor="rgba(99,102,241,0.05)",
                                  line=dict(color="rgba(99,102,241,0.3)", dash="dash")), row=1, col=1)

    colors = ["#22c55e" if c >= o else "#ef4444" for c, o in zip(df["close"], df["open"])]
    fig.add_trace(go.Bar(x=df.index, y=df["volume"], name="Volume", marker_color=colors, opacity=0.5), row=2, col=1)
    
    fig.add_trace(go.Scatter(x=enriched.index, y=enriched["rsi_14"], name="RSI 14",
                              line=dict(color="#a855f7", width=1.5)), row=3, col=1)
    fig.add_hline(y=70, line_dash="dash", line_color="red", opacity=0.5, row=3, col=1)
    fig.add_hline(y=30, line_dash="dash", line_color="green", opacity=0.5, row=3, col=1)
    
    fig.update_layout(height=700, template="plotly_dark", showlegend=True,
                       xaxis_rangeslider_visible=False,
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

# Signal summary
st.markdown("### 📋 Technical Signal Summary")
summary = TechnicalIndicatorEngine.generate_signal_summary(enriched)

c1, c2, c3, c4 = st.columns(4)
with c1:
    st.metric("Trend", summary["trend"]["direction"].upper())
    st.metric("ADX (Trend Strength)", f"{summary['trend']['adx']:.1f}")
with c2:
    st.metric("RSI (14)", f"{summary['momentum']['rsi_14']:.1f}")
    st.metric("RSI Condition", summary["momentum"]["rsi_condition"].upper())
with c3:
    st.metric("MACD Signal", summary["momentum"]["macd_signal"].upper())
    st.metric("Stochastic %K", f"{summary['momentum']['stochastic_k']:.1f}")
with c4:
    st.metric("BB Position", summary["volatility"]["price_vs_bb"].replace("_", " ").upper())
    st.metric("ATR", f"{summary['volatility']['atr']:.2f}")
