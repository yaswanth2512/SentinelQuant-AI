"""
SentinelQuant AI — Risk Metrics Engine
========================================
Portfolio and strategy risk analytics: Sharpe, Sortino, drawdowns,
VaR, CVaR, correlation analysis, risk-adjusted returns.
"""
from __future__ import annotations
from typing import Dict, Optional
import numpy as np
import pandas as pd
from loguru import logger


class RiskMetricsEngine:
    """Institutional-grade risk analytics for crypto portfolios and strategies."""

    @staticmethod
    def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.04, periods_per_year: int = 8760) -> float:
        excess = returns - risk_free_rate / periods_per_year
        if returns.std() == 0:
            return 0.0
        return float(np.sqrt(periods_per_year) * excess.mean() / returns.std())

    @staticmethod
    def sortino_ratio(returns: pd.Series, risk_free_rate: float = 0.04, periods_per_year: int = 8760) -> float:
        excess = returns - risk_free_rate / periods_per_year
        downside = returns[returns < 0].std()
        if downside == 0 or np.isnan(downside):
            return 0.0
        return float(np.sqrt(periods_per_year) * excess.mean() / downside)

    @staticmethod
    def calmar_ratio(returns: pd.Series, periods_per_year: int = 8760) -> float:
        ann_return = returns.mean() * periods_per_year
        cum = (1 + returns).cumprod()
        peak = cum.cummax()
        dd = (cum - peak) / peak
        max_dd = abs(dd.min())
        return float(ann_return / max_dd) if max_dd > 0 else 0.0

    @staticmethod
    def max_drawdown(returns: pd.Series) -> Dict:
        cum = (1 + returns).cumprod()
        peak = cum.cummax()
        dd = (cum - peak) / peak
        max_dd = dd.min()
        max_dd_idx = dd.idxmin()
        peak_idx = cum[:max_dd_idx].idxmax() if max_dd_idx is not None else None
        recovery = None
        if max_dd_idx is not None:
            recovery_mask = cum[max_dd_idx:] >= cum[peak_idx]
            if recovery_mask.any():
                recovery = str(recovery_mask.idxmax())
        return {
            "max_drawdown": float(max_dd), "peak_date": str(peak_idx),
            "trough_date": str(max_dd_idx), "recovery_date": recovery,
            "drawdown_series": dd,
        }

    @staticmethod
    def value_at_risk(returns: pd.Series, confidence: float = 0.95, method: str = "historical") -> float:
        if method == "historical":
            return float(returns.quantile(1 - confidence))
        elif method == "parametric":
            from scipy import stats
            z = stats.norm.ppf(1 - confidence)
            return float(returns.mean() + z * returns.std())
        return 0.0

    @staticmethod
    def conditional_var(returns: pd.Series, confidence: float = 0.95) -> float:
        var = returns.quantile(1 - confidence)
        return float(returns[returns <= var].mean())

    @staticmethod
    def rolling_sharpe(returns: pd.Series, window: int = 30, risk_free: float = 0.04) -> pd.Series:
        excess = returns - risk_free / 8760
        return np.sqrt(8760) * excess.rolling(window).mean() / returns.rolling(window).std()

    @staticmethod
    def correlation_matrix(price_dict: Dict[str, pd.Series]) -> pd.DataFrame:
        df = pd.DataFrame(price_dict)
        returns = df.pct_change().dropna()
        return returns.corr()

    @staticmethod
    def rolling_correlation(s1: pd.Series, s2: pd.Series, window: int = 30) -> pd.Series:
        return s1.pct_change().rolling(window).corr(s2.pct_change())

    @classmethod
    def full_risk_report(cls, returns: pd.Series) -> Dict:
        dd_info = cls.max_drawdown(returns)
        report = {
            "sharpe_ratio": cls.sharpe_ratio(returns),
            "sortino_ratio": cls.sortino_ratio(returns),
            "calmar_ratio": cls.calmar_ratio(returns),
            "max_drawdown": dd_info["max_drawdown"],
            "var_95": cls.value_at_risk(returns, 0.95),
            "cvar_95": cls.conditional_var(returns, 0.95),
            "var_99": cls.value_at_risk(returns, 0.99),
            "annualized_return": float(returns.mean() * 8760),
            "annualized_volatility": float(returns.std() * np.sqrt(8760)),
            "skewness": float(returns.skew()),
            "kurtosis": float(returns.kurtosis()),
            "win_rate": float((returns > 0).mean()),
            "profit_factor": float(returns[returns > 0].sum() / abs(returns[returns < 0].sum())) if (returns < 0).any() else float("inf"),
        }
        logger.info(f"Risk report | Sharpe={report['sharpe_ratio']:.3f} | MaxDD={report['max_drawdown']:.3%}")
        return report
