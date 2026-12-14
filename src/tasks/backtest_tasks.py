import time

from fastapi.encoders import jsonable_encoder

from src.tasks.celery_app import celery_app
from src.backtesting.config import BacktestConfig
from src.backtesting.runner import BacktestRunner
from src.connectors.backtest_repository import save_backtest


@celery_app.task
def test_task(a, b):
    time.sleep(5)
    return a + b


@celery_app.task
def run_backtest_task(parameters):

    config = BacktestConfig(**parameters)

    runner = BacktestRunner(config)

    result = runner.run()

    backtest_id = save_backtest(config, result)

    result["backtest_id"] = backtest_id

    return jsonable_encoder(result)