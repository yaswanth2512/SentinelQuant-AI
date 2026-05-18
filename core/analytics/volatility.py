"""
SentinelQuant AI — Volatility Analysis Engine
===============================================
Advanced volatility modeling: historical, GARCH-family, Parkinson,
Garman-Klass, Yang-Zhang estimators, regime detection, spike detection.
"""
from __future__ import annotations
from typing import Dict, List
import numpy as np
import pandas as pd
from loguru import logger


class VolatilityAnalyzer:
    """Multi-method volatility analysis engine for institutional-grade risk metrics."""

    @staticmethod
    def realized_volatility(returns: pd.Series, window: int = 30, annualize: bool = True) -> pd.Series:
        vol = returns.rolling(window=window).std()
        if annualize:
            vol *= np.sqrt(365 * 24)
        return vol

    @staticmethod
    def parkinson_volatility(df: pd.DataFrame, window: int = 30, annualize: bool = True) -> pd.Series:
        hl_ratio = np.log(df["high"] / df["low"])
        factor = 1.0 / (4.0 * np.log(2.0))
        variance = factor * (hl_ratio ** 2).rolling(window=window).mean()
        vol = np.sqrt(variance)
        if annualize:
            vol *= np.sqrt(365 * 24)
        return vol

    @staticmethod
    def garman_klass_volatility(df: pd.DataFrame, window: int = 30, annualize: bool = True) -> pd.Series:
        log_hl = np.log(df["high"] / df["low"]) ** 2
        log_co = np.log(df["close"] / df["open"]) ** 2
        variance = (0.5 * log_hl - (2 * np.log(2) - 1) * log_co).rolling(window=window).mean()
        vol = np.sqrt(variance)
        if annualize:
            vol *= np.sqrt(365 * 24)
        return vol

    @staticmethod
    def yang_zhang_volatility(df: pd.DataFrame, window: int = 30, annualize: bool = True) -> pd.Series:
        log_oc = np.log(df["open"] / df["close"].shift(1))
        log_co = np.log(df["close"] / df["open"])
        log_ho = np.log(df["high"] / df["open"])
        log_lo = np.log(df["low"] / df["open"])
        overnight_var = log_oc.rolling(window=window).var()
        rs_var = (log_ho * (log_ho - log_co) + log_lo * (log_lo - log_co)).rolling(window=window).mean()
        open_close_var = log_co.rolling(window=window).var()
        k = 0.34 / (1.34 + (window + 1) / (window - 1))
        variance = overnight_var + k * open_close_var + (1 - k) * rs_var
        vol = np.sqrt(variance.clip(lower=0))
        if annualize:
            vol *= np.sqrt(365 * 24)
        return vol

    @staticmethod
    def detect_volatility_spikes(returns: pd.Series, window: int = 30, threshold_sigma: float = 2.5) -> pd.DataFrame:
        vol = returns.rolling(window=window).std()
        vol_mean = vol.rolling(window=window * 4).mean()
        vol_std = vol.rolling(window=window * 4).std()
        z_score = (vol - vol_mean) / vol_std.replace(0, np.nan)
        spikes = z_score[z_score > threshold_sigma]
        if spikes.empty:
            return pd.DataFrame(columns=["timestamp", "z_score", "volatility", "severity"])
        severity = np.where(spikes.values > 4, "critical",
                   np.where(spikes.values > 3, "high",
                   np.where(spikes.values > 2.5, "medium", "low")))
        return pd.DataFrame({"timestamp": spikes.index, "z_score": spikes.values,
                             "volatility": vol.loc[spikes.index].values, "severity": severity})

    @staticmethod
    def volatility_regime(returns: pd.Series, window: int = 30) -> pd.Series:
        vol = returns.rolling(window=window).std() * np.sqrt(365 * 24)
        p25, p75, p90 = vol.quantile(0.25), vol.quantile(0.75), vol.quantile(0.90)
        conditions = [vol <= p25, (vol > p25) & (vol <= p75), (vol > p75) & (vol <= p90), vol > p90]
        return pd.Series(np.select(conditions, ["low", "normal", "high", "extreme"], default="normal"), index=vol.index)

    @staticmethod
    def volatility_cone(returns: pd.Series, windows: List[int] = [7, 14, 30, 60, 90]) -> pd.DataFrame:
        rows = []
        for w in windows:
            vol = returns.rolling(window=w).std() * np.sqrt(365 * 24)
            rows.append({"window": w, "current": float(vol.iloc[-1]) if len(vol) > 0 else 0,
                          "mean": float(vol.mean()), "p25": float(vol.quantile(0.25)),
                          "p75": float(vol.quantile(0.75)), "p95": float(vol.quantile(0.95))})
        return pd.DataFrame(rows).set_index("window")

    @classmethod
    def full_volatility_report(cls, df: pd.DataFrame) -> Dict:
        returns = np.log(df["close"] / df["close"].shift(1)).dropna()
        report = {
            "current_volatility": {
                "realized_30d": float(cls.realized_volatility(returns, 30).iloc[-1]),
                "parkinson_30d": float(cls.parkinson_volatility(df, 30).iloc[-1]),
                "garman_klass_30d": float(cls.garman_klass_volatility(df, 30).iloc[-1]),
            },
            "regime": str(cls.volatility_regime(returns, 30).iloc[-1]),
            "spike_count_30d": len(cls.detect_volatility_spikes(returns, 30)),
            "vol_cone": cls.volatility_cone(returns).to_dict("index"),
        }
        logger.info(f"Volatility report generated | regime={report['regime']}")
        return report
