# 🏗️ SentinelQuant AI — System Architecture

## Architecture Overview

SentinelQuant AI follows a layered, modular architecture inspired by institutional quant trading infrastructure. Each layer is independently testable and horizontally scalable.

## Layer Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                    PRESENTATION LAYER                            │
│                                                                  │
│   ┌─────────────┐  ┌─────────────┐  ┌─────────────────────┐    │
│   │  Streamlit   │  │  FastAPI    │  │  WebSocket Server   │    │
│   │  Dashboard   │  │  REST API   │  │  (Real-time Feed)   │    │
│   │  (8 pages)   │  │  (6 routes) │  │                     │    │
│   └──────┬──────┘  └──────┬──────┘  └──────────┬──────────┘    │
└──────────┼─────────────────┼────────────────────┼───────────────┘
           │                 │                    │
┌──────────┼─────────────────┼────────────────────┼───────────────┐
│          ▼                 ▼                    ▼                │
│                    INTELLIGENCE LAYER                            │
│                                                                  │
│   ┌────────────────────────────────────────────────────────┐    │
│   │            AGENT ORCHESTRATOR                           │    │
│   │                                                         │    │
│   │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │    │
│   │  │Volatility│ │   Risk   │ │ Strategy │ │Sentiment │  │    │
│   │  │  Agent   │ │  Agent   │ │  Agent   │ │  Agent   │  │    │
│   │  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │    │
│   │                    ┌──────────┐                         │    │
│   │                    │Execution │                         │    │
│   │                    │ Watchdog │                         │    │
│   │                    └──────────┘                         │    │
│   └────────────────────────────────────────────────────────┘    │
│                                                                  │
│   ┌────────────────┐  ┌────────────────┐  ┌────────────────┐   │
│   │  AI Forecasting │  │ Quant Analytics │  │  Backtesting   │   │
│   │  LSTM+Trans.   │  │  25+ Indicators │  │  Walk-Forward  │   │
│   │  Ensemble      │  │  4 Vol Estimat. │  │  3 Strategies  │   │
│   │  MC Dropout    │  │  Regime Detect. │  │  PnL Sim       │   │
│   └────────────────┘  └────────────────┘  └────────────────┘   │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────┴──────────────────────────────────────┐
│                      DATA LAYER                                  │
│                                                                  │
│   ┌──────────────┐  ┌──────────────┐  ┌──────────────────┐     │
│   │ Market Data   │  │  PostgreSQL  │  │   Redis Cache    │     │
│   │ Ingestion     │  │  (7 tables)  │  │   (Pub/Sub)      │     │
│   │ CCXT + WS     │  │              │  │                  │     │
│   └──────────────┘  └──────────────┘  └──────────────────┘     │
└──────────────────────────┬──────────────────────────────────────┘
                           │
┌──────────────────────────┴──────────────────────────────────────┐
│                  DIAGNOSTICS & IPC LAYER                         │
│                                                                  │
│   ┌────────────────────────────────────────────────────────┐    │
│   │              C++ MONITORING ENGINE (Daemon)             │    │
│   │                                                         │    │
│   │  ┌──────────┐ ┌──────────┐ ┌───────────────┐          │    │
│   │  │TCP Server│ │Alert Thrd│ │Metrics Thread │          │    │
│   │  │(Port 9000│ │ (pthread)│ │  (pthread)    │          │    │
│   │  └──────────┘ └──────────┘ └───────────────┘          │    │
│   └────────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────────┘
```

## Design Principles

1. **Separation of Concerns**: Each module has a single responsibility
2. **Async-First**: All I/O operations are async for maximum throughput
3. **Agent Autonomy**: Each agent operates independently with its own lifecycle
4. **Cross-Language IPC**: High-speed C++ telemetry via TCP Sockets
5. **Observable**: Structured logging with Loguru + Low-level C++ diagnostics
6. **Configurable**: All thresholds and parameters are environment-configurable
7. **Testable**: Every component has unit tests with synthetic data

## Data Flow

```
Exchange APIs → CCXT Adapter → Normalization → Parquet Cache
                                    │
                            Analytics Engine
                            (Indicators, Vol, Risk)
                                    │
                        ┌───────────┼───────────┐
                        ▼           ▼           ▼
                   Forecasting   Agents     Backtesting
                   (LSTM/Trans)  (5 types)  (3 strategies)
                        │           │           │
                        ▼           ▼           ▼
                    Dashboard   C++ Engine   Performance
                    (Plotly)   (TCP Sockets)  (Metrics)
                                    │
                                 Alerts
```

## Database Schema

| Table | Purpose | Key Fields |
|---|---|---|
| `market_data` | OHLCV storage | symbol, timestamp, OHLCV |
| `strategy_signals` | Trading signals | strategy, signal, confidence |
| `anomalies` | Detected anomalies | type, severity, z_score |
| `sentiment_scores` | Sentiment data | source, score, fear_greed |
| `forecasts` | Model predictions | model, horizon, predictions |
| `monitoring_alerts` | Agent alerts | agent, severity, message |
| `backtesting_results` | Backtest outcomes | strategy, sharpe, drawdown |

## Scalability Considerations

- **Horizontal**: Agent orchestrator can distribute across workers
- **Vertical**: GPU acceleration for LSTM/Transformer training
- **Caching**: Redis for hot data, Parquet for historical
- **Queue**: Celery-ready for async task processing
- **Container**: Docker Compose for full stack deployment
