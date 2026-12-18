# QuantForge

QuantForge is a quantitative research and paper trading platform
for Indian equities, built using Python, FastAPI, PostgreSQL,
Redis, Celery and React.

The platform allows users to explore historical market data,
backtest trading strategies, analyze performance and manually
trade historical markets using virtual capital.

## Features

- Historical NSE stock data ingestion and automatic synchronization.
- Interactive candlestick charts with volume and EMA indicators.
- Event-driven backtesting with EMA and machine learning strategies.
- Simulated order execution with slippage and commission.
- Portfolio management, position sizing and risk controls.
- Performance analysis using CAGR, Sharpe ratio, Sortino ratio,
  maximum drawdown and other trading metrics.
- Historical market replay and manual paper trading.
- Asynchronous backtesting using Celery and Redis.
- Persistent backtest history and trade executions.
- Experimental machine learning research dashboard.

## Tech Stack

- **Backend:** Python, FastAPI, Pydantic
- **Frontend:** React, TypeScript, Vite, Lightweight Charts
- **Database:** PostgreSQL, Psycopg
- **Caching and task processing:** Redis, Celery
- **Machine learning:** Scikit-learn, XGBoost, Pandas, NumPy
- **Infrastructure:** Docker, Docker Compose
- **Market data:** Yahoo Finance

## Architecture

The frontend communicates with the Python backend through REST APIs.

Historical market data is fetched from Yahoo Finance, validated
and stored in PostgreSQL. Redis caches frequently requested data
to reduce repeated database queries.

Backtest requests are submitted to Celery workers through a Redis
message broker. The workers execute trading strategies, calculate
performance metrics and persist results in PostgreSQL.

The backtesting engine processes four types of events:

```
Market Event -> Signal Event -> Order Event -> Fill Event
```

Each order passes through risk management and simulated execution
before updating the portfolio. Execution takes place on a subsequent
candle to avoid same-candle execution bias.

## Machine Learning

The ML component estimates whether a stock will outperform
the Nifty 50 index over the next five trading sessions.

Logistic Regression, Random Forest, XGBoost and Extra Trees
were evaluated using historical data from 16 NSE stocks
and 27 engineered features.

The selected experimental Extra Trees model achieved:

| Metric | Result |
|---|---:|
| Test accuracy | 50.57% |
| Baseline accuracy | 50.99% |
| ROC-AUC | 0.4976 |
| F1 score | 0.4106 |

Chronological splitting, walk-forward validation and
training-target boundary checks were used during evaluation.

The results do not demonstrate a reliable predictive edge.
The model is included for research and experimentation.

## Project Structure

```
QuantForge/
├── frontend/       React and TypeScript frontend
├── db/             PostgreSQL schema
├── models/         Trained ML artifacts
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
├── compose.yaml
├── Dockerfile.worker
├── requirements.txt
└── start.ps1
```

## Getting Started

### Prerequisites

- Python 3.12
- PostgreSQL
- Node.js and npm
- Docker Desktop

### Backend setup

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Environment variables

```powershell
Copy-Item .env.example .env
Copy-Item .env.worker.example .env.worker
```

Configure your PostgreSQL credentials in both environment files.

### Database setup

```powershell
createdb -h localhost -U postgres quantforge
psql -h localhost -U postgres -d quantforge -f db/schema.sql
```

### Frontend setup

```powershell
cd frontend
npm install
cd ..
```

Ensure `models/quantforge_ml_v2.joblib` is available.

### Running the application

Start PostgreSQL and Docker Desktop, then run:

```powershell
.\start.ps1 -Build
```

For subsequent launches:

```powershell
.\start.ps1
```

- Frontend: http://localhost:5173
- Backend: http://127.0.0.1:8000
- API documentation: http://127.0.0.1:8000/docs

To initialize Nifty benchmark data:

```powershell
python -m src.ingestion.sync_market_index
```

## Testing

```powershell
python -m unittest discover -s tests -v
```

The unit test suite contains 24 tests covering indicator
calculations, portfolio accounting, order execution,
transaction costs and risk constraints.

## Screenshots

### Markets

![Markets](docs/screenshots/markets.png)

### Backtesting

![Backtesting](docs/screenshots/backtesting.png)

### Paper Trading

![Paper Trading](docs/screenshots/paper-trading.png)

## Limitations

QuantForge uses historical daily market data and simulated
execution. It does not support live brokerage orders.

Paper trading is currently single-stock and long-only.
Manual trading sessions are not persisted.

## Author

Ajay Bhatia
