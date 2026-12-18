# QuantForge

QuantForge is a full-stack quantitative trading research,
historical backtesting, and paper trading platform for Indian
equities.

It combines an event-driven trading engine, historical market
replay, machine learning research, and asynchronous background
processing within a unified web interface.

## Features

- Historical NSE market data ingestion
- PostgreSQL-backed OHLCV storage
- Dynamic stock search and data synchronization
- Interactive candlestick charts with EMA and volume indicators
- Event-driven strategy backtesting
- EMA crossover and experimental ML strategies
- Simulated order execution, slippage, and commissions
- Portfolio accounting and risk management
- Buy-and-hold benchmark comparison
- Financial performance and trade analytics
- Interactive historical market replay
- Manual paper trading with virtual capital
- Machine learning research dashboard
- Persistent backtest history
- Redis caching and asynchronous Celery workers

## Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite |
| Visualization | Lightweight Charts |
| Backend | Python, FastAPI, Pydantic |
| Database | PostgreSQL, Psycopg |
| Caching | Redis |
| Background Processing | Celery |
| Data Processing | Pandas, NumPy |
| Machine Learning | Scikit-learn, XGBoost, Joblib |
| Market Data | Yahoo Finance / yfinance |
| Containerization | Docker, Docker Compose |
| Testing | Python unittest |
| Version Control | Git, GitHub |

## System Architecture

```mermaid
flowchart TD
    UI["React + TypeScript Frontend"]
    API["FastAPI Backend"]
    CACHE[("Redis Cache")]
    BROKER[("Redis Task Broker")]
    RESULT[("Redis Task Results")]
    DB[("PostgreSQL")]
    WORKER["Celery Workers"]
    INGESTION["Data Ingestion Service"]
    YAHOO["Yahoo Finance"]
    ENGINE["Event-Driven Backtesting Engine"]
    ML["ML Inference"]
    ANALYTICS["Performance Analytics"]

    UI <-->|HTTP / JSON| API

    API <--> CACHE
    API <--> DB
    API --> INGESTION
    API --> ML
    API --> BROKER
    BROKER --> WORKER
    WORKER --> RESULT
    API --> RESULT

    INGESTION <--> YAHOO
    INGESTION --> DB
    INGESTION --> CACHE

    WORKER --> ENGINE
    ENGINE --> DB
    ENGINE --> ML
    ENGINE --> ANALYTICS
```

## Event-Driven Trading Engine

QuantForge models strategy execution through four event types.

```mermaid
flowchart LR
    A["Market Event"] --> B["Strategy"]
    B --> C["Signal Event"]
    C --> D["Risk Manager"]
    D --> E["Order Event"]
    E --> F["Execution Engine"]
    F --> G["Fill Event"]
    G --> H["Portfolio Manager"]
    H --> I["Performance Analytics"]
```

Orders generated using a completed candle are eligible for
execution at a subsequent candle's opening price.

The execution engine incorporates:

- Transaction costs
- Slippage
- Allocation limits
- Cash reserve requirements
- Insufficient-funds rejection
- Insufficient-holdings rejection

## Application Interface

### Markets

Interactive historical candlestick charts, dynamic stock
search, volume, EMA overlays, OHLC statistics, and data refresh.

### Backtesting

Configure strategy parameters, date ranges, starting capital,
allocation limits, slippage, and commissions.

Analyze strategy performance using equity curves, trade
executions, and buy-and-hold comparisons.

### Paper Trading

Practice manual historical trading with virtual capital.

Orders execute at subsequent session openings, while portfolio
equity, cash, realized P&L, and unrealized P&L update during replay.

### ML Research

Inspect experimental model predictions, historical probabilities,
input features, training information, and out-of-sample metrics.

### History

Retrieve previously saved backtests, strategy configurations,
summary results, and individual trade executions from PostgreSQL.

## Machine Learning Research

QuantForge includes an experimental classification model that
estimates whether an equity will outperform the Nifty 50 index
over the next five trading sessions.

### Research Pipeline

```mermaid
flowchart TD
    A["Historical OHLCV Data"] --> B["Feature Engineering"]
    C["Nifty 50 Data"] --> B
    B --> D["Multi-Stock Dataset"]
    D --> E["Chronological Splitting"]
    E --> F["Model Training"]
    F --> G["Validation"]
    G --> H["Out-of-Sample Testing"]
    H --> I["Versioned Model Artifact"]
    I --> J["Inference and Backtesting"]
```

Models investigated include:

- Logistic Regression
- Random Forest
- XGBoost
- Extra Trees

The selected experimental model uses 27 input features and
was developed using historical data from 16 NSE equities.

### Model Evaluation

| Metric | Extra Trees v2 |
|---|---:|
| Accuracy | 50.57% |
| Baseline accuracy | 50.99% |
| Precision | 49.39% |
| Recall | 35.13% |
| F1 score | 0.4106 |
| ROC-AUC | 0.4976 |

These results do not establish a reliable predictive trading
edge. The model is retained as an experimental research
component rather than presented as a profitable trading system.

The research pipeline incorporates chronological data splits,
training-target boundary checks, walk-forward evaluation,
and historical inference.

## Performance Analytics

QuantForge calculates:

- Total return
- Realized and unrealized profit/loss
- Compound annual growth rate (CAGR)
- Maximum drawdown
- Annualized volatility
- Sharpe ratio
- Sortino ratio
- Win rate
- Profit factor
- Average winning and losing trade
- Trade expectancy

Benchmark comparisons should be interpreted with awareness
of differences in capital allocation and market exposure.

## Database Design

```mermaid
erDiagram
    COMPANIES ||--o{ MARKET_DATA : contains
    BACKTEST_RUNS ||--o{ BACKTEST_TRADES : records

    COMPANIES {
        string symbol PK
        string company_name
    }

    MARKET_DATA {
        string symbol PK, FK
        timestamp timestamp PK
        string interval PK
        numeric open
        numeric high
        numeric low
        numeric close
        bigint volume
    }

    BACKTEST_RUNS {
        integer backtest_id PK
        string symbol
        string strategy
        jsonb configuration
        numeric initial_capital
        numeric final_equity
        numeric return_pct
        numeric benchmark_return
    }

    BACKTEST_TRADES {
        integer trade_id PK
        integer backtest_id FK
        string symbol
        timestamp timestamp
        string side
        integer quantity
        numeric fill_price
        numeric commission
    }
```

This diagram represents the core application tables.
The complete database schema is available in `db/schema.sql`.

## Project Structure

```text
QuantForge/
├── db/
│   └── schema.sql
├── frontend/
│   ├── src/
│   ├── package.json
│   └── vite.config.ts
├── models/
├── src/
│   ├── analytics/
│   ├── api/
│   ├── backtesting/
│   ├── cache/
│   ├── connectors/
│   ├── engine/
│   ├── execution/
│   ├── ingestion/
│   ├── ml/
│   ├── portfolio/
│   ├── risk/
│   ├── stratergy/
│   └── tasks/
├── tests/
├── .env.example
├── .env.worker.example
├── compose.yaml
├── Dockerfile.worker
├── requirements.txt
├── start.ps1
└── README.md
```

Additional research scripts are included in the repository
for model experimentation, evaluation, and development.

## Local Installation

### Prerequisites

- Python 3.12
- PostgreSQL
- Node.js and npm
- Docker Desktop
- Git

The provided startup script targets Windows PowerShell.

### 1. Clone the repository

```bash
git clone <repository-url>
cd QuantForge
```

### 2. Configure Python

```powershell
python -m venv .venv

.\.venv\Scripts\Activate.ps1

pip install -r requirements.txt
```

### 3. Configure environment variables

```powershell
Copy-Item .env.example .env

Copy-Item .env.worker.example .env.worker
```

Set the appropriate PostgreSQL credentials in both files.

Never commit real environment files or database passwords.

### 4. Initialize PostgreSQL

For a new installation, create the database and restore the
provided schema.

```powershell
createdb -h localhost -U postgres quantforge

psql -h localhost -U postgres -d quantforge -f db/schema.sql
```

Ensure the PostgreSQL command-line tools are installed and
available in PATH.

Skip schema initialization if the database has already been
configured.

### 5. Install frontend dependencies

```powershell
cd frontend

npm install

cd ..
```

### 6. Verify model artifact

Ensure the following file exists:

```text
models/quantforge_ml_v2.joblib
```

Only load model artifacts from sources you trust.

### 7. Start QuantForge

Ensure PostgreSQL and Docker Desktop are running.

```powershell
.\start.ps1 -Build
```

The application starts Redis, the Celery worker, FastAPI, and
the React development server.

| Service | Address |
|---|---|
| Frontend | http://localhost:5173 |
| Backend | http://127.0.0.1:8000 |
| Swagger documentation | http://127.0.0.1:8000/docs |

For subsequent launches:

```powershell
.\start.ps1
```

Press Enter in the startup terminal to stop the services.

### Market Data Initialization

Historical stock data can be downloaded through the Markets
interface.

Initialize or refresh Nifty benchmark data using:

```powershell
python -m src.ingestion.sync_market_index
```

ML inference requires sufficient historical candles and aligned
benchmark data.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/market-data` | Retrieve market candles |
| GET | `/stocks/search` | Search NSE stocks |
| POST | `/market-data/sync` | Synchronize stock data |
| POST | `/backtest` | Execute a synchronous backtest |
| POST | `/backtest/async` | Submit a background backtest |
| GET | `/tasks/{task_id}` | Retrieve task status and results |
| POST | `/optimize` | Evaluate strategy configurations |
| GET | `/backtests` | Retrieve saved backtests |
| GET | `/backtests/{backtest_id}` | Retrieve saved executions |
| GET | `/ml/predict/{symbol}` | Retrieve model prediction |
| GET | `/ml/history/{symbol}` | Retrieve historical predictions |
| GET | `/ml/model` | Retrieve model metadata |

Interactive API documentation is available through Swagger UI.

## Testing

Run the automated unit test suite:

```powershell
python -m unittest discover -s tests -v
```

The current suite contains 24 passing tests covering:

- Technical indicator calculations
- Portfolio accounting
- Profit and loss calculations
- Capital and holdings validation
- Transaction costs and slippage
- Allocation limits
- Subsequent-candle execution
- Rejection of same-candle execution

Validate the frontend production build:

```powershell
cd frontend

npm run build
```

## Limitations

- Historical daily data rather than real-time market feeds.
- Simulated execution rather than live brokerage integration.
- Experimental ML model without an established trading edge.
- Single-stock, long-only manual paper trading sessions.
- Manual paper trading sessions are not persistently stored.
- Simplified market-calendar-based freshness checks.
- Historical data availability and accuracy depend on the provider.
- No production authentication or multi-tenant account management.

QuantForge is intended for educational purposes, software
engineering research, and simulated strategy evaluation.

## Author

**Ajay Bhatia**

Electronics and Telecommunication Engineering
Veermata Jijabai Technological Institute (VJTI)

Developed as a full-stack quantitative finance and software
engineering project.
