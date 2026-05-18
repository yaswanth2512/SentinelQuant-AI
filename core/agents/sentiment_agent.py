"""
SentinelQuant AI — Sentiment Intelligence Agent
=================================================
Analyzes crypto sentiment from news, social media, and market indicators.
"""
from __future__ import annotations
from typing import Any, Dict, List
import numpy as np
from datetime import datetime, timezone
from core.agents.base_agent import BaseMonitoringAgent, AlertSeverity
from loguru import logger


class SentimentIntelligenceAgent(BaseMonitoringAgent):
    """Aggregates and analyzes multi-source sentiment for crypto markets."""

    FEAR_GREED_LEVELS = {
        (0, 25): ("Extreme Fear", AlertSeverity.HIGH),
        (25, 45): ("Fear", AlertSeverity.MEDIUM),
        (45, 55): ("Neutral", AlertSeverity.INFO),
        (55, 75): ("Greed", AlertSeverity.MEDIUM),
        (75, 100): ("Extreme Greed", AlertSeverity.HIGH),
    }

    def __init__(self):
        super().__init__(agent_id="sentiment_agent", name="Sentiment Intelligence Agent", interval_seconds=1800)
        self._sentiment_history: List[Dict] = []

    async def collect_data(self) -> Dict[str, Any]:
        """Simulate sentiment collection from multiple sources."""
        np.random.seed(int(datetime.now().timestamp()) % 1000)
        return {
            "fear_greed_index": int(np.random.randint(15, 85)),
            "news_sentiment": float(np.random.uniform(-1, 1)),
            "twitter_sentiment": float(np.random.uniform(-1, 1)),
            "reddit_sentiment": float(np.random.uniform(-1, 1)),
            "funding_rates": {"BTC": float(np.random.uniform(-0.01, 0.03)),
                              "ETH": float(np.random.uniform(-0.01, 0.03))},
            "open_interest_change": float(np.random.uniform(-0.1, 0.1)),
            "long_short_ratio": float(np.random.uniform(0.5, 2.0)),
            "timestamp": datetime.now(timezone.utc).isoformat(),
        }

    async def analyze(self, data: Dict[str, Any]) -> Dict[str, Any]:
        fgi = data["fear_greed_index"]
        composite = (data["news_sentiment"] * 0.3 + data["twitter_sentiment"] * 0.3 +
                     data["reddit_sentiment"] * 0.2 + (fgi / 50 - 1) * 0.2)

        for (lo, hi), (label, sev) in self.FEAR_GREED_LEVELS.items():
            if lo <= fgi < hi:
                fgi_label = label
                if fgi < 25 or fgi > 75:
                    self.emit_alert(sev, f"Sentiment Alert: {label}",
                        f"Fear & Greed Index: {fgi}. Composite sentiment: {composite:.3f}",
                        data=data, cooldown_key=f"sentiment_{label}")
                break
        else:
            fgi_label = "Unknown"

        # Extreme funding rate alert
        for asset, rate in data.get("funding_rates", {}).items():
            if abs(rate) > 0.02:
                self.emit_alert(AlertSeverity.HIGH, f"Extreme Funding Rate — {asset}",
                    f"Funding rate: {rate:.4%}. Market heavily {'long' if rate > 0 else 'short'}.",
                    cooldown_key=f"funding_{asset}")

        result = {
            "fear_greed_index": fgi, "fear_greed_label": fgi_label,
            "composite_sentiment": float(composite),
            "sentiment_direction": "bullish" if composite > 0.2 else "bearish" if composite < -0.2 else "neutral",
            "sources": {k: data[k] for k in ["news_sentiment", "twitter_sentiment", "reddit_sentiment"]},
        }
        self._sentiment_history.append(result)
        logger.info(f"Sentiment analysis | FGI={fgi} ({fgi_label}) | composite={composite:.3f}")
        return result
