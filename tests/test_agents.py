"""SentinelQuant AI — Unit Tests for Autonomous Agents"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import asyncio
from core.agents.volatility_agent import VolatilityMonitoringAgent
from core.agents.risk_agent import RiskAnalysisAgent
from core.agents.sentiment_agent import SentimentIntelligenceAgent
from core.agents.execution_agent import ExecutionWatchdogAgent
from core.agents.orchestrator import AgentOrchestrator


@pytest.fixture
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


class TestVolatilityAgent:
    def test_init(self):
        agent = VolatilityMonitoringAgent()
        assert agent.agent_id == "vol_monitor"
        assert agent.status.value == "idle"

    @pytest.mark.asyncio
    async def test_run_cycle(self):
        agent = VolatilityMonitoringAgent()
        result = await agent.run_cycle()
        assert result["status"] == "ok"


class TestRiskAgent:
    @pytest.mark.asyncio
    async def test_run_cycle(self):
        agent = RiskAnalysisAgent()
        result = await agent.run_cycle()
        assert result["status"] == "ok"


class TestSentimentAgent:
    @pytest.mark.asyncio
    async def test_run_cycle(self):
        agent = SentimentIntelligenceAgent()
        result = await agent.run_cycle()
        assert result["status"] == "ok"
        assert "fear_greed_index" in result["result"]


class TestExecutionAgent:
    @pytest.mark.asyncio
    async def test_run_cycle(self):
        agent = ExecutionWatchdogAgent()
        result = await agent.run_cycle()
        assert result["status"] == "ok"


class TestOrchestrator:
    @pytest.mark.asyncio
    async def test_run_all_agents(self):
        orch = AgentOrchestrator()
        results = await orch.run_all_agents()
        assert "volatility" in results
        assert "risk" in results

    def test_system_status(self):
        orch = AgentOrchestrator()
        status = orch.get_system_status()
        assert "agents" in status
        assert len(status["agents"]) == 5
