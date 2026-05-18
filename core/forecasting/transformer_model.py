"""
SentinelQuant AI — Transformer Time-Series Forecaster
======================================================
Temporal Fusion Transformer-inspired architecture for multi-horizon
crypto price forecasting with self-attention.
"""
from __future__ import annotations
import math
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.preprocessing import MinMaxScaler
from typing import Dict, Optional, Tuple
from loguru import logger


class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 500):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        self.register_buffer("pe", pe.unsqueeze(0))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.pe[:, :x.size(1)]


class TimeSeriesTransformer(nn.Module):
    def __init__(self, input_size: int, d_model: int = 64, nhead: int = 4,
                 num_layers: int = 3, dropout: float = 0.1, output_size: int = 1):
        super().__init__()
        self.input_proj = nn.Linear(input_size, d_model)
        self.pos_encoder = PositionalEncoding(d_model)
        encoder_layer = nn.TransformerEncoderLayer(d_model=d_model, nhead=nhead,
                                                    dim_feedforward=d_model * 4,
                                                    dropout=dropout, batch_first=True)
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.fc_out = nn.Sequential(
            nn.Linear(d_model, d_model // 2), nn.GELU(), nn.Dropout(dropout),
            nn.Linear(d_model // 2, output_size))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = self.input_proj(x)
        x = self.pos_encoder(x)
        x = self.transformer(x)
        return self.fc_out(x[:, -1, :])


class TransformerForecaster:
    """Transformer-based time-series forecaster with positional encoding and self-attention."""
    def __init__(self, seq_length: int = 60, d_model: int = 64, nhead: int = 4, num_layers: int = 3):
        self.seq_length = seq_length
        self.d_model = d_model
        self.nhead = nhead
        self.num_layers = num_layers
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.scaler = MinMaxScaler()
        self.model: Optional[TimeSeriesTransformer] = None
        self._trained = False
        logger.info(f"TransformerForecaster initialized | device={self.device}")

    def _prepare_sequences(self, data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        X, y = [], []
        for i in range(self.seq_length, len(data)):
            X.append(data[i - self.seq_length:i])
            y.append(data[i, 0])
        return np.array(X), np.array(y)

    def train(self, df: pd.DataFrame, epochs: int = 80, batch_size: int = 32) -> Dict:
        features = [c for c in ["close", "volume", "open", "high", "low"] if c in df.columns]
        data = df[features].values
        scaled = self.scaler.fit_transform(data)
        X, y = self._prepare_sequences(scaled)

        split = int(len(X) * 0.8)
        train_X = torch.FloatTensor(X[:split]).to(self.device)
        train_y = torch.FloatTensor(y[:split]).to(self.device)
        val_X = torch.FloatTensor(X[split:]).to(self.device)
        val_y = torch.FloatTensor(y[split:]).to(self.device)

        self.model = TimeSeriesTransformer(input_size=len(features), d_model=self.d_model,
                                            nhead=self.nhead, num_layers=self.num_layers).to(self.device)
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=0.001, weight_decay=1e-4)
        criterion = nn.HuberLoss()
        best_val = float("inf")

        for epoch in range(epochs):
            self.model.train()
            for i in range(0, len(train_X), batch_size):
                xb = train_X[i:i + batch_size]
                yb = train_y[i:i + batch_size]
                pred = self.model(xb).squeeze()
                loss = criterion(pred, yb)
                optimizer.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                optimizer.step()

            self.model.eval()
            with torch.no_grad():
                val_pred = self.model(val_X).squeeze()
                val_loss = criterion(val_pred, val_y).item()
            if val_loss < best_val:
                best_val = val_loss
            if (epoch + 1) % 20 == 0:
                logger.info(f"Transformer Epoch {epoch+1}/{epochs} | val_loss={val_loss:.6f}")

        self._trained = True
        return {"epochs": epochs, "best_val_loss": best_val}

    def predict(self, df: pd.DataFrame, horizon: int = 24) -> Dict:
        if not self._trained or self.model is None:
            raise RuntimeError("Model not trained")
        features = [c for c in ["close", "volume", "open", "high", "low"] if c in df.columns]
        data = self.scaler.transform(df[features].values[-self.seq_length:])
        self.model.eval()
        predictions = []
        current = data.copy()
        for _ in range(horizon):
            x = torch.FloatTensor(current[-self.seq_length:]).unsqueeze(0).to(self.device)
            with torch.no_grad():
                pred = self.model(x).cpu().numpy()[0, 0]
            predictions.append(pred)
            new_row = current[-1].copy()
            new_row[0] = pred
            current = np.vstack([current, new_row])

        dummy = np.zeros((len(predictions), len(features)))
        dummy[:, 0] = predictions
        inv = self.scaler.inverse_transform(dummy)[:, 0]
        return {"predictions": inv.tolist(), "horizon": horizon, "method": "transformer"}
