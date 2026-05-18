"""SentinelQuant AI — Alert Center Dashboard"""
import streamlit as st
import asyncio
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from core.agents.orchestrator import AgentOrchestrator

st.set_page_config(page_title="Alert Center | SentinelQuant AI", page_icon="🚨", layout="wide")
st.markdown("# 🚨 Autonomous Alert Center")

orchestrator = AgentOrchestrator()

if st.button("🔄 Run All Agents & Refresh Alerts", type="primary"):
    with st.spinner("Running autonomous monitoring agents..."):
        results = asyncio.run(orchestrator.run_all_agents())
    st.success("All agents completed successfully!")

    # Briefing
    briefing = orchestrator.generate_market_briefing(results)
    st.markdown("### 📋 Market Intelligence Briefing")
    st.code(briefing, language="text")

# Agent Status
st.markdown("### 🤖 Agent Status")
status = orchestrator.get_system_status()
cols = st.columns(5)
for i, (name, info) in enumerate(status["agents"].items()):
    with cols[i]:
        st.markdown(f"**{info['name'][:20]}**")
        st.metric("Cycles", info["cycles"])
        st.metric("Alerts", info["pending_alerts"])

# Alert Feed
st.markdown("### 🔔 Alert Feed")
severity_filter = st.selectbox("Filter by Severity", [None, "critical", "high", "medium", "low", "info"])
alerts = orchestrator.get_all_alerts(severity_filter=severity_filter)

if alerts:
    for alert in alerts[:20]:
        sev = alert["severity"]
        icon = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🔵", "info": "⚪"}.get(sev, "⚪")
        css_class = f"alert-{sev}" if sev in ["critical", "high", "medium"] else "alert-info"
        st.markdown(f"""
        <div class="{css_class}">
            <strong>{icon} [{sev.upper()}] {alert['title']}</strong><br>
            <small>{alert['agent_name']} — {alert['timestamp']}</small><br>
            {alert['message']}
        </div>
        """, unsafe_allow_html=True)
else:
    st.info("No alerts to display. Run the agents to generate monitoring data.")
