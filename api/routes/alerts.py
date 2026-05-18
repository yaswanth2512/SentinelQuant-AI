"""SentinelQuant AI — Alerts API Routes"""
from fastapi import APIRouter
from core.agents.orchestrator import AgentOrchestrator

router = APIRouter()
orchestrator = AgentOrchestrator()


@router.get("/")
async def get_alerts(severity: str = None):
    return {"alerts": orchestrator.get_all_alerts(severity_filter=severity)}


@router.get("/summary")
async def alert_summary():
    alerts = orchestrator.get_all_alerts()
    return {
        "total": len(alerts),
        "critical": len([a for a in alerts if a["severity"] == "critical"]),
        "high": len([a for a in alerts if a["severity"] == "high"]),
        "medium": len([a for a in alerts if a["severity"] == "medium"]),
    }
