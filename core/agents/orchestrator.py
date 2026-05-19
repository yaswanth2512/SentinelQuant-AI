"""
SentinelQuant AI — Agent Orchestrator
=======================================
Multi-agent orchestration engine with LangChain integration.
Coordinates all monitoring agents, aggregates alerts, and generates AI summaries.
"""
from __future__ import annotations
import asyncio
import os
from typing import Any, Dict, List, Optional
from datetime import datetime, timezone
from loguru import logger

from core.ipc.tcp_client import CppIpcClient

from core.agents.base_agent import BaseMonitoringAgent, Alert
from core.agents.volatility_agent import VolatilityMonitoringAgent
from core.agents.risk_agent import RiskAnalysisAgent
from core.agents.strategy_agent import StrategyMonitoringAgent
from core.agents.sentiment_agent import SentimentIntelligenceAgent
from core.agents.execution_agent import ExecutionWatchdogAgent


class AgentOrchestrator:
    """
    Central orchestrator for all autonomous monitoring agents.
    
    Responsibilities:
    - Initialize and manage agent lifecycle
    - Coordinate parallel agent execution
    - Aggregate and prioritize alerts
    - Generate AI-powered market intelligence summaries
    """

    def __init__(self):
        self.agents: Dict[str, BaseMonitoringAgent] = {}
        self._running = False
        self.cpp_client = CppIpcClient(host="cpp_engine" if os.environ.get("DOCKER_ENV") else "127.0.0.1", port=9000)
        self._initialize_agents()
        logger.info(f"AgentOrchestrator initialized | agents={len(self.agents)}")

    def _initialize_agents(self):
        """Initialize all monitoring agents."""
        self.agents = {
            "volatility": VolatilityMonitoringAgent(),
            "risk": RiskAnalysisAgent(),
            "strategy": StrategyMonitoringAgent(),
            "sentiment": SentimentIntelligenceAgent(),
            "execution": ExecutionWatchdogAgent(),
        }

    async def run_all_agents(self) -> Dict[str, Any]:
        """Execute all agents concurrently and collect results."""
        tasks = {}
        for name, agent in self.agents.items():
            tasks[name] = asyncio.create_task(agent.run_cycle())

        results = {}
        for name, task in tasks.items():
            try:
                results[name] = await task
                self.cpp_client.send_metric(f"agent_{name}", 1.0)
            except Exception as e:
                logger.error(f"Agent {name} failed: {e}")
                results[name] = {"status": "error", "error": str(e)}
                self.cpp_client.send_metric(f"agent_{name}_error", 1.0)

        self.cpp_client.send_metric("orchestrator_cycle", 1.0)
        return results

    def get_all_alerts(self, severity_filter: Optional[str] = None) -> List[Dict]:
        """Aggregate alerts from all agents with optional severity filter."""
        all_alerts = []
        for agent in self.agents.values():
            for alert in agent.alerts:
                if severity_filter and alert.severity.value != severity_filter:
                    continue
                all_alerts.append(alert.to_dict())
                # Forward to C++ engine
                self.cpp_client.send_alert(alert.to_dict())
        all_alerts.sort(key=lambda a: a["timestamp"], reverse=True)
        return all_alerts

    def get_system_status(self) -> Dict:
        """Get comprehensive system status."""
        return {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "agents": {n: a.get_status() for n, a in self.agents.items()},
            "total_alerts": sum(len(a.alerts) for a in self.agents.values()),
            "critical_alerts": len([
                a for agent in self.agents.values()
                for a in agent.alerts if a.severity.value == "critical"
            ]),
        }

    def generate_market_briefing(self, results: Dict[str, Any]) -> str:
        """Generate an AI-style market intelligence briefing."""
        briefing = f"=== SentinelQuant AI — Market Intelligence Briefing ===\n"
        briefing += f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}\n\n"

        # Volatility section
        vol_data = results.get("volatility", {}).get("result", {})
        if vol_data:
            briefing += "📊 VOLATILITY STATUS\n"
            for sym, info in vol_data.items():
                regime = info.get("regime", "unknown")
                briefing += f"  • {sym}: Regime={regime} | Recent spikes={info.get('recent_spikes', 0)}\n"

        # Risk section
        risk_data = results.get("risk", {}).get("result", {})
        if risk_data:
            briefing += "\n⚠️ RISK ASSESSMENT\n"
            for sym, info in risk_data.items():
                rpt = info.get("risk_report", {})
                briefing += f"  • {sym}: Sharpe={rpt.get('sharpe_ratio', 0):.3f} | MaxDD={rpt.get('max_drawdown', 0):.2%}\n"

        # Sentiment section
        sent_data = results.get("sentiment", {}).get("result", {})
        if sent_data:
            briefing += f"\n🧠 SENTIMENT\n"
            briefing += f"  • Fear/Greed: {sent_data.get('fear_greed_index', 'N/A')} ({sent_data.get('fear_greed_label', '')})\n"
            briefing += f"  • Composite: {sent_data.get('composite_sentiment', 0):.3f} ({sent_data.get('sentiment_direction', '')})\n"

        # Alert summary
        alerts = self.get_all_alerts()
        critical = [a for a in alerts if a["severity"] == "critical"]
        high = [a for a in alerts if a["severity"] == "high"]
        briefing += f"\n🚨 ALERTS: {len(critical)} critical, {len(high)} high, {len(alerts)} total\n"
        for a in critical[:3]:
            briefing += f"  🔴 {a['title']}: {a['message']}\n"

        return briefing

    async def run_continuous(self, interval: int = 300):
        """Run all agents continuously."""
        self._running = True
        logger.info("Orchestrator starting continuous mode")
        while self._running:
            results = await self.run_all_agents()
            briefing = self.generate_market_briefing(results)
            logger.info(f"\n{briefing}")
            await asyncio.sleep(interval)

    def stop(self):
        self._running = False
        for agent in self.agents.values():
            agent.stop()
