"""
SentinelQuant AI — WebSocket Market Feed
==========================================

Real-time streaming market data via WebSocket connections.
Supports live price updates, trade feeds, and order book deltas.
"""

from __future__ import annotations

import asyncio
import json
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional

import websockets
from loguru import logger


class WebSocketMarketFeed:
    """
    Production WebSocket client for real-time market data streaming.
    
    Features:
    - Automatic reconnection with exponential backoff
    - Multiple stream subscriptions
    - Heartbeat monitoring
    - Message deserialization pipeline
    """

    BINANCE_WS_BASE = "wss://stream.binance.com:9443/ws"
    BINANCE_WS_COMBINED = "wss://stream.binance.com:9443/stream"

    def __init__(self):
        self._connections: Dict[str, Any] = {}
        self._callbacks: Dict[str, List[Callable]] = {}
        self._running = False
        self._reconnect_delay = 1.0
        self._max_reconnect_delay = 60.0

    def subscribe(self, stream: str, callback: Callable) -> None:
        """Register a callback for a specific stream."""
        if stream not in self._callbacks:
            self._callbacks[stream] = []
        self._callbacks[stream].append(callback)
        logger.info(f"Subscribed to stream: {stream}")

    async def _handle_message(self, stream: str, data: Dict[str, Any]) -> None:
        """Dispatch parsed message to registered callbacks."""
        callbacks = self._callbacks.get(stream, [])
        for cb in callbacks:
            try:
                if asyncio.iscoroutinefunction(cb):
                    await cb(data)
                else:
                    cb(data)
            except Exception as e:
                logger.error(f"Callback error on {stream}: {e}")

    async def connect_ticker_stream(
        self, symbols: List[str]
    ) -> None:
        """
        Connect to combined ticker streams for multiple symbols.
        
        Args:
            symbols: List of symbols like ['btcusdt', 'ethusdt']
        """
        streams = [f"{s.lower()}@ticker" for s in symbols]
        stream_path = "/".join(streams)
        url = f"{self.BINANCE_WS_COMBINED}?streams={stream_path}"

        self._running = True
        logger.info(f"Connecting to ticker streams: {streams}")

        while self._running:
            try:
                async with websockets.connect(url, ping_interval=20) as ws:
                    self._reconnect_delay = 1.0  # Reset on successful connect
                    logger.info("WebSocket connected")

                    async for raw_msg in ws:
                        try:
                            msg = json.loads(raw_msg)
                            stream_name = msg.get("stream", "unknown")
                            data = msg.get("data", {})

                            parsed = {
                                "symbol": data.get("s"),
                                "price": float(data.get("c", 0)),
                                "volume_24h": float(data.get("v", 0)),
                                "change_pct": float(data.get("P", 0)),
                                "high_24h": float(data.get("h", 0)),
                                "low_24h": float(data.get("l", 0)),
                                "trades": int(data.get("n", 0)),
                                "timestamp": datetime.now(timezone.utc).isoformat(),
                            }

                            await self._handle_message(stream_name, parsed)

                        except json.JSONDecodeError:
                            logger.warning(f"Invalid JSON: {raw_msg[:100]}")

            except websockets.ConnectionClosed as e:
                logger.warning(f"WebSocket closed: {e}")
            except Exception as e:
                logger.error(f"WebSocket error: {e}")

            if self._running:
                logger.info(
                    f"Reconnecting in {self._reconnect_delay}s..."
                )
                await asyncio.sleep(self._reconnect_delay)
                self._reconnect_delay = min(
                    self._reconnect_delay * 2, self._max_reconnect_delay
                )

    async def connect_trade_stream(self, symbol: str) -> None:
        """Connect to real-time trade stream for a symbol."""
        url = f"{self.BINANCE_WS_BASE}/{symbol.lower()}@trade"
        self._running = True

        while self._running:
            try:
                async with websockets.connect(url, ping_interval=20) as ws:
                    async for raw_msg in ws:
                        data = json.loads(raw_msg)
                        parsed = {
                            "symbol": data.get("s"),
                            "price": float(data.get("p", 0)),
                            "quantity": float(data.get("q", 0)),
                            "is_buyer_maker": data.get("m"),
                            "trade_time": data.get("T"),
                            "timestamp": datetime.now(timezone.utc).isoformat(),
                        }
                        await self._handle_message(
                            f"{symbol.lower()}@trade", parsed
                        )
            except Exception as e:
                logger.error(f"Trade stream error: {e}")
                if self._running:
                    await asyncio.sleep(self._reconnect_delay)

    def stop(self) -> None:
        """Stop all WebSocket connections."""
        self._running = False
        logger.info("WebSocket feed stopping")
