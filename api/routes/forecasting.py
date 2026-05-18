"""SentinelQuant AI — Forecasting API Routes"""
from fastapi import APIRouter
from core.market_data.historical import HistoricalDataManager

router = APIRouter()
data_mgr = HistoricalDataManager()


@router.get("/predict/{symbol}")
async def get_forecast(symbol: str, horizon: int = 24, model: str = "lstm"):
    safe_sym = symbol.replace("-", "/")
    df = data_mgr.generate_synthetic_data(safe_sym, days=180)
    # Return simulated predictions for demo
    import numpy as np
    last_price = float(df["close"].iloc[-1])
    predictions = [last_price * (1 + np.random.normal(0, 0.005)) for _ in range(horizon)]
    upper = [p * 1.03 for p in predictions]
    lower = [p * 0.97 for p in predictions]
    confidence = [max(0.5, min(0.95, 0.9 - i * 0.01)) for i in range(horizon)]
    return {
        "symbol": safe_sym, "model": model, "horizon": horizon,
        "predictions": predictions, "upper_95": upper, "lower_95": lower,
        "confidence": confidence,
    }
