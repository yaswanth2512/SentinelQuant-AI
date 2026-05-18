"""
SentinelQuant AI — Strategy Monitoring Agent
==============================================
Detects strategy decay, signal weakness, and regime shifts.
"""
from __future__ import annotations
from typing import Any, Dict
import numpy as np
import pandas as pd
from core.agents.base_agent import BaseMonitoringAgent, AlertSeverity
from core.analytics.technical_indicators import TechnicalIndicatorEngine
from core.analytics.regime_detection import RegimeDetector
from core.market_data.historical import HistoricalDataManager
from loguru import logger


class StrategyMonitoringAgent(BaseMonitoringAgent):
    """Monitors strategy health, signal strength, and market regime alignment."""

    def __init__(self):
        super().__init__(agent_id="strategy_monitor", name="Strategy Monitoring Agent", interval_seconds=600)
        self.indicator_engine = TechnicalIndicatorEngine()
        self.regime_detector = RegimeDetector(n_regimes=3)
        self.data_mgr = HistoricalDataManager()
        self._prev_regime = None

    async def collect_data(self) -> Dict[str, Any]:
        data = {}
        for sym in ["BTC/USDT", "ETH/USDT"]:
            df = self.data_mgr.generate_synthetic_data(sym, days=180)
            data[sym] = df
        return data

    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        results = {}
        for sym, df in data.items():
            enriched = self.indicator_engine.compute_all(df)
            signal_summary = self.indicator_engine.generate_signal_summary(enriched)
            regime = self.regime_detector.regime_summary(df)

            # Strategy decay detection: rolling win rate declining
            returns = df["close"].pct_change().dropna()
            rolling_wr = (returns > 0).rolling(30).mean()
            wr_trend = rolling_wr.iloc[-1] - rolling_wr.iloc[-30] if len(rolling_wr) > 30 else 0

            results[sym] = {"signals": signal_summary, "regime": regime, "wr_trend": float(wr_trend)}

            # Regime shift alert
            current_regime = regime["current_label"]
            if self._prev_regime and current_regime != self._prev_regime:
                self.emit_alert(AlertSeverity.MEDIUM, f"Regime Shift — {sym}",
                    f"Market regime changed: {self._prev_regime} → {current_regime}",
                    data=regime, cooldown_key=f"regime_{sym}")
            self._prev_regime = current_regime

            # Strategy decay alert
            if wr_trend < -0.1:
                self.emit_alert(AlertSeverity.HIGH, f"Strategy Decay — {sym}",
                    f"Win rate declining by {wr_trend:.2%} over 30 periods",
                    cooldown_key=f"decay_{sym}")

            # Signal divergence
            if signal_summary.get("momentum", {}).get("rsi_condition") == "overbought" and \
               signal_summary.get("trend", {}).get("direction") == "bearish":
                self.emit_alert(AlertSeverity.MEDIUM, f"Signal Divergence — {sym}",
                    "RSI overbought in bearish trend — potential reversal signal",
                    cooldown_key=f"diverge_{sym}")

        logger.info(f"Strategy monitoring complete for {len(data)} assets")
        return results
