"""
SentinelQuant AI — Seed Script
================================
Generates synthetic data and runs initial agent cycles for demo.
"""
import sys, os, asyncio
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.market_data.historical import HistoricalDataManager
from core.agents.orchestrator import AgentOrchestrator
from loguru import logger


async def main():
    logger.info("=== SentinelQuant AI — Seed Data Generation ===")

    # Generate synthetic data for all symbols
    mgr = HistoricalDataManager()
    symbols = ["BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT"]

    for sym in symbols:
        for tf in ["1h", "4h", "1d"]:
            df = mgr.generate_synthetic_data(sym, days=365, timeframe=tf)
            mgr.save_to_cache(df, sym, tf, "synthetic")
            logger.info(f"Generated {sym} | {tf} | {len(df)} rows")

    # Run agents once
    logger.info("\n=== Running Agent Orchestrator ===")
    orchestrator = AgentOrchestrator()
    results = await orchestrator.run_all_agents()
    briefing = orchestrator.generate_market_briefing(results)
    print(briefing)

    logger.info("=== Seed complete ===")


if __name__ == "__main__":
    asyncio.run(main())
