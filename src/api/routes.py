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
from time import perf_counter
from src.api.schemas import StockSyncRequest
from src.ingestion.service import (
    sync_stock_data,
    ensure_current_market_data
)

from celery.result import AsyncResult
from celery.exceptions import CeleryError
from kombu.exceptions import OperationalError

from src.tasks.celery_app import celery_app
from src.tasks.backtest_tasks import run_backtest_task

from src.cache.cache_manager import CacheManager

from functools import lru_cache
from datetime import date

from src.ml.inference import MLPredictor



from src.connectors.backtest_repository import (
    save_backtest,
    get_backtest_runs,
    get_backtest_trades
)


router = APIRouter()


@router.get("/market-data")
def market_data(symbol: str = "SBIN.NS"):
    start_time = perf_counter()
    cache_key = f"market_data:{symbol}:1d"

    cached_data = cache.get(cache_key)

    if cached_data is not None:

        elapsed_ms = (perf_counter() - start_time) * 1000

        print(f"CACHE HIT: {symbol} | {elapsed_ms:.3f} ms")

        return {
            **cached_data,
            "source": "redis",
            "response_time_ms": round(elapsed_ms, 3)
        }

    print(f"CACHE MISS: {symbol}")

    data = ensure_current_market_data(symbol)

    if data.empty:
        raise HTTPException(
            status_code=404,
            detail="Market data not found"
        )

    candles = []

    for row in data.itertuples(index=False):
        candles.append({
            "timestamp": row.Date.isoformat(),
            "symbol": row.Symbol,
            "open": float(row.Open),
            "high": float(row.High),
            "low": float(row.Low),
            "close": float(row.Close),
            "volume": int(row.Volume)
        })

    result = {
        "symbol": symbol,
        "interval": "1d",
        "total_candles": len(candles),
        "candles": candles
    }

    cache.set(cache_key, result, ttl=300)

    elapsed_ms = (perf_counter() - start_time) * 1000

    print(f"CACHE MISS: {symbol} | {elapsed_ms:.3f} ms")

    return {
        **result,
        "source": "postgresql",
        "response_time_ms": round(elapsed_ms, 3)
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


cache = CacheManager()


@router.post("/backtest/async", status_code=202)
def submit_backtest(request: BacktestRequest):

    try:
        task = run_backtest_task.delay(
            request.model_dump()
        )

    except (CeleryError, OperationalError) as error:
        raise HTTPException(
            status_code=503,
            detail="Task service unavailable"
        ) from error

    return {
        "task_id": task.id,
        "status": "ACCEPTED",
        "message": "Backtest submitted successfully"
    }


@router.get("/tasks/{task_id}")
def get_task_status(task_id: str):

    task = AsyncResult(
        task_id,
        app=celery_app
    )

    status = task.status

    response = {
        "task_id": task_id,
        "status": status
    }

    if status == "SUCCESS":
        response["result"] = task.result

    elif status == "FAILURE":
        response["error"] = "Backtest execution failed"

    return jsonable_encoder(response)

@lru_cache(maxsize=1)
def get_ml_predictor():

    try:
        return MLPredictor()

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=503,
            detail="ML model unavailable"
        ) from error


@router.get("/ml/predict/{symbol}")
def ml_predict(symbol: str, as_of: date | None = None):

    predictor = get_ml_predictor()

    try:

        return predictor.predict(
            symbol.upper(),
            as_of=as_of
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error


@router.get("/ml/history/{symbol}")
def ml_history(symbol: str):

    predictor = get_ml_predictor()

    try:

        predictions = predictor.predict_history(
            symbol.upper()
        )

    except ValueError as error:

        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    records = []

    for row in predictions.itertuples(index=False):

        records.append({
            "timestamp": row.Date.isoformat(),
            "symbol": row.Symbol,
            "probability_outperformance": float(
                row.probability_outperformance
            )
        })

    return {
        "symbol": symbol.upper(),
        "model": predictor.artifact["model_name"],
        "version": predictor.artifact["version"],
        "prediction_horizon": predictor.artifact[
            "prediction_horizon"
        ],
        "total_predictions": len(records),
        "status": "experimental",
        "predictions": records
    }


@router.get("/ml/model")
def ml_model_metadata():

    predictor = get_ml_predictor()

    metadata = {
        key: value
        for key, value in predictor.artifact.items()
        if key != "model"
    }

    return jsonable_encoder(metadata)