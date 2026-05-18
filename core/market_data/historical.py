"""
SentinelQuant AI — Historical Data Manager
============================================

Manages historical market data for backtesting and research:
- Bulk historical data download
- Local caching with Parquet format
- Data quality validation and gap detection
- Efficient time-series slicing
"""

from __future__ import annotations

import os
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd
from loguru import logger

from config.settings import get_settings
from core.market_data.ingestion import ExchangeAdapter


class HistoricalDataManager:
    """
    Manages historical OHLCV data for quantitative research and backtesting.
    
    Features:
    - Incremental data fetching with gap detection
    - Parquet-based local cache for fast I/O
    - Data quality validation (missing candles, outliers)
    - Efficient date-range queries
    """

    CACHE_FORMAT = "parquet"

    def __init__(self, cache_dir: Optional[str] = None):
        settings = get_settings()
        self.cache_dir = Path(cache_dir or settings.DATA_DIR) / "historical"
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        logger.info(f"HistoricalDataManager initialized | cache={self.cache_dir}")

    def _cache_path(self, symbol: str, timeframe: str, exchange: str) -> Path:
        """Generate deterministic cache file path."""
        safe_symbol = symbol.replace("/", "_")
        return self.cache_dir / f"{exchange}_{safe_symbol}_{timeframe}.parquet"

    def load_cached(
        self, symbol: str, timeframe: str, exchange: str = "binance"
    ) -> Optional[pd.DataFrame]:
        """Load cached historical data if available."""
        path = self._cache_path(symbol, timeframe, exchange)
        if path.exists():
            df = pd.read_parquet(path)
            logger.debug(
                f"Cache hit | {exchange}:{symbol}:{timeframe} | rows={len(df)}"
            )
            return df
        return None

    def save_to_cache(
        self, df: pd.DataFrame, symbol: str, timeframe: str, exchange: str = "binance"
    ) -> None:
        """Save data to local Parquet cache."""
        path = self._cache_path(symbol, timeframe, exchange)
        df.to_parquet(path, engine="pyarrow", compression="snappy")
        logger.debug(f"Cached | {exchange}:{symbol}:{timeframe} | rows={len(df)}")

    async def fetch_historical(
        self,
        symbol: str,
        timeframe: str = "1h",
        days: int = 365,
        exchange_id: str = "binance",
        use_cache: bool = True,
    ) -> pd.DataFrame:
        """
        Fetch historical OHLCV data with intelligent caching.
        
        Args:
            symbol: Trading pair (e.g., 'BTC/USDT')
            timeframe: Candle interval
            days: Number of days of history to fetch
            exchange_id: Exchange identifier
            use_cache: Whether to use local cache
            
        Returns:
            DataFrame with complete historical OHLCV data
        """
        # Check cache first
        if use_cache:
            cached = self.load_cached(symbol, timeframe, exchange_id)
            if cached is not None and len(cached) > 0:
                # Check if cache is fresh enough
                latest = cached.index.max()
                if latest >= pd.Timestamp.now(tz="UTC") - timedelta(hours=2):
                    return cached

        # Fetch from exchange
        adapter = ExchangeAdapter(exchange_id)
        await adapter.connect()

        try:
            all_data = []
            end_time = datetime.now(timezone.utc)
            start_time = end_time - timedelta(days=days)
            since = int(start_time.timestamp() * 1000)

            # Paginated fetch (exchanges limit per-request candles)
            while since < int(end_time.timestamp() * 1000):
                df = await adapter.fetch_ohlcv(
                    symbol, timeframe=timeframe, limit=1000, since=since
                )
                if df.empty:
                    break

                all_data.append(df)
                since = int(df.index.max().timestamp() * 1000) + 1

                # Rate limit compliance
                import asyncio
                await asyncio.sleep(0.5)

            if not all_data:
                logger.warning(f"No historical data for {symbol}:{timeframe}")
                return pd.DataFrame()

            result = pd.concat(all_data)
            result = result[~result.index.duplicated(keep="last")]
            result.sort_index(inplace=True)

            # Cache for future use
            if use_cache:
                self.save_to_cache(result, symbol, timeframe, exchange_id)

            logger.info(
                f"Historical data fetched | {symbol}:{timeframe} | "
                f"rows={len(result)} | range={result.index.min()} → {result.index.max()}"
            )
            return result

        finally:
            await adapter.disconnect()

    @staticmethod
    def validate_data_quality(df: pd.DataFrame) -> dict:
        """
        Validate OHLCV data quality and return diagnostics.
        
        Checks:
        - Missing values
        - Duplicate timestamps
        - Price outliers (z-score > 4)
        - Volume anomalies
        - Gap detection
        """
        diagnostics = {
            "total_rows": len(df),
            "missing_values": df.isnull().sum().to_dict(),
            "duplicates": df.index.duplicated().sum(),
            "date_range": {
                "start": str(df.index.min()),
                "end": str(df.index.max()),
            },
        }

        # Price outlier detection
        if "close" in df.columns:
            returns = df["close"].pct_change().dropna()
            z_scores = np.abs((returns - returns.mean()) / returns.std())
            diagnostics["price_outliers"] = int((z_scores > 4).sum())
            diagnostics["max_return"] = float(returns.max())
            diagnostics["min_return"] = float(returns.min())

        # Volume anomalies
        if "volume" in df.columns:
            vol_z = np.abs(
                (df["volume"] - df["volume"].mean()) / df["volume"].std()
            )
            diagnostics["volume_anomalies"] = int((vol_z > 4).sum())
            diagnostics["zero_volume_candles"] = int((df["volume"] == 0).sum())

        # Gap detection
        if len(df) > 1:
            time_diffs = df.index.to_series().diff().dropna()
            expected_gap = time_diffs.mode().iloc[0] if len(time_diffs) > 0 else None
            if expected_gap:
                gaps = time_diffs[time_diffs > expected_gap * 1.5]
                diagnostics["data_gaps"] = len(gaps)

        logger.info(f"Data quality report: {diagnostics}")
        return diagnostics

    @staticmethod
    def generate_synthetic_data(
        symbol: str = "BTC/USDT",
        days: int = 365,
        timeframe: str = "1h",
        initial_price: float = 50000.0,
        volatility: float = 0.02,
    ) -> pd.DataFrame:
        """
        Generate realistic synthetic OHLCV data for testing.
        Uses geometric Brownian motion with mean-reversion.
        """
        if timeframe == "1h":
            periods = days * 24
            freq = "1h"
        elif timeframe == "4h":
            periods = days * 6
            freq = "4h"
        elif timeframe == "1d":
            periods = days
            freq = "1D"
        else:
            periods = days * 24
            freq = "1h"

        np.random.seed(42)
        
        # GBM with mean-reversion (Ornstein-Uhlenbeck overlay)
        dt = 1.0 / (365 * 24)
        mu = 0.0005  # Slight upward drift
        kappa = 0.01  # Mean reversion speed
        theta = np.log(initial_price)  # Long-term mean

        log_prices = [np.log(initial_price)]
        for _ in range(periods - 1):
            dW = np.random.normal(0, volatility * np.sqrt(dt))
            mean_rev = kappa * (theta - log_prices[-1]) * dt
            log_prices.append(log_prices[-1] + mu * dt + mean_rev + dW)

        close_prices = np.exp(log_prices)

        # Generate OHLCV from close prices
        noise = np.random.uniform(0.001, 0.01, periods)
        high = close_prices * (1 + noise)
        low = close_prices * (1 - noise)
        open_prices = np.roll(close_prices, 1)
        open_prices[0] = initial_price
        volume = np.random.lognormal(mean=15, sigma=1.5, size=periods)

        timestamps = pd.date_range(
            end=datetime.now(timezone.utc),
            periods=periods,
            freq=freq,
            tz="UTC",
        )

        df = pd.DataFrame(
            {
                "open": open_prices,
                "high": high,
                "low": low,
                "close": close_prices,
                "volume": volume,
                "symbol": symbol,
                "exchange": "synthetic",
                "timeframe": timeframe,
            },
            index=timestamps,
        )
        df.index.name = "timestamp"

        logger.info(f"Synthetic data generated | {symbol} | {periods} candles")
        return df
