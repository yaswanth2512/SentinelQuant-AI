"""
SentinelQuant AI — Backtesting Strategies
===========================================
Pre-built trading strategies for backtesting validation.
"""
from __future__ import annotations
from abc import ABC, abstractmethod
from typing import Optional
import numpy as np
import pandas as pd
from core.analytics.technical_indicators import TechnicalIndicatorEngine


class BaseStrategy(ABC):
    def __init__(self, name: str):
        self.name = name
    @abstractmethod
    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        """Return Series of signals: 1=long, -1=short, 0=flat."""
        ...


class MomentumStrategy(BaseStrategy):
    """RSI + MACD momentum strategy."""
    def __init__(self, rsi_period: int = 14, rsi_ob: int = 70, rsi_os: int = 30):
        super().__init__("RSI-MACD Momentum")
        self.rsi_period = rsi_period
        self.rsi_ob = rsi_ob
        self.rsi_os = rsi_os

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        ti = TechnicalIndicatorEngine
        rsi = ti.rsi(df["close"], self.rsi_period)
        macd_line, signal_line, hist = ti.macd(df["close"])
        signals = pd.Series(0, index=df.index)
        signals[(rsi < self.rsi_os) & (hist > 0)] = 1
        signals[(rsi > self.rsi_ob) & (hist < 0)] = -1
        return signals


class MeanReversionStrategy(BaseStrategy):
    """Bollinger Band mean reversion strategy."""
    def __init__(self, period: int = 20, std_dev: float = 2.0):
        super().__init__("Bollinger Mean Reversion")
        self.period = period
        self.std_dev = std_dev

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        ti = TechnicalIndicatorEngine
        upper, mid, lower = ti.bollinger_bands(df["close"], self.period, self.std_dev)
        signals = pd.Series(0, index=df.index)
        signals[df["close"] < lower] = 1
        signals[df["close"] > upper] = -1
        return signals


class TrendFollowingStrategy(BaseStrategy):
    """Dual SMA crossover with ADX filter."""
    def __init__(self, fast: int = 20, slow: int = 50, adx_threshold: int = 25):
        super().__init__("SMA Crossover + ADX Filter")
        self.fast = fast
        self.slow = slow
        self.adx_threshold = adx_threshold

    def generate_signals(self, df: pd.DataFrame) -> pd.Series:
        ti = TechnicalIndicatorEngine
        sma_fast = ti.sma(df["close"], self.fast)
        sma_slow = ti.sma(df["close"], self.slow)
        adx = ti.adx(df)
        signals = pd.Series(0, index=df.index)
        trending = adx > self.adx_threshold
        signals[(sma_fast > sma_slow) & trending] = 1
        signals[(sma_fast < sma_slow) & trending] = -1
        return signals
