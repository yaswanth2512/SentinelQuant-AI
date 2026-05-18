"""
SentinelQuant AI — Base Monitoring Agent
==========================================
Abstract base class for all autonomous monitoring agents.
Defines the agent lifecycle, state management, and alert protocol.
"""
from __future__ import annotations
import asyncio
from abc import ABC, abstractmethod
from datetime import datetime, timezone
from enum import Enum
from typing import Any, Dict, List, Optional
from dataclasses import dataclass, field
from loguru import logger


class AlertSeverity(str, Enum):
    INFO = "info"
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class AgentStatus(str, Enum):
    IDLE = "idle"
    RUNNING = "running"
    PAUSED = "paused"
    ERROR = "error"


@dataclass
class Alert:
    """Structured alert emitted by monitoring agents."""
    agent_id: str
    agent_name: str
    severity: AlertSeverity
    title: str
    message: str
    data: Dict[str, Any] = field(default_factory=dict)
    timestamp: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    acknowledged: bool = False

    def to_dict(self) -> Dict:
        return {
            "agent_id": self.agent_id, "agent_name": self.agent_name,
            "severity": self.severity.value, "title": self.title,
            "message": self.message, "data": self.data,
            "timestamp": self.timestamp, "acknowledged": self.acknowledged,
        }


class BaseMonitoringAgent(ABC):
    """
    Abstract base for autonomous monitoring agents.
    
    Lifecycle: initialize → run_cycle (repeating) → shutdown
    Each cycle: collect_data → analyze → generate_alerts → report
    """
    def __init__(self, agent_id: str, name: str, interval_seconds: int = 60):
        self.agent_id = agent_id
        self.name = name
        self.interval = interval_seconds
        self.status = AgentStatus.IDLE
        self.alerts: List[Alert] = []
        self._running = False
        self._cycle_count = 0
        self._last_run: Optional[str] = None
        self._alert_cooldowns: Dict[str, datetime] = {}
        logger.info(f"Agent initialized: {self.name} ({self.agent_id})")

    @abstractmethod
    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Core analysis logic — must be implemented by subclasses."""
        ...

    @abstractmethod
    async def collect_data(self) -> Dict[str, Any]:
        """Collect data needed for analysis."""
        ...

    def emit_alert(self, severity: AlertSeverity, title: str, message: str,
                   data: Optional[Dict] = None, cooldown_key: Optional[str] = None) -> Optional[Alert]:
        """Emit an alert with optional cooldown to prevent alert fatigue."""
        if cooldown_key:
            last = self._alert_cooldowns.get(cooldown_key)
            if last and (datetime.now(timezone.utc) - last).seconds < 900:
                return None
            self._alert_cooldowns[cooldown_key] = datetime.now(timezone.utc)

        alert = Alert(agent_id=self.agent_id, agent_name=self.name,
                      severity=severity, title=title, message=message, data=data or {})
        self.alerts.append(alert)
        logger.warning(f"ALERT [{severity.value}] {self.name}: {title}")
        return alert

    async def run_cycle(self) -> Dict[str, Any]:
        """Execute one monitoring cycle."""
        self._cycle_count += 1
        self._last_run = datetime.now(timezone.utc).isoformat()
        try:
            data = await self.collect_data()
            result = await self.analyze(data)
            return {"status": "ok", "cycle": self._cycle_count, "result": result}
        except Exception as e:
            logger.error(f"Agent {self.name} cycle error: {e}")
            return {"status": "error", "cycle": self._cycle_count, "error": str(e)}

    async def run_continuous(self) -> None:
        """Run agent in continuous monitoring loop."""
        self._running = True
        self.status = AgentStatus.RUNNING
        logger.info(f"Agent {self.name} starting continuous monitoring")
        while self._running:
            await self.run_cycle()
            await asyncio.sleep(self.interval)
        self.status = AgentStatus.IDLE

    def stop(self):
        self._running = False
        self.status = AgentStatus.IDLE

    def get_status(self) -> Dict:
        return {
            "agent_id": self.agent_id, "name": self.name,
            "status": self.status.value, "cycles": self._cycle_count,
            "last_run": self._last_run, "pending_alerts": len([a for a in self.alerts if not a.acknowledged]),
        }
