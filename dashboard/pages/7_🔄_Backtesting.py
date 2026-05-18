"""SentinelQuant AI — Backtesting Dashboard"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np, pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.market_data.historical import HistoricalDataManager
from core.backtesting.engine import BacktestEngine
from core.backtesting.strategies import MomentumStrategy, MeanReversionStrategy, TrendFollowingStrategy

st.set_page_config(page_title="Backtesting | SentinelQuant AI", page_icon="🔄", layout="wide")
st.markdown("# 🔄 Backtesting Laboratory")

data_mgr = HistoricalDataManager()

c1, c2, c3 = st.columns(3)
with c1: symbol = st.selectbox("Symbol", ["BTC/USDT", "ETH/USDT", "SOL/USDT"])
with c2: days = st.slider("Backtest Period (days)", 90, 730, 365)
with c3:
    strat_name = st.selectbox("Strategy", ["Momentum (RSI+MACD)", "Mean Reversion (BB)", "Trend Following (SMA+ADX)"])

strategies_map = {"Momentum (RSI+MACD)": MomentumStrategy(), "Mean Reversion (BB)": MeanReversionStrategy(),
                   "Trend Following (SMA+ADX)": TrendFollowingStrategy()}
strategy = strategies_map[strat_name]

if st.button("▶️ Run Backtest", type="primary"):
    df = data_mgr.generate_synthetic_data(symbol, days=days)
    engine = BacktestEngine()

    with st.spinner("Running backtest..."):
        result = engine.run(df, strategy)

    # Top metrics
    c1, c2, c3, c4, c5 = st.columns(5)
    with c1: st.metric("Total Return", f"{result['total_return']:.2%}")
    with c2: st.metric("Sharpe Ratio", f"{result['sharpe_ratio']:.3f}")
    with c3: st.metric("Max Drawdown", f"{result['max_drawdown']:.2%}")
    with c4: st.metric("Win Rate", f"{result['win_rate']:.2%}")
    with c5: st.metric("Total Trades", result["total_trades"])

    # Equity curve
    st.markdown("### 📈 Equity Curve")
    eq = result["equity_curve"]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=eq.index, y=eq, fill="tozeroy", fillcolor="rgba(129,140,248,0.2)",
                              line=dict(color="#818cf8", width=2), name="Portfolio Value"))
    fig.add_hline(y=100000, line_dash="dash", line_color="white", opacity=0.3, annotation_text="Initial Capital")
    fig.update_layout(height=400, template="plotly_dark", yaxis_title="Portfolio Value ($)",
                       paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
    st.plotly_chart(fig, use_container_width=True)

    # Trade log
    st.markdown("### 📋 Recent Trades")
    if result["trades"]:
        trades_df = pd.DataFrame(result["trades"])
        trades_df["pnl"] = trades_df["pnl"].round(2)
        st.dataframe(trades_df, use_container_width=True)

    # Strategy comparison
    st.markdown("### 🏆 Strategy Comparison")
    all_strats = [MomentumStrategy(), MeanReversionStrategy(), TrendFollowingStrategy()]
    comparison = engine.compare_strategies(df, all_strats)
    st.dataframe(comparison.style.format({
        "total_return": "{:.2%}", "sharpe_ratio": "{:.3f}",
        "max_drawdown": "{:.2%}", "win_rate": "{:.2%}", "profit_factor": "{:.2f}"
    }), use_container_width=True)
