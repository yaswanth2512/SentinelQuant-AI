"""
SentinelQuant AI — LSTM Time-Series Forecaster
================================================
Deep learning LSTM model for crypto price forecasting with
sequence modeling, attention mechanisms, and confidence scoring.
"""
from __future__ import annotations
import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from sklearn.preprocessing import MinMaxScaler
from typing import Dict, Optional, Tuple
from loguru import logger


class LSTMNetwork(nn.Module):
    """Multi-layer LSTM with attention and dropout for time-series forecasting."""
    def __init__(self, input_size: int, hidden_size: int = 128, num_layers: int = 3,
                 dropout: float = 0.2, output_size: int = 1):
        super().__init__()
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.lstm = nn.LSTM(input_size, hidden_size, num_layers, batch_first=True,
                            dropout=dropout if num_layers > 1 else 0)
        self.attention = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2), nn.Tanh(),
            nn.Linear(hidden_size // 2, 1), nn.Softmax(dim=1))
        self.fc = nn.Sequential(
            nn.Linear(hidden_size, hidden_size // 2), nn.ReLU(), nn.Dropout(dropout),
            nn.Linear(hidden_size // 2, output_size))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        lstm_out, _ = self.lstm(x)
        attn_weights = self.attention(lstm_out)
        context = (lstm_out * attn_weights).sum(dim=1)
        return self.fc(context)


class LSTMForecaster:
    """
    Production LSTM forecaster with:
    - Multi-feature input (price, volume, indicators)
    - Sliding window sequence generation
    - Train/validation split with early stopping
    - Confidence interval estimation via MC Dropout
    """
    def __init__(self, seq_length: int = 60, hidden_size: int = 128,
                 num_layers: int = 3, learning_rate: float = 0.001):
        self.seq_length = seq_length
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.lr = learning_rate
        self.device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.scaler = MinMaxScaler()
        self.model: Optional[LSTMNetwork] = None
        self._trained = False
        logger.info(f"LSTMForecaster initialized | device={self.device} | seq_len={seq_length}")

    def _prepare_sequences(self, data: np.ndarray) -> Tuple[np.ndarray, np.ndarray]:
        X, y = [], []
        for i in range(self.seq_length, len(data)):
            X.append(data[i - self.seq_length:i])
            y.append(data[i, 0])  # Predict first feature (close price)
        return np.array(X), np.array(y)

    def train(self, df: pd.DataFrame, epochs: int = 100, batch_size: int = 32,
              features: list = None, val_split: float = 0.2) -> Dict:
        features = features or ["close", "volume", "open", "high", "low"]
        available = [f for f in features if f in df.columns]
        data = df[available].values
        scaled = self.scaler.fit_transform(data)
        X, y = self._prepare_sequences(scaled)

        split = int(len(X) * (1 - val_split))
        X_train, X_val = X[:split], X[split:]
        y_train, y_val = y[:split], y[split:]

        train_ds = TensorDataset(torch.FloatTensor(X_train), torch.FloatTensor(y_train))
        val_ds = TensorDataset(torch.FloatTensor(X_val), torch.FloatTensor(y_val))
        train_dl = DataLoader(train_ds, batch_size=batch_size, shuffle=True)
        val_dl = DataLoader(val_ds, batch_size=batch_size)

        self.model = LSTMNetwork(input_size=len(available), hidden_size=self.hidden_size,
                                  num_layers=self.num_layers).to(self.device)
        optimizer = torch.optim.Adam(self.model.parameters(), lr=self.lr, weight_decay=1e-5)
        scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(optimizer, patience=10, factor=0.5)
        criterion = nn.MSELoss()

        best_val_loss = float("inf")
        patience, patience_counter = 20, 0
        history = {"train_loss": [], "val_loss": []}

        for epoch in range(epochs):
            self.model.train()
            train_loss = 0
            for xb, yb in train_dl:
                xb, yb = xb.to(self.device), yb.to(self.device)
                pred = self.model(xb).squeeze()
                loss = criterion(pred, yb)
                optimizer.zero_grad()
                loss.backward()
                torch.nn.utils.clip_grad_norm_(self.model.parameters(), 1.0)
                optimizer.step()
                train_loss += loss.item()

            self.model.eval()
            val_loss = 0
            with torch.no_grad():
                for xb, yb in val_dl:
                    xb, yb = xb.to(self.device), yb.to(self.device)
                    pred = self.model(xb).squeeze()
                    val_loss += criterion(pred, yb).item()

            train_loss /= len(train_dl)
            val_loss /= len(val_dl)
            history["train_loss"].append(train_loss)
            history["val_loss"].append(val_loss)
            scheduler.step(val_loss)

            if val_loss < best_val_loss:
                best_val_loss = val_loss
                patience_counter = 0
            else:
                patience_counter += 1
                if patience_counter >= patience:
                    logger.info(f"Early stopping at epoch {epoch+1}")
                    break

            if (epoch + 1) % 10 == 0:
                logger.info(f"Epoch {epoch+1}/{epochs} | train={train_loss:.6f} | val={val_loss:.6f}")

        self._trained = True
        return {"epochs_trained": epoch + 1, "best_val_loss": best_val_loss, "history": history}

    def predict(self, df: pd.DataFrame, horizon: int = 24, n_samples: int = 50) -> Dict:
        """Predict with MC Dropout confidence intervals."""
        if not self._trained or self.model is None:
            raise RuntimeError("Model not trained. Call train() first.")

        features = [c for c in ["close", "volume", "open", "high", "low"] if c in df.columns]
        data = self.scaler.transform(df[features].values[-self.seq_length:])
        predictions, all_samples = [], []

        self.model.train()  # Enable dropout for MC sampling
        for _ in range(n_samples):
            current = data.copy()
            sample_preds = []
            for _ in range(horizon):
                x = torch.FloatTensor(current[-self.seq_length:]).unsqueeze(0).to(self.device)
                with torch.no_grad():
                    pred = self.model(x).cpu().numpy()[0, 0]
                sample_preds.append(pred)
                new_row = current[-1].copy()
                new_row[0] = pred
                current = np.vstack([current, new_row])
            all_samples.append(sample_preds)

        samples = np.array(all_samples)
        mean_pred = samples.mean(axis=0)
        std_pred = samples.std(axis=0)

        # Inverse transform predictions
        dummy = np.zeros((len(mean_pred), len(features)))
        dummy[:, 0] = mean_pred
        inv_mean = self.scaler.inverse_transform(dummy)[:, 0]
        dummy[:, 0] = mean_pred + 1.96 * std_pred
        inv_upper = self.scaler.inverse_transform(dummy)[:, 0]
        dummy[:, 0] = mean_pred - 1.96 * std_pred
        inv_lower = self.scaler.inverse_transform(dummy)[:, 0]

        confidence = 1 - (std_pred / (np.abs(mean_pred) + 1e-8))
        confidence = np.clip(confidence, 0, 1)

        return {
            "predictions": inv_mean.tolist(), "upper_95": inv_upper.tolist(),
            "lower_95": inv_lower.tolist(), "confidence": confidence.tolist(),
            "horizon": horizon, "method": "lstm_mc_dropout",
        }
