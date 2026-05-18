"""
SentinelQuant AI — Agent Runner Script
========================================
Starts the agent orchestrator in continuous monitoring mode.
"""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.agents.orchestrator import AgentOrchestrator
from config.logging_config import configure_logging


async def main():
    configure_logging()
    orchestrator = AgentOrchestrator()
    try:
        await orchestrator.run_continuous(interval=300)
    except KeyboardInterrupt:
        orchestrator.stop()
        print("\n🛑 Agent orchestrator stopped.")


if __name__ == "__main__":
    asyncio.run(main())
