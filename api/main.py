"""
SentinelQuant AI — FastAPI Application
========================================
Production-grade REST API with WebSocket support.
"""
from __future__ import annotations
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from loguru import logger
from config.settings import get_settings
from config.logging_config import configure_logging


@asynccontextmanager
async def lifespan(app: FastAPI):
    configure_logging()
    settings = get_settings()
    logger.info(f"🚀 {settings.APP_NAME} starting | env={settings.APP_ENV.value}")
    yield
    logger.info(f"🛑 {settings.APP_NAME} shutting down")


settings = get_settings()

app = FastAPI(
    title="SentinelQuant AI API",
    description="Autonomous Crypto Market Monitoring and Strategy Intelligence Platform",
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.API_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Import and include routers
from api.routes import market, analytics, forecasting, agents, backtesting, alerts

app.include_router(market.router, prefix="/api/v1/market", tags=["Market Data"])
app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])
app.include_router(forecasting.router, prefix="/api/v1/forecast", tags=["Forecasting"])
app.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
app.include_router(backtesting.router, prefix="/api/v1/backtest", tags=["Backtesting"])
app.include_router(alerts.router, prefix="/api/v1/alerts", tags=["Alerts"])


@app.get("/", tags=["Health"])
async def root():
    return {
        "name": settings.APP_NAME,
        "version": "1.0.0",
        "status": "operational",
        "docs": "/docs",
    }


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "env": settings.APP_ENV.value}
