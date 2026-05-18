"""SentinelQuant AI — Agents API Routes"""
from fastapi import APIRouter
from core.agents.orchestrator import AgentOrchestrator

router = APIRouter()
orchestrator = AgentOrchestrator()


@router.get("/status")
async def agent_status():
    return orchestrator.get_system_status()


@router.post("/run")
async def run_agents():
    results = await orchestrator.run_all_agents()
    briefing = orchestrator.generate_market_briefing(results)
    return {"results": {k: v.get("status", "unknown") for k, v in results.items()}, "briefing": briefing}


@router.get("/briefing")
async def market_briefing():
    results = await orchestrator.run_all_agents()
    return {"briefing": orchestrator.generate_market_briefing(results)}
