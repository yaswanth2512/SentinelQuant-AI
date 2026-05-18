"""SentinelQuant AI — Unit Tests for Analytics Engine"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest
import numpy as np
import pandas as pd
from core.market_data.historical import HistoricalDataManager
from core.analytics.technical_indicators import TechnicalIndicatorEngine
from core.analytics.volatility import VolatilityAnalyzer
from core.analytics.risk_metrics import RiskMetricsEngine
from core.analytics.regime_detection import RegimeDetector


@pytest.fixture
def sample_data():
    mgr = HistoricalDataManager()
    return mgr.generate_synthetic_data("BTC/USDT", days=180, timeframe="1h")


@pytest.fixture
def sample_returns(sample_data):
    return sample_data["close"].pct_change().dropna()


class TestTechnicalIndicators:
    def test_sma(self, sample_data):
        sma = TechnicalIndicatorEngine.sma(sample_data["close"], 20)
        assert len(sma) == len(sample_data)
        assert not sma.isna().all()

    def test_rsi(self, sample_data):
        rsi = TechnicalIndicatorEngine.rsi(sample_data["close"], 14)
        valid = rsi.dropna()
        assert valid.min() >= 0
        assert valid.max() <= 100

    def test_macd(self, sample_data):
        line, signal, hist = TechnicalIndicatorEngine.macd(sample_data["close"])
        assert len(line) == len(sample_data)
        assert not line.isna().all()

    def test_bollinger_bands(self, sample_data):
        upper, mid, lower = TechnicalIndicatorEngine.bollinger_bands(sample_data["close"])
        valid = upper.dropna() - lower.dropna()
        assert (valid >= 0).all()

    def test_compute_all(self, sample_data):
        enriched = TechnicalIndicatorEngine.compute_all(sample_data)
        assert "rsi_14" in enriched.columns
        assert "macd" in enriched.columns
        assert "bb_upper" in enriched.columns
        assert len(enriched) == len(sample_data)


class TestVolatility:
    def test_realized_vol(self, sample_returns):
        vol = VolatilityAnalyzer.realized_volatility(sample_returns, 30)
        assert not vol.isna().all()

    def test_parkinson(self, sample_data):
        vol = VolatilityAnalyzer.parkinson_volatility(sample_data, 30)
        assert not vol.isna().all()

    def test_spike_detection(self, sample_returns):
        spikes = VolatilityAnalyzer.detect_volatility_spikes(sample_returns)
        assert isinstance(spikes, pd.DataFrame)

    def test_regime(self, sample_returns):
        regime = VolatilityAnalyzer.volatility_regime(sample_returns)
        assert set(regime.dropna().unique()).issubset({"low", "normal", "high", "extreme"})


class TestRiskMetrics:
    def test_sharpe(self, sample_returns):
        sr = RiskMetricsEngine.sharpe_ratio(sample_returns)
        assert isinstance(sr, float)

    def test_max_drawdown(self, sample_returns):
        dd = RiskMetricsEngine.max_drawdown(sample_returns)
        assert dd["max_drawdown"] <= 0

    def test_var(self, sample_returns):
        var = RiskMetricsEngine.value_at_risk(sample_returns, 0.95)
        assert var < 0  # VaR should be negative for returns

    def test_full_report(self, sample_returns):
        report = RiskMetricsEngine.full_risk_report(sample_returns)
        assert "sharpe_ratio" in report
        assert "max_drawdown" in report


class TestRegimeDetection:
    def test_regime_detection(self, sample_data):
        detector = RegimeDetector(n_regimes=3)
        summary = detector.regime_summary(sample_data)
        assert "current_regime" in summary
        assert "stability_score" in summary
