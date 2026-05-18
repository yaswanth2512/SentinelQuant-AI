"""
SentinelQuant AI — Structured Logging Configuration
=====================================================

Enterprise-grade logging with Loguru featuring:
- Structured JSON output for production
- Color-coded console output for development
- Automatic log rotation and retention
- Contextual enrichment (correlation IDs, module tags)
"""

from __future__ import annotations

import sys
from pathlib import Path

from loguru import logger

from config.settings import get_settings


def configure_logging() -> None:
    """
    Initialize logging subsystem based on environment.
    
    Development: Rich console output with colors
    Production:  Structured JSON logs with rotation
    """
    settings = get_settings()
    
    # Remove default handler
    logger.remove()
    
    # ── Console Handler (always active) ──────────────────────
    console_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )
    
    logger.add(
        sys.stderr,
        format=console_format,
        level=settings.LOG_LEVEL,
        colorize=True,
        backtrace=True,
        diagnose=settings.is_development,
    )
    
    # ── File Handler (JSON structured logs) ──────────────────
    log_dir = Path(settings.LOG_DIR)
    log_dir.mkdir(parents=True, exist_ok=True)
    
    logger.add(
        str(log_dir / "sentinelquant_{time:YYYY-MM-DD}.log"),
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} | {message}",
        level=settings.LOG_LEVEL,
        rotation="100 MB",
        retention="30 days",
        compression="gz",
        serialize=settings.is_production,
        enqueue=True,  # Thread-safe async logging
    )
    
    # ── Error-specific log file ──────────────────────────────
    logger.add(
        str(log_dir / "errors_{time:YYYY-MM-DD}.log"),
        format="{time:YYYY-MM-DD HH:mm:ss.SSS} | {level: <8} | {name}:{function}:{line} | {message}",
        level="ERROR",
        rotation="50 MB",
        retention="90 days",
        compression="gz",
        backtrace=True,
        diagnose=True,
    )
    
    logger.info(
        f"Logging initialized | env={settings.APP_ENV.value} | level={settings.LOG_LEVEL}"
    )


def get_logger(module_name: str):
    """Get a contextualized logger for a specific module."""
    return logger.bind(module=module_name)
