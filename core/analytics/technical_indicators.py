"""
SentinelQuant AI — Technical Indicator Engine
===============================================

Production-grade technical indicator computation library.

Implements:
- Trend indicators (SMA, EMA, MACD, ADX)
- Momentum indicators (RSI, Stochastic, CCI, Williams %R)
- Volatility indicators (Bollinger Bands, ATR, Keltner Channels)
- Volume indicators (OBV, VWAP, MFI)
- Custom composite signals

All computations are vectorized with NumPy/Pandas for performance.
"""

from __future__ import annotations

from typing import Optional, Tuple

import numpy as np
import pandas as pd
from loguru import logger


class TechnicalIndicatorEngine:
    """
    Vectorized technical indicator computation engine.
    
    Accepts OHLCV DataFrames and returns enriched DataFrames
    with computed indicator columns.
    """

    # ────────────────────────────────────────────────────────
    # TREND INDICATORS
    # ────────────────────────────────────────────────────────

    @staticmethod
    def sma(series: pd.Series, period: int = 20) -> pd.Series:
        """Simple Moving Average."""
        return series.rolling(window=period, min_periods=1).mean()

    @staticmethod
    def ema(series: pd.Series, period: int = 20) -> pd.Series:
        """Exponential Moving Average."""
        return series.ewm(span=period, adjust=False).mean()

    @staticmethod
    def macd(
        series: pd.Series,
        fast: int = 12,
        slow: int = 26,
        signal: int = 9,
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        MACD (Moving Average Convergence Divergence).
        
        Returns:
            Tuple of (macd_line, signal_line, histogram)
        """
        ema_fast = series.ewm(span=fast, adjust=False).mean()
        ema_slow = series.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram

    @staticmethod
    def adx(
        df: pd.DataFrame, period: int = 14
    ) -> pd.Series:
        """
        Average Directional Index — measures trend strength.
        Values > 25 indicate trending, < 20 indicate ranging.
        """
        high = df["high"]
        low = df["low"]
        close = df["close"]

        plus_dm = high.diff()
        minus_dm = -low.diff()

        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)

        tr = pd.concat([
            high - low,
            (high - close.shift()).abs(),
            (low - close.shift()).abs(),
        ], axis=1).max(axis=1)

        atr = tr.rolling(window=period).mean()
        plus_di = 100 * (plus_dm.rolling(window=period).mean() / atr)
        minus_di = 100 * (minus_dm.rolling(window=period).mean() / atr)

        dx = 100 * (plus_di - minus_di).abs() / (plus_di + minus_di)
        adx = dx.rolling(window=period).mean()
        return adx

    # ────────────────────────────────────────────────────────
    # MOMENTUM INDICATORS
    # ────────────────────────────────────────────────────────

    @staticmethod
    def rsi(series: pd.Series, period: int = 14) -> pd.Series:
        """
        Relative Strength Index.
        
        RSI > 70: Overbought
        RSI < 30: Oversold
        """
        delta = series.diff()
        gain = delta.where(delta > 0, 0).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss.replace(0, np.nan)
        return 100 - (100 / (1 + rs))

    @staticmethod
    def stochastic(
        df: pd.DataFrame, k_period: int = 14, d_period: int = 3
    ) -> Tuple[pd.Series, pd.Series]:
        """
        Stochastic Oscillator (%K, %D).
        
        %K > 80: Overbought
        %K < 20: Oversold
        """
        low_min = df["low"].rolling(window=k_period).min()
        high_max = df["high"].rolling(window=k_period).max()
        
        k = 100 * (df["close"] - low_min) / (high_max - low_min)
        d = k.rolling(window=d_period).mean()
        return k, d

    @staticmethod
    def cci(df: pd.DataFrame, period: int = 20) -> pd.Series:
        """Commodity Channel Index."""
        tp = (df["high"] + df["low"] + df["close"]) / 3
        sma = tp.rolling(window=period).mean()
        mad = tp.rolling(window=period).apply(
            lambda x: np.abs(x - x.mean()).mean(), raw=True
        )
        return (tp - sma) / (0.015 * mad)

    @staticmethod
    def williams_r(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Williams %R — momentum oscillator."""
        high_max = df["high"].rolling(window=period).max()
        low_min = df["low"].rolling(window=period).min()
        return -100 * (high_max - df["close"]) / (high_max - low_min)

    # ────────────────────────────────────────────────────────
    # VOLATILITY INDICATORS
    # ────────────────────────────────────────────────────────

    @staticmethod
    def bollinger_bands(
        series: pd.Series, period: int = 20, std_dev: float = 2.0
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """
        Bollinger Bands.
        
        Returns:
            Tuple of (upper_band, middle_band, lower_band)
        """
        middle = series.rolling(window=period).mean()
        std = series.rolling(window=period).std()
        upper = middle + (std_dev * std)
        lower = middle - (std_dev * std)
        return upper, middle, lower

    @staticmethod
    def atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Average True Range — measures volatility."""
        tr = pd.concat([
            df["high"] - df["low"],
            (df["high"] - df["close"].shift()).abs(),
            (df["low"] - df["close"].shift()).abs(),
        ], axis=1).max(axis=1)
        return tr.rolling(window=period).mean()

    @staticmethod
    def keltner_channels(
        df: pd.DataFrame, ema_period: int = 20, atr_period: int = 10, multiplier: float = 2.0
    ) -> Tuple[pd.Series, pd.Series, pd.Series]:
        """Keltner Channels — volatility-based envelope."""
        middle = df["close"].ewm(span=ema_period, adjust=False).mean()
        tr = pd.concat([
            df["high"] - df["low"],
            (df["high"] - df["close"].shift()).abs(),
            (df["low"] - df["close"].shift()).abs(),
        ], axis=1).max(axis=1)
        atr_val = tr.rolling(window=atr_period).mean()
        upper = middle + (multiplier * atr_val)
        lower = middle - (multiplier * atr_val)
        return upper, middle, lower

    # ────────────────────────────────────────────────────────
    # VOLUME INDICATORS
    # ────────────────────────────────────────────────────────

    @staticmethod
    def obv(df: pd.DataFrame) -> pd.Series:
        """On-Balance Volume — cumulative volume flow."""
        direction = np.sign(df["close"].diff())
        return (df["volume"] * direction).cumsum()

    @staticmethod
    def vwap(df: pd.DataFrame) -> pd.Series:
        """Volume Weighted Average Price."""
        tp = (df["high"] + df["low"] + df["close"]) / 3
        return (tp * df["volume"]).cumsum() / df["volume"].cumsum()

    @staticmethod
    def mfi(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """
        Money Flow Index — volume-weighted RSI.
        MFI > 80: Overbought
        MFI < 20: Oversold
        """
        tp = (df["high"] + df["low"] + df["close"]) / 3
        mf = tp * df["volume"]

        pos_mf = mf.where(tp > tp.shift(), 0).rolling(window=period).sum()
        neg_mf = mf.where(tp < tp.shift(), 0).rolling(window=period).sum()

        mfr = pos_mf / neg_mf.replace(0, np.nan)
        return 100 - (100 / (1 + mfr))

    # ────────────────────────────────────────────────────────
    # COMPOSITE ANALYSIS
    # ────────────────────────────────────────────────────────

    @classmethod
    def compute_all(cls, df: pd.DataFrame) -> pd.DataFrame:
        """
        Compute all technical indicators and return enriched DataFrame.
        This is the primary entry point for the analytics pipeline.
        """
        result = df.copy()

        # Trend
        result["sma_20"] = cls.sma(df["close"], 20)
        result["sma_50"] = cls.sma(df["close"], 50)
        result["sma_200"] = cls.sma(df["close"], 200)
        result["ema_12"] = cls.ema(df["close"], 12)
        result["ema_26"] = cls.ema(df["close"], 26)

        macd_line, signal_line, histogram = cls.macd(df["close"])
        result["macd"] = macd_line
        result["macd_signal"] = signal_line
        result["macd_histogram"] = histogram
        result["adx"] = cls.adx(df)

        # Momentum
        result["rsi_14"] = cls.rsi(df["close"], 14)
        result["rsi_7"] = cls.rsi(df["close"], 7)
        stoch_k, stoch_d = cls.stochastic(df)
        result["stoch_k"] = stoch_k
        result["stoch_d"] = stoch_d
        result["cci"] = cls.cci(df)
        result["williams_r"] = cls.williams_r(df)

        # Volatility
        bb_upper, bb_mid, bb_lower = cls.bollinger_bands(df["close"])
        result["bb_upper"] = bb_upper
        result["bb_middle"] = bb_mid
        result["bb_lower"] = bb_lower
        result["bb_width"] = (bb_upper - bb_lower) / bb_mid
        result["atr"] = cls.atr(df)

        kc_upper, kc_mid, kc_lower = cls.keltner_channels(df)
        result["kc_upper"] = kc_upper
        result["kc_middle"] = kc_mid
        result["kc_lower"] = kc_lower

        # Volume
        result["obv"] = cls.obv(df)
        result["vwap"] = cls.vwap(df)
        result["mfi"] = cls.mfi(df)

        # Derived signals
        result["trend_strength"] = result["adx"]
        result["momentum_score"] = (
            (result["rsi_14"] - 50) / 50 * 0.4
            + (result["stoch_k"] - 50) / 50 * 0.3
            + (result["macd_histogram"] / result["close"] * 1000) * 0.3
        )

        # Trend direction composite
        result["trend_direction"] = np.where(
            (result["sma_20"] > result["sma_50"]) & (result["sma_50"] > result["sma_200"]),
            1,  # Bullish
            np.where(
                (result["sma_20"] < result["sma_50"]) & (result["sma_50"] < result["sma_200"]),
                -1,  # Bearish
                0,  # Neutral/Mixed
            ),
        )

        logger.debug(f"All indicators computed | columns={len(result.columns)}")
        return result

    @classmethod
    def generate_signal_summary(cls, df: pd.DataFrame) -> dict:
        """
        Generate a human-readable signal summary from the latest indicator values.
        Used by AI agents for market interpretation.
        """
        if df.empty:
            return {"status": "no_data"}

        latest = df.iloc[-1]

        return {
            "price": float(latest.get("close", 0)),
            "trend": {
                "direction": "bullish" if latest.get("trend_direction", 0) > 0 else
                             "bearish" if latest.get("trend_direction", 0) < 0 else "neutral",
                "sma_20": float(latest.get("sma_20", 0)),
                "sma_50": float(latest.get("sma_50", 0)),
                "sma_200": float(latest.get("sma_200", 0)),
                "adx": float(latest.get("adx", 0)),
                "trending": bool(latest.get("adx", 0) > 25),
            },
            "momentum": {
                "rsi_14": float(latest.get("rsi_14", 0)),
                "rsi_condition": "overbought" if latest.get("rsi_14", 50) > 70 else
                                 "oversold" if latest.get("rsi_14", 50) < 30 else "neutral",
                "macd": float(latest.get("macd", 0)),
                "macd_signal": "bullish" if latest.get("macd_histogram", 0) > 0 else "bearish",
                "stochastic_k": float(latest.get("stoch_k", 0)),
                "mfi": float(latest.get("mfi", 0)),
            },
            "volatility": {
                "atr": float(latest.get("atr", 0)),
                "bb_width": float(latest.get("bb_width", 0)),
                "price_vs_bb": "above_upper" if latest.get("close", 0) > latest.get("bb_upper", float("inf")) else
                               "below_lower" if latest.get("close", 0) < latest.get("bb_lower", 0) else "within_bands",
            },
            "volume": {
                "obv_trend": "increasing" if (len(df) > 5 and latest.get("obv", 0) > df["obv"].iloc[-5]) else "decreasing",
                "vwap": float(latest.get("vwap", 0)),
                "price_vs_vwap": "above" if latest.get("close", 0) > latest.get("vwap", 0) else "below",
            },
        }
