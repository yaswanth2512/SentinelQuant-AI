"""
SentinelQuant AI — Market Regime Detection
============================================
Hidden Markov Model and statistical methods for identifying
market regimes: trending, mean-reverting, volatile, calm.
"""
from __future__ import annotations
from typing import Dict, List, Tuple
import numpy as np
import pandas as pd
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
from loguru import logger


class RegimeDetector:
    """
    Market regime detection using:
    - Gaussian Mixture Models (GMM)
    - Statistical threshold analysis
    - Multi-feature regime classification
    """

    REGIME_LABELS = {0: "low_volatility", 1: "trending", 2: "high_volatility", 3: "crisis"}

    def __init__(self, n_regimes: int = 3):
        self.n_regimes = n_regimes
        self.gmm = GaussianMixture(n_components=n_regimes, covariance_type="full",
                                    n_init=10, random_state=42)
        self.scaler = StandardScaler()
        self._fitted = False

    def _extract_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Extract regime-relevant features from OHLCV data."""
        features = pd.DataFrame(index=df.index)
        returns = df["close"].pct_change()
        features["return"] = returns
        features["volatility"] = returns.rolling(20).std()
        features["volume_change"] = df["volume"].pct_change().rolling(10).mean()
        features["trend_strength"] = (df["close"].rolling(20).mean() - df["close"].rolling(50).mean()) / df["close"]
        features["range_pct"] = (df["high"] - df["low"]) / df["close"]
        features["momentum"] = df["close"].pct_change(10)
        return features.dropna()

    def fit(self, df: pd.DataFrame) -> None:
        """Fit regime model on historical data."""
        features = self._extract_features(df)
        scaled = self.scaler.fit_transform(features)
        self.gmm.fit(scaled)
        self._fitted = True
        logger.info(f"RegimeDetector fitted | regimes={self.n_regimes} | samples={len(features)}")

    def predict(self, df: pd.DataFrame) -> pd.Series:
        """Predict regime labels for given data."""
        if not self._fitted:
            self.fit(df)
        features = self._extract_features(df)
        scaled = self.scaler.transform(features)
        labels = self.gmm.predict(scaled)
        probabilities = self.gmm.predict_proba(scaled)
        regime_series = pd.Series(labels, index=features.index, name="regime")
        return regime_series

    def regime_probabilities(self, df: pd.DataFrame) -> pd.DataFrame:
        """Get probability distribution across regimes."""
        if not self._fitted:
            self.fit(df)
        features = self._extract_features(df)
        scaled = self.scaler.transform(features)
        probs = self.gmm.predict_proba(scaled)
        cols = [f"regime_{i}_prob" for i in range(self.n_regimes)]
        return pd.DataFrame(probs, index=features.index, columns=cols)

    def regime_summary(self, df: pd.DataFrame) -> Dict:
        """Generate regime analysis summary."""
        regimes = self.predict(df)
        probs = self.regime_probabilities(df)
        current = int(regimes.iloc[-1])
        return {
            "current_regime": current,
            "current_label": self.REGIME_LABELS.get(current, f"regime_{current}"),
            "regime_probabilities": {f"regime_{i}": float(probs.iloc[-1, i]) for i in range(self.n_regimes)},
            "regime_distribution": regimes.value_counts().to_dict(),
            "regime_transitions_30d": int(regimes.tail(30).diff().ne(0).sum()),
            "stability_score": float(1 - regimes.tail(30).diff().ne(0).mean()),
        }
