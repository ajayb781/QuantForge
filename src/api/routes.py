from fastapi import APIRouter, HTTPException

from src.connectors.repositery import get_market_data
from fastapi.encoders import jsonable_encoder

from src.api.schemas import BacktestRequest
from src.backtesting.config import BacktestConfig
from src.backtesting.runner import BacktestRunner

from src.api.schemas import OptimizationRequest
from src.backtesting.optimizer import StrategyOptimizer

from fastapi import Query
from src.ingestion.stock_search import search_stocks

from src.api.schemas import StockSyncRequest
from src.ingestion.service import sync_stock_data

from src.connectors.backtest_repository import (
    save_backtest,
    get_backtest_runs,
    get_backtest_trades
)


router = APIRouter()


@router.get("/market-data")
def market_data(
    symbol: str = "SBIN.NS"
):

    data = get_market_data(symbol, "1d")

    if data.empty:

        raise HTTPException(
            status_code=404,
            detail="Market data not found"
        )

    records = []

    for row in data.itertuples(index=False):

        records.append({
            "timestamp": row.Date.isoformat(),
            "symbol": row.Symbol,
            "open": float(row.Open),
            "high": float(row.High),
            "low": float(row.Low),
            "close": float(row.Close),
            "volume": int(row.Volume)
        })

    return {
        "symbol": symbol,
        "interval": "1d",
        "total_candles": len(records),
        "candles": records
    }

@router.post("/backtest")
def run_backtest(request: BacktestRequest):

    config = BacktestConfig(
        **request.model_dump()
    )

    runner = BacktestRunner(config)

    try:

        result = runner.run()

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    backtest_id = save_backtest(config, result)

    result["backtest_id"] = backtest_id

    return jsonable_encoder(result)


@router.get("/backtests")
def backtest_history():

    runs = get_backtest_runs()

    return jsonable_encoder({
        "total_backtests": len(runs),
        "backtests": runs
    })


@router.get("/backtests/{backtest_id}")
def backtest_details(backtest_id: int):

    runs = get_backtest_runs()

    selected_run = next(
        (
            run for run in runs
            if run["backtest_id"] == backtest_id
        ),
        None
    )

    if selected_run is None:

        raise HTTPException(
            status_code=404,
            detail="Backtest not found"
        )

    trades = get_backtest_trades(backtest_id)

    return jsonable_encoder({
        "backtest": selected_run,
        "trades": trades
    })


@router.post("/optimize")
def optimize_strategy(request: OptimizationRequest):

    config = BacktestConfig(
        **request.model_dump(
            exclude={"fast_periods", "slow_periods"}
        )
    )

    optimizer = StrategyOptimizer(config)

    try:

        results = optimizer.run(
            request.fast_periods,
            request.slow_periods
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    records = results.to_dict(orient="records")

    return jsonable_encoder({
        "symbol": config.symbol,
        "total_combinations": len(records),
        "best_strategy": records[0],
        "results": records
    })


@router.get("/stocks/search")
def stock_search(
    q: str = Query(min_length=2, max_length=100)
):

    try:
        results = search_stocks(q.strip()) 

    except Exception as error:

        raise HTTPException(
            status_code=502,
            detail="Stock search provider unavailable"
        ) from error

    return {
        "query": q,
        "total_results": len(results),
        "stocks": results
    }

@router.post("/market-data/sync")
def sync_market_data(request: StockSyncRequest):

    try:

        result = sync_stock_data(
            request.symbol,
            request.company_name,
            request.force_refresh
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    return result