"""
SentinelQuant AI — Risk Analysis Agent
========================================
Monitors portfolio risk, drawdowns, and unstable market conditions.
"""
from __future__ import annotations
from typing import Any, Dict
import numpy as np
import pandas as pd
from core.agents.base_agent import BaseMonitoringAgent, AlertSeverity
from core.analytics.risk_metrics import RiskMetricsEngine
from core.market_data.historical import HistoricalDataManager
from loguru import logger


class RiskAnalysisAgent(BaseMonitoringAgent):
    """Autonomous risk monitoring with drawdown detection and Sharpe decay alerts."""

    def __init__(self, drawdown_threshold: float = 0.15):
        super().__init__(agent_id="risk_monitor", name="Risk Analysis Agent", interval_seconds=600)
        self.drawdown_threshold = drawdown_threshold
        self.risk_engine = RiskMetricsEngine()
        self.data_mgr = HistoricalDataManager()

    async def collect_data(self) -> Dict[str, Any]:
        data = {}
        for sym in ["BTC/USDT", "ETH/USDT"]:
            df = self.data_mgr.generate_synthetic_data(sym, days=180)
            data[sym] = df
        return data

    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        results = {}
        for sym, df in data.items():
            returns = df["close"].pct_change().dropna()
            report = self.risk_engine.full_risk_report(returns)
            dd_info = self.risk_engine.max_drawdown(returns)
            rolling_sharpe = self.risk_engine.rolling_sharpe(returns, 30)

            results[sym] = {"risk_report": report, "rolling_sharpe_latest": float(rolling_sharpe.iloc[-1]) if len(rolling_sharpe) > 0 else 0}

            # Drawdown alert
            if abs(report["max_drawdown"]) > self.drawdown_threshold:
                self.emit_alert(AlertSeverity.CRITICAL, f"Severe Drawdown — {sym}",
                    f"Max drawdown: {report['max_drawdown']:.2%} exceeds threshold {self.drawdown_threshold:.2%}",
                    data=report, cooldown_key=f"dd_{sym}")

            # Sharpe degradation alert
            if report["sharpe_ratio"] < 0:
                self.emit_alert(AlertSeverity.HIGH, f"Negative Sharpe — {sym}",
                    f"Sharpe ratio: {report['sharpe_ratio']:.3f}. Strategy may be underperforming.",
                    data=report, cooldown_key=f"sharpe_{sym}")

            # VaR breach alert
            latest_return = float(returns.iloc[-1])
            if latest_return < report["var_99"]:
                self.emit_alert(AlertSeverity.CRITICAL, f"VaR Breach — {sym}",
                    f"Latest return {latest_return:.4%} breached 99% VaR ({report['var_99']:.4%})",
                    data=report, cooldown_key=f"var_{sym}")

        logger.info(f"Risk analysis complete for {len(data)} assets")
        return results
