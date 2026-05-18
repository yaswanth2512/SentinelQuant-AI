"""SentinelQuant AI — Sentiment Intelligence Dashboard"""
import streamlit as st
import plotly.graph_objects as go
import numpy as np, pandas as pd
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

st.set_page_config(page_title="Sentiment | SentinelQuant AI", page_icon="🧠", layout="wide")
st.markdown("# 🧠 Sentiment Intelligence Dashboard")

np.random.seed(42)

# Fear & Greed gauge
fgi = np.random.randint(20, 80)
fgi_label = "Extreme Fear" if fgi < 25 else "Fear" if fgi < 45 else "Neutral" if fgi < 55 else "Greed" if fgi < 75 else "Extreme Greed"

c1, c2, c3, c4 = st.columns(4)
with c1: st.metric("Fear & Greed Index", fgi, fgi_label)
with c2: st.metric("News Sentiment", f"{np.random.uniform(-1,1):.3f}")
with c3: st.metric("Social Sentiment", f"{np.random.uniform(-1,1):.3f}")
with c4: st.metric("Composite Score", f"{np.random.uniform(-1,1):.3f}")

# FGI gauge
fig = go.Figure(go.Indicator(mode="gauge+number+delta", value=fgi,
    gauge={"axis": {"range": [0, 100]},
           "bar": {"color": "#818cf8"},
           "steps": [{"range": [0, 25], "color": "#ef4444"}, {"range": [25, 45], "color": "#f97316"},
                     {"range": [45, 55], "color": "#eab308"}, {"range": [55, 75], "color": "#84cc16"},
                     {"range": [75, 100], "color": "#22c55e"}]},
    title={"text": "Fear & Greed Index"}))
fig.update_layout(height=350, paper_bgcolor="rgba(0,0,0,0)", font=dict(color="white"))
st.plotly_chart(fig, use_container_width=True)

# Sentiment timeline
st.markdown("### 📊 Sentiment Timeline (30 days)")
dates = pd.date_range(end=pd.Timestamp.now(), periods=30, freq="D")
sentiment_data = pd.DataFrame({
    "date": dates,
    "news": np.random.uniform(-1, 1, 30).cumsum() / 10,
    "twitter": np.random.uniform(-1, 1, 30).cumsum() / 10,
    "reddit": np.random.uniform(-1, 1, 30).cumsum() / 10,
})
fig2 = go.Figure()
for col, color in [("news", "#818cf8"), ("twitter", "#22c55e"), ("reddit", "#f59e0b")]:
    fig2.add_trace(go.Scatter(x=sentiment_data["date"], y=sentiment_data[col], name=col.title(), line=dict(color=color, width=2)))
fig2.add_hline(y=0, line_dash="dash", line_color="white", opacity=0.3)
fig2.update_layout(height=350, template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)")
st.plotly_chart(fig2, use_container_width=True)

# Funding rates
st.markdown("### 💰 Funding Rates")
funding = pd.DataFrame({
    "Asset": ["BTC", "ETH", "SOL", "BNB", "XRP", "ADA"],
    "Rate (%)": [round(np.random.uniform(-0.01, 0.03), 4) for _ in range(6)],
    "Direction": [np.random.choice(["Long Heavy", "Short Heavy", "Balanced"]) for _ in range(6)]
})
st.dataframe(funding, use_container_width=True)
