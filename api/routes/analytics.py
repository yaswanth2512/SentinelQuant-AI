"""SentinelQuant AI — Analytics API Routes"""
from fastapi import APIRouter
from core.market_data.historical import HistoricalDataManager
from core.analytics.technical_indicators import TechnicalIndicatorEngine
from core.analytics.volatility import VolatilityAnalyzer
from core.analytics.risk_metrics import RiskMetricsEngine
from core.analytics.regime_detection import RegimeDetector
import numpy as np

router = APIRouter()
data_mgr = HistoricalDataManager()


@router.get("/indicators/{symbol}")
async def get_indicators(symbol: str, days: int = 90):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days)
    enriched = TechnicalIndicatorEngine.compute_all(df)
    summary = TechnicalIndicatorEngine.generate_signal_summary(enriched)
    return {"symbol": safe_sym, "signals": summary}


@router.get("/volatility/{symbol}")
async def get_volatility(symbol: str, days: int = 90):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days)
    report = VolatilityAnalyzer.full_volatility_report(df)
    return {"symbol": safe_sym, "volatility": report}


@router.get("/risk/{symbol}")
async def get_risk(symbol: str, days: int = 180):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days)
    returns = df["close"].pct_change().dropna()
    report = RiskMetricsEngine.full_risk_report(returns)
    return {"symbol": safe_sym, "risk": report}


@router.get("/regime/{symbol}")
async def get_regime(symbol: str, days: int = 180):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days)
    detector = RegimeDetector(n_regimes=3)
    summary = detector.regime_summary(df)
    return {"symbol": safe_sym, "regime": summary}
