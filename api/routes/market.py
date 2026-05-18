"""SentinelQuant AI — Market Data API Routes"""
from fastapi import APIRouter, Query
from core.market_data.historical import HistoricalDataManager
from core.analytics.technical_indicators import TechnicalIndicatorEngine

router = APIRouter()
data_mgr = HistoricalDataManager()


@router.get("/ohlcv/{symbol}")
async def get_ohlcv(symbol: str, timeframe: str = "1h", days: int = 30):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days, timeframe=timeframe)
    records = df.reset_index().to_dict("records")
    for r in records:
        r["timestamp"] = str(r["timestamp"])
    return {"symbol": safe_sym, "timeframe": timeframe, "count": len(records), "data": records[-500:]}


@router.get("/ticker/{symbol}")
async def get_ticker(symbol: str):
    import numpy as np
    safe_sym = symbol.replace("-", "/")
    price = np.random.uniform(40000, 70000) if "BTC" in safe_sym else np.random.uniform(2000, 4000)
    return {"symbol": safe_sym, "last": round(price, 2), "change_24h": round(np.random.uniform(-5, 5), 2),
            "volume_24h": round(np.random.uniform(1e9, 5e9), 0), "high_24h": round(price * 1.02, 2),
            "low_24h": round(price * 0.98, 2)}


@router.get("/quality/{symbol}")
async def data_quality(symbol: str, days: int = 90):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=days)
    report = data_mgr.validate_data_quality(df)
    return {"symbol": safe_sym, "quality": report}
