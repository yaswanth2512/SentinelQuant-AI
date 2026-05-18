"""
SentinelQuant AI — Streamlit Dashboard
========================================
Advanced multi-page dashboard with Plotly visualizations.
"""
import streamlit as st
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

st.set_page_config(
    page_title="SentinelQuant AI",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS for premium look
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="st-"] {
    font-family: 'Inter', sans-serif;
}

.main .block-container {
    padding-top: 1rem;
    max-width: 1400px;
}

.stMetric {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    border: 1px solid rgba(99, 102, 241, 0.2);
    border-radius: 12px;
    padding: 1rem;
}

div[data-testid="stMetricValue"] {
    font-size: 1.8rem;
    font-weight: 700;
}

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    background: rgba(26, 26, 46, 0.8);
    border-radius: 12px;
    padding: 4px;
}

.stTabs [data-baseweb="tab"] {
    border-radius: 8px;
    padding: 8px 16px;
}

h1 { color: #818cf8; font-weight: 700; }
h2 { color: #a5b4fc; font-weight: 600; }
h3 { color: #c7d2fe; font-weight: 500; }

.alert-critical { background: rgba(239, 68, 68, 0.15); border-left: 4px solid #ef4444; padding: 12px; border-radius: 8px; margin: 8px 0; }
.alert-high { background: rgba(249, 115, 22, 0.15); border-left: 4px solid #f97316; padding: 12px; border-radius: 8px; margin: 8px 0; }
.alert-medium { background: rgba(234, 179, 8, 0.15); border-left: 4px solid #eab308; padding: 12px; border-radius: 8px; margin: 8px 0; }
.alert-info { background: rgba(99, 102, 241, 0.15); border-left: 4px solid #6366f1; padding: 12px; border-radius: 8px; margin: 8px 0; }

.status-badge {
    display: inline-block;
    padding: 4px 12px;
    border-radius: 20px;
    font-size: 0.8rem;
    font-weight: 600;
}
.status-healthy { background: rgba(34, 197, 94, 0.2); color: #22c55e; }
.status-warning { background: rgba(234, 179, 8, 0.2); color: #eab308; }
.status-critical { background: rgba(239, 68, 68, 0.2); color: #ef4444; }
</style>
""", unsafe_allow_html=True)

# ── Sidebar ──────────────────────────────────────────────────
with st.sidebar:
    st.markdown("# 🛡️ SentinelQuant AI")
    st.markdown("*Autonomous Crypto Market Intelligence*")
    st.divider()
    st.markdown("### System Status")
    st.markdown('<span class="status-badge status-healthy">● All Systems Operational</span>', unsafe_allow_html=True)
    st.divider()
    st.markdown("### Quick Stats")
    st.metric("Active Agents", "5/5")
    st.metric("Monitored Assets", "8")
    st.metric("Pending Alerts", "3")
    st.divider()
    st.markdown("### Navigation")
    st.markdown("""
    - 📊 Live Market
    - 🤖 AI Forecast
    - 📈 Volatility Monitor
    - ⚠️ Risk Dashboard
    - 🎯 Strategy Performance
    - 🧠 Sentiment Intel
    - 🔄 Backtesting
    - 🚨 Alert Center
    """)

# ── Main Content ─────────────────────────────────────────────
st.markdown("# 🛡️ SentinelQuant AI — Command Center")
st.markdown("*Autonomous Crypto Market Monitoring and Strategy Intelligence Platform*")

# Top metrics row
col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("BTC/USDT", "$67,432.18", "+2.4%")
with col2:
    st.metric("ETH/USDT", "$3,891.55", "+1.8%")
with col3:
    st.metric("Market Regime", "Trending", "Bullish")
with col4:
    st.metric("Vol Regime", "Normal", "-12%")
with col5:
    st.metric("Fear/Greed", "62", "Greed")

st.divider()
st.info("👈 Use the sidebar navigation or page tabs above to explore detailed dashboards.")
