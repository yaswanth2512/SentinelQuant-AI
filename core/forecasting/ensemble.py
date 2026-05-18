"""
SentinelQuant AI — Ensemble Forecaster
========================================
Combines LSTM and Transformer predictions with adaptive weighting.
"""
from __future__ import annotations
from typing import Dict, Optional
import numpy as np
import pandas as pd
from loguru import logger
from core.forecasting.lstm_model import LSTMForecaster
from core.forecasting.transformer_model import TransformerForecaster


class EnsembleForecaster:
    """Weighted ensemble of LSTM and Transformer forecasters with adaptive weight tuning."""
    def __init__(self, lstm_weight: float = 0.6, transformer_weight: float = 0.4):
        self.lstm = LSTMForecaster()
        self.transformer = TransformerForecaster()
        self.weights = {"lstm": lstm_weight, "transformer": transformer_weight}
        self._trained = False

    def train(self, df: pd.DataFrame, **kwargs) -> Dict:
        lstm_result = self.lstm.train(df, **kwargs)
        transformer_result = self.transformer.train(df, **kwargs)
        # Adaptive weighting: inverse of validation loss
        lstm_inv = 1 / (lstm_result["best_val_loss"] + 1e-8)
        trans_inv = 1 / (transformer_result["best_val_loss"] + 1e-8)
        total = lstm_inv + trans_inv
        self.weights["lstm"] = lstm_inv / total
        self.weights["transformer"] = trans_inv / total
        self._trained = True
        logger.info(f"Ensemble trained | weights={self.weights}")
        return {"lstm": lstm_result, "transformer": transformer_result, "weights": self.weights}

    def predict(self, df: pd.DataFrame, horizon: int = 24) -> Dict:
        lstm_pred = self.lstm.predict(df, horizon)
        trans_pred = self.transformer.predict(df, horizon)
        ensemble = (np.array(lstm_pred["predictions"]) * self.weights["lstm"] +
                    np.array(trans_pred["predictions"]) * self.weights["transformer"])
        confidence = lstm_pred.get("confidence", [0.5] * horizon)
        return {
            "predictions": ensemble.tolist(),
            "lstm_predictions": lstm_pred["predictions"],
            "transformer_predictions": trans_pred["predictions"],
            "confidence": confidence, "weights": self.weights,
            "horizon": horizon, "method": "ensemble_adaptive",
        }
