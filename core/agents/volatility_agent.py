"""
SentinelQuant AI — Volatility Monitoring Agent
================================================
Detects sudden volatility spikes, regime shifts, and abnormal movements.
"""
from __future__ import annotations
from typing import Any, Dict
import numpy as np
import pandas as pd
from loguru import logger
from core.agents.base_agent import BaseMonitoringAgent, AlertSeverity
from core.analytics.volatility import VolatilityAnalyzer
from core.market_data.historical import HistoricalDataManager


class VolatilityMonitoringAgent(BaseMonitoringAgent):
    """Monitors volatility across assets and detects anomalous conditions."""

    def __init__(self, symbols: list = None, threshold: float = 2.5):
        super().__init__(agent_id="vol_monitor", name="Volatility Monitoring Agent", interval_seconds=300)
        self.symbols = symbols or ["BTC/USDT", "ETH/USDT"]
        self.threshold = threshold
        self.analyzer = VolatilityAnalyzer()
        self.data_mgr = HistoricalDataManager()

    async def collect_data(self) -> Dict[str, Any]:
        data = {}
        for sym in self.symbols:
            df = self.data_mgr.generate_synthetic_data(sym, days=90, timeframe="1h")
            data[sym] = df
        return data

    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        results = {}
        for sym, df in data.items():
            returns = np.log(df["close"] / df["close"].shift(1)).dropna()
            # Current volatility analysis
            report = self.analyzer.full_volatility_report(df)
            # Spike detection
            spikes = self.analyzer.detect_volatility_spikes(returns, threshold_sigma=self.threshold)
            regime = self.analyzer.volatility_regime(returns).iloc[-1]

            results[sym] = {"report": report, "recent_spikes": len(spikes), "regime": regime}

            # Alert logic
            if regime == "extreme":
                self.emit_alert(AlertSeverity.CRITICAL, f"Extreme Volatility — {sym}",
                    f"{sym} is in extreme volatility regime. Realized vol: {report['current_volatility']['realized_30d']:.2%}",
                    data=report, cooldown_key=f"vol_extreme_{sym}")
            elif regime == "high":
                self.emit_alert(AlertSeverity.HIGH, f"High Volatility — {sym}",
                    f"{sym} volatility elevated. Regime: {regime}", data=report, cooldown_key=f"vol_high_{sym}")

            if len(spikes) > 0:
                latest_spike = spikes.iloc[-1]
                self.emit_alert(AlertSeverity.HIGH, f"Volatility Spike — {sym}",
                    f"Z-score: {latest_spike['z_score']:.2f} | Severity: {latest_spike['severity']}",
                    data={"spike": latest_spike.to_dict()}, cooldown_key=f"vol_spike_{sym}")

        logger.info(f"Volatility analysis complete for {len(data)} symbols")
        return results
