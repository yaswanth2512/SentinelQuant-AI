<p align="center">
  <h1 align="center">SentinelQuant AI</h1>
  <p align="center"><strong>Autonomous Crypto Market Monitoring and Strategy Intelligence Platform</strong></p>
  <p align="center">
    <em>Next-generation AI-powered quantitative research infrastructure for institutional-grade crypto market intelligence</em>
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" />
  <img src="https://img.shields.io/badge/FastAPI-0.115-009688?style=for-the-badge&logo=fastapi&logoColor=white" />
  <img src="https://img.shields.io/badge/PyTorch-2.5-EE4C2C?style=for-the-badge&logo=pytorch&logoColor=white" />
  <img src="https://img.shields.io/badge/Streamlit-1.41-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" />
  <img src="https://img.shields.io/badge/Docker-Compose-2496ED?style=for-the-badge&logo=docker&logoColor=white" />
  <img src="https://img.shields.io/badge/LangChain-Agents-1C3C3C?style=for-the-badge&logo=langchain&logoColor=white" />
  <img src="https://img.shields.io/badge/C++-17-00599C?style=for-the-badge&logo=c%2B%2B&logoColor=white" />
</p>

---

## Overview

**SentinelQuant AI** is a production-grade, research-oriented autonomous crypto market monitoring and strategy intelligence platform. It combines **quantitative analytics**, **deep learning forecasting**, **multi-agent AI orchestration**, and **real-time market surveillance** into a unified platform designed for institutional quant research.

### Key Capabilities

| Capability | Description |
|---|---|
| **Multi-Exchange Data Ingestion** | Real-time OHLCV, tickers, and order book data via CCXT |
| **Quantitative Analytics Engine** | 25+ technical indicators, volatility estimators, regime detection |
| **AI Forecasting** | LSTM + Transformer ensemble with MC Dropout confidence intervals |
| **5 Autonomous Agents** | Volatility, Risk, Strategy, Sentiment, Execution monitoring |
| **Backtesting Laboratory** | Event-driven backtesting with walk-forward analysis |
| **C++ Monitoring Engine** | Low-level C++ daemon with POSIX threads for high-performance anomaly logging |
| **AI-Powered Intelligence** | Automated market briefings, anomaly explanations, alert prioritization |
| **Risk Management** | Sharpe, Sortino, VaR, CVaR, drawdown analysis |
| **Autonomous Alerts** | Severity-scored alerts with cooldown and prioritization |

---

## Architecture

```
┌─────────────────────────────────────────────────────┐
│                  STREAMLIT DASHBOARD                │
│  Live Market │ Forecast │ Volatility │ Risk │ Alerts│
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────────┐
│                   FASTAPI BACKEND                   │
│     /market  /analytics  /forecast  /agents  /alerts│
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────────┐
│              CORE INTELLIGENCE ENGINE               │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │ Market   │  │Analytics │  │  AI Forecasting  │   │
│  │ Data     │  │ Engine   │  │  LSTM+Transformer│   │
│  │ Ingestion│  │ 25+ TIs  │  │  MC Dropout CI   │   │
│  └──────────┘  └──────────┘  └──────────────────┘   │
│                                                     │
│  ┌──────────────────────────────────────────────┐   │
│  │         AUTONOMOUS AGENT ORCHESTRATOR        │   │
│  │  Volatility │ Risk │ Strategy │ Sentiment    │   │   
│  │  Execution Watchdog │ Alert Aggregation│    ]│   │
│  └──────────────────────────────────────────────┘   │
│                                                     │
│  ┌──────────┐  ┌──────────┐  ┌──────────────────┐   │
│  │Backtesting│ │  Regime  │  │   Volatility     │   │
│  │ Engine   │  │ Detection│  │   Analysis       │   │
│  └──────────┘  └──────────┘  └──────────────────┘   │
└──────────────────────┬──────────────────────────────┘
                       │
┌──────────────────────┴──────────────────────────────┐
│              DATA & STORAGE LAYER                   │
│     PostgreSQL  │  Redis  │  Parquet Cache          │
└─────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────┐
│             LOW-LEVEL C++ DIAGNOSTICS LAYER         │
│                                                     │
│  ┌──────────────────────────────────────────────┐   │
│  │ C++ Monitoring Engine (TCP IPC)              │   │
│  │ ├─ TCP Server (Python Client Integration)    │   │
│  │ └─ Multi-Threaded Logger (pthread)           │   │
│  │    ├─ Alert Worker Queue                     │   │
│  │    └─ Metrics Worker Queue                   │   │
│  └──────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────┘
```

---

## Project Structure

```
sentinelquant-ai/
├── config/                    # Configuration management
│   ├── settings.py            # Pydantic settings with env overrides
│   └── logging_config.py      # Structured logging (Loguru)
├── core/                      # Core intelligence modules
│   ├── market_data/           # Multi-exchange data ingestion
│   │   ├── ingestion.py       # CCXT-based OHLCV/ticker/orderbook
│   │   ├── historical.py      # Historical data with Parquet cache
│   │   └── websocket_feed.py  # Real-time WebSocket streaming
│   ├── analytics/             # Quantitative analytics engine
│   │   ├── technical_indicators.py  # 25+ indicators (RSI, MACD, BB, etc.)
│   │   ├── volatility.py      # Parkinson, Garman-Klass, Yang-Zhang
│   │   ├── risk_metrics.py    # Sharpe, Sortino, VaR, CVaR, drawdowns
│   │   └── regime_detection.py # GMM-based regime classification
│   ├── forecasting/           # AI/ML forecasting engine
│   │   ├── lstm_model.py      # LSTM with attention + MC Dropout
│   │   ├── transformer_model.py # Transformer with positional encoding
│   │   └── ensemble.py        # Adaptive ensemble with inverse-loss weights
│   ├── agents/                # Autonomous monitoring agents
│   │   ├── base_agent.py      # Agent lifecycle, alerts, cooldowns
│   │   ├── volatility_agent.py # Spike & regime detection
│   │   ├── risk_agent.py      # Drawdown, Sharpe decay, VaR breach
│   │   ├── strategy_agent.py  # Strategy decay, signal divergence
│   │   ├── sentiment_agent.py # Fear/Greed, funding rates
│   │   ├── execution_agent.py # Latency, slippage, fill rate
│   │   └── orchestrator.py    # Multi-agent orchestration
│   └── backtesting/           # Backtesting laboratory
│       ├── engine.py          # Event-driven with slippage modeling
│       └── strategies.py      # Momentum, Mean Reversion, Trend Following
├── cpp_engine/                # High-Performance C++ Diagnostics
│   ├── CMakeLists.txt         # Build configuration
│   ├── include/               # C++ Headers (Logger, TcpServer, MonitoringEngine)
│   └── src/                   # C++ Implementation (pthreads, IPC sockets)
├── api/                       # FastAPI REST API
│   ├── main.py                # Application entry point
│   └── routes/                # API endpoint handlers
├── database/                  # Database layer
│   ├── models.py              # SQLAlchemy ORM models
│   └── connection.py          # Async session management
├── dashboard/                 # Streamlit visualization
│   ├── app.py                 # Main dashboard (Command Center)
│   └── pages/                 # 8 specialized dashboards
├── tests/                     # Test suite
├── scripts/                   # Utility scripts
├── docker-compose.yml         # Full stack deployment
├── Dockerfile                 # Production container
└── requirements.txt           # Python dependencies
```

---

## Quick Start

### Prerequisites
- Python 3.11+
- Docker & Docker Compose (optional)
- PostgreSQL 16+ (or use Docker)

### Option 1: Docker (Recommended)
```bash
# Clone and navigate
git clone https://github.com/yourusername/sentinelquant-ai.git
cd sentinelquant-ai

# Configure environment
cp .env.example .env
# Edit .env with your API keys

# Launch full stack
docker-compose up -d

# Access:
# API:       http://localhost:8000/docs
# Dashboard: http://localhost:8501
```

### Option 2: Local Development
```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt

# Configure
cp .env.example .env

# Seed demo data
python scripts/seed_data.py

# Start API server
uvicorn api.main:app --reload --port 8000

# Start Dashboard (new terminal)
streamlit run dashboard/app.py

# Run agents (new terminal)
python scripts/run_agents.py
```

---

## Autonomous Monitoring Agents

| Agent | Monitors | Alert Types |
|---|---|---|
| **Volatility Agent** | Volatility spikes, regime shifts | Extreme/high volatility warnings |
| **Risk Agent** | Drawdowns, Sharpe decay, VaR breaches | Portfolio risk alerts |
| **Strategy Agent** | Strategy decay, signal divergence, regime misalignment | Strategy health warnings |
| **Sentiment Agent** | Fear/Greed Index, funding rates, social sentiment | Market sentiment shifts |
| **Execution Agent** | Latency, slippage, fill rates, price divergence | Execution quality alerts |

---

## Quantitative Analytics

### Technical Indicators (25+)
- **Trend**: SMA, EMA, MACD, ADX
- **Momentum**: RSI, Stochastic, CCI, Williams %R, MFI
- **Volatility**: Bollinger Bands, ATR, Keltner Channels
- **Volume**: OBV, VWAP, Money Flow Index

### Volatility Estimators
- Realized (Close-to-Close)
- Parkinson (High-Low Range)
- Garman-Klass (OHLC)
- Yang-Zhang (Most Efficient OHLC)

### Risk Metrics
- Sharpe, Sortino, Calmar Ratios
- Value-at-Risk (VaR) — Historical & Parametric
- Conditional VaR (Expected Shortfall)
- Maximum Drawdown with Recovery Analysis

---

## AI/ML Models

### LSTM Forecaster
- Multi-layer LSTM with self-attention mechanism
- MC Dropout for uncertainty quantification
- 95% confidence intervals
- Early stopping with learning rate scheduling

### Transformer Forecaster
- Positional encoding for temporal awareness
- Multi-head self-attention
- Huber loss for robustness to outliers

### Ensemble
- Adaptive weighting based on inverse validation loss
- Model disagreement detection

---

## Research Context

This platform demonstrates competency in:

1. **Quantitative Research**: Advanced volatility modeling (Parkinson, Garman-Klass, Yang-Zhang), regime detection via GMM, risk-adjusted performance metrics
2. **AI/ML Engineering**: Production LSTM/Transformer architectures with uncertainty quantification, ensemble learning
3. **High-Performance Systems**: C++ multi-threaded monitoring daemon using POSIX threads, TCP IPC communication
4. **Autonomous Systems**: Multi-agent architecture with lifecycle management, alert prioritization, cooldown mechanisms
5. **Financial Engineering**: Backtesting with slippage modeling, walk-forward validation, strategy comparison
6. **Infrastructure**: Async Python, FastAPI, PostgreSQL, Docker, WebSockets, structured logging

---

## API Documentation

Interactive docs available at `http://localhost:8000/docs` (Swagger UI)

### Key Endpoints
| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/market/ohlcv/{symbol}` | OHLCV candlestick data |
| GET | `/api/v1/analytics/indicators/{symbol}` | Technical indicator signals |
| GET | `/api/v1/analytics/volatility/{symbol}` | Volatility analysis report |
| GET | `/api/v1/analytics/risk/{symbol}` | Risk metrics report |
| GET | `/api/v1/analytics/regime/{symbol}` | Market regime detection |
| GET | `/api/v1/forecast/predict/{symbol}` | AI price forecasting |
| POST | `/api/v1/agents/run` | Run all monitoring agents |
| GET | `/api/v1/agents/briefing` | AI market intelligence briefing |
| GET | `/api/v1/backtest/run/{symbol}` | Run strategy backtest |
| GET | `/api/v1/backtest/compare/{symbol}` | Compare strategies |
| GET | `/api/v1/alerts/` | Get all monitoring alerts |



## License

MIT License — see [LICENSE](LICENSE) for details.

---

<p align="center">
  <strong>Built with ❤️ for quantitative research and AI engineering excellence</strong>
</p>
