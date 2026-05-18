"""
SentinelQuant AI — Centralized Configuration Management
========================================================

Production-grade settings management using Pydantic BaseSettings
with environment variable overrides, validation, and type safety.
"""

from __future__ import annotations

import os
from enum import Enum
from functools import lru_cache
from typing import Optional

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings


class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"


class Settings(BaseSettings):
    """
    Centralized application configuration.
    All values can be overridden via environment variables.
    """

    # ── Application ──────────────────────────────────────────
    APP_NAME: str = "SentinelQuant AI"
    APP_ENV: Environment = Environment.DEVELOPMENT
    DEBUG: bool = True
    LOG_LEVEL: str = "INFO"
    SECRET_KEY: str = "dev-secret-key-change-in-production"

    # ── FastAPI Server ───────────────────────────────────────
    API_HOST: str = "0.0.0.0"
    API_PORT: int = 8000
    API_WORKERS: int = 4
    API_CORS_ORIGINS: list[str] = ["*"]

    # ── Database ─────────────────────────────────────────────
    DATABASE_URL: str = "postgresql+asyncpg://sentinelquant:sentinelquant@localhost:5432/sentinelquant_db"
    DB_POOL_SIZE: int = 20
    DB_MAX_OVERFLOW: int = 10
    DB_ECHO: bool = False

    # ── Redis ────────────────────────────────────────────────
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_CACHE_TTL: int = 300

    # ── Exchange Configuration ───────────────────────────────
    BINANCE_API_KEY: str = ""
    BINANCE_API_SECRET: str = ""
    COINBASE_API_KEY: str = ""
    COINBASE_API_SECRET: str = ""
    DEFAULT_EXCHANGE: str = "binance"
    SUPPORTED_SYMBOLS: list[str] = [
        "BTC/USDT", "ETH/USDT", "SOL/USDT", "BNB/USDT",
        "XRP/USDT", "ADA/USDT", "DOGE/USDT", "AVAX/USDT",
    ]

    # ── LLM / AI ─────────────────────────────────────────────
    OPENAI_API_KEY: str = ""
    LLM_MODEL: str = "gpt-4o"
    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_TOKENS: int = 2048

    # ── Sentiment ────────────────────────────────────────────
    TWITTER_BEARER_TOKEN: str = ""
    REDDIT_CLIENT_ID: str = ""
    REDDIT_CLIENT_SECRET: str = ""
    NEWS_API_KEY: str = ""

    # ── Monitoring Thresholds ────────────────────────────────
    VOLATILITY_SPIKE_THRESHOLD: float = 2.5
    RISK_DRAWDOWN_THRESHOLD: float = 0.15
    ANOMALY_SENSITIVITY: float = 0.95
    STRATEGY_DECAY_WINDOW: int = 30
    ALERT_COOLDOWN_MINUTES: int = 15

    # ── Alert Channels ──────────────────────────────────────
    ALERT_WEBHOOK_URL: str = ""
    ALERT_EMAIL: str = ""

    # ── Streamlit ────────────────────────────────────────────
    STREAMLIT_PORT: int = 8501

    # ── Celery ───────────────────────────────────────────────
    CELERY_BROKER_URL: str = "redis://localhost:6379/1"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/2"

    # ── Data Paths ───────────────────────────────────────────
    DATA_DIR: str = "data"
    MODEL_DIR: str = "models"
    LOG_DIR: str = "logs"

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v.upper() not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}")
        return v.upper()

    @property
    def is_production(self) -> bool:
        return self.APP_ENV == Environment.PRODUCTION

    @property
    def is_development(self) -> bool:
        return self.APP_ENV == Environment.DEVELOPMENT

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Cached settings singleton — reads .env once on first call."""
    return Settings()
