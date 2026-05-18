"""SentinelQuant AI — Backtesting API Routes"""
from fastapi import APIRouter
from core.market_data.historical import HistoricalDataManager
from core.backtesting.engine import BacktestEngine
from core.backtesting.strategies import MomentumStrategy, MeanReversionStrategy, TrendFollowingStrategy

router = APIRouter()
data_mgr = HistoricalDataManager()


@router.get("/run/{symbol}")
async def run_backtest(symbol: str, strategy: str = "momentum", days: int = 365):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days)
    strategies = {
        "momentum": MomentumStrategy(),
        "mean_reversion": MeanReversionStrategy(),
        "trend_following": TrendFollowingStrategy(),
    }
    strat = strategies.get(strategy, MomentumStrategy())
    engine = BacktestEngine()
    result = engine.run(df, strat)
    result.pop("equity_curve", None)
    return {"symbol": safe_sym, "strategy": strat.name, "result": result}


@router.get("/compare/{symbol}")
async def compare_strategies(symbol: str, days: int = 365):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days)
    engine = BacktestEngine()
    strats = [MomentumStrategy(), MeanReversionStrategy(), TrendFollowingStrategy()]
    comparison = engine.compare_strategies(df, strats)
    return {"symbol": safe_sym, "comparison": comparison.to_dict("index")}
