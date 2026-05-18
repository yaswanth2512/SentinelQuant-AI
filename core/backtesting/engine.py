"""
SentinelQuant AI — Backtesting Engine
=======================================
Event-driven backtesting with PnL simulation, slippage modeling,
rolling evaluation, and comprehensive performance metrics.
"""
from __future__ import annotations
from typing import Dict, List, Optional
import numpy as np
import pandas as pd
from loguru import logger
from core.backtesting.strategies import BaseStrategy
from core.analytics.risk_metrics import RiskMetricsEngine


class BacktestEngine:
    """Production backtesting engine with realistic execution modeling."""

    def __init__(self, initial_capital: float = 100000, commission_bps: float = 10,
                 slippage_bps: float = 5):
        self.initial_capital = initial_capital
        self.commission_rate = commission_bps / 10000
        self.slippage_rate = slippage_bps / 10000

    def run(self, df: pd.DataFrame, strategy: BaseStrategy,
            position_size: float = 1.0) -> Dict:
        """Run backtest and return comprehensive results."""
        signals = strategy.generate_signals(df)
        prices = df["close"].copy()
        
        # Position tracking
        position = 0.0
        cash = self.initial_capital
        equity_curve = []
        trades = []
        
        for i in range(len(df)):
            price = prices.iloc[i]
            signal = signals.iloc[i]
            
            # Execute signal
            if signal != position:
                # Close existing position
                if position != 0:
                    exit_price = price * (1 - self.slippage_rate * np.sign(position))
                    pnl = position * position_size * (exit_price - entry_price)
                    commission = abs(position * position_size * exit_price) * self.commission_rate
                    cash += pnl - commission
                    trades.append({"entry_price": entry_price, "exit_price": exit_price,
                                   "direction": "long" if position > 0 else "short",
                                   "pnl": pnl - commission, "timestamp": str(df.index[i])})
                
                # Open new position
                if signal != 0:
                    entry_price = price * (1 + self.slippage_rate * np.sign(signal))
                    position = signal
                else:
                    position = 0
            
            # Mark to market
            mtm = cash
            if position != 0:
                mtm += position * position_size * (price - entry_price)
            equity_curve.append(mtm)
        
        eq = pd.Series(equity_curve, index=df.index)
        returns = eq.pct_change().dropna()
        risk = RiskMetricsEngine()
        
        winning_trades = [t for t in trades if t["pnl"] > 0]
        losing_trades = [t for t in trades if t["pnl"] <= 0]
        
        results = {
            "strategy": strategy.name,
            "equity_curve": eq,
            "total_return": float((eq.iloc[-1] / self.initial_capital) - 1),
            "sharpe_ratio": risk.sharpe_ratio(returns),
            "sortino_ratio": risk.sortino_ratio(returns),
            "max_drawdown": risk.max_drawdown(returns)["max_drawdown"],
            "total_trades": len(trades),
            "winning_trades": len(winning_trades),
            "losing_trades": len(losing_trades),
            "win_rate": len(winning_trades) / len(trades) if trades else 0,
            "avg_win": np.mean([t["pnl"] for t in winning_trades]) if winning_trades else 0,
            "avg_loss": np.mean([t["pnl"] for t in losing_trades]) if losing_trades else 0,
            "profit_factor": (sum(t["pnl"] for t in winning_trades) /
                              abs(sum(t["pnl"] for t in losing_trades))) if losing_trades else float("inf"),
            "trades": trades[-20:],  # Last 20 trades
        }
        
        logger.info(f"Backtest complete | {strategy.name} | Return={results['total_return']:.2%} | Sharpe={results['sharpe_ratio']:.3f}")
        return results

    def walk_forward(self, df: pd.DataFrame, strategy: BaseStrategy,
                     n_splits: int = 5, train_ratio: float = 0.7) -> List[Dict]:
        """Walk-forward analysis to detect overfitting."""
        split_size = len(df) // n_splits
        results = []
        for i in range(n_splits):
            start = i * split_size
            end = min(start + split_size, len(df))
            split_df = df.iloc[start:end]
            train_end = int(len(split_df) * train_ratio)
            test_df = split_df.iloc[train_end:]
            if len(test_df) > 50:
                result = self.run(test_df, strategy)
                result["fold"] = i + 1
                results.append(result)
        return results

    def compare_strategies(self, df: pd.DataFrame, strategies: List[BaseStrategy]) -> pd.DataFrame:
        """Compare multiple strategies side by side."""
        comparison = []
        for strat in strategies:
            result = self.run(df, strat)
            comparison.append({
                "strategy": strat.name,
                "total_return": result["total_return"],
                "sharpe_ratio": result["sharpe_ratio"],
                "max_drawdown": result["max_drawdown"],
                "win_rate": result["win_rate"],
                "total_trades": result["total_trades"],
                "profit_factor": result["profit_factor"],
            })
        return pd.DataFrame(comparison).set_index("strategy")
