from dataclasses import asdict
from psycopg.types.json import Jsonb

from src.connectors.get_connection import get_connections


def save_backtest(config, result):

    strategy_name = {
        "ema": "EMA_CROSSOVER",
        "ml": "ML_EXTRA_TREES"
    }[config.strategy]

    # Convert dataclass into dictionary
    configuration = asdict(config)

    # Store actual backtesting period
    configuration["actual_start_date"] = (
        result["start_date"]
    )

    configuration["actual_end_date"] = (
        result["end_date"]
    )

    # Store model information
    configuration["model_name"] = result.get(
        "model_name"
    )

    configuration["model_version"] = result.get(
        "model_version"
    )

    with get_connections() as conn:

        with conn.cursor() as cur:

            cur.execute(
                """
                INSERT INTO backtest_runs (
                    symbol,
                    strategy,
                    configuration,
                    initial_capital,
                    final_equity,
                    net_profit,
                    return_pct,
                    benchmark_return,
                    total_executions
                )
                VALUES (
                    %s, %s, %s, %s, %s,
                    %s, %s, %s, %s
                )
                RETURNING backtest_id
                """,
                (
                    config.symbol,
                    strategy_name,
                    Jsonb(configuration),
                    result["initial_capital"],
                    result["final_equity"],
                    result["net_profit"],
                    result["return_pct"],
                    result["benchmark_return"],
                    result["total_executions"]
                )
            )

            backtest_id = cur.fetchone()[0]

            records = []

            for trade in result["trade_history"]:

                records.append((
                    backtest_id,
                    trade.symbol,
                    trade.timestamp,
                    trade.side.value,
                    trade.quantity,
                    trade.fill_price,
                    trade.commission
                ))

            if records:

                cur.executemany(
                    """
                    INSERT INTO backtest_trades (
                        backtest_id,
                        symbol,
                        timestamp,
                        side,
                        quantity,
                        fill_price,
                        commission
                    )
                    VALUES (%s, %s, %s, %s, %s, %s, %s)
                    """,
                    records
                )

    return backtest_id


def get_backtest_runs():

    with get_connections() as conn:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    backtest_id,
                    symbol,
                    strategy,
                    configuration,
                    initial_capital,
                    final_equity,
                    return_pct,
                    benchmark_return,
                    total_executions,
                    created_at
                FROM backtest_runs
                ORDER BY created_at DESC, backtest_id DESC
                """
            )

            records = cur.fetchall()

            columns = [
                col.name for col in cur.description
            ]

    return [
        dict(zip(columns, row))
        for row in records
    ]


def get_backtest_trades(backtest_id):

    with get_connections() as conn:

        with conn.cursor() as cur:

            cur.execute(
                """
                SELECT
                    trade_id,
                    backtest_id,
                    symbol,
                    timestamp,
                    side,
                    quantity,
                    fill_price,
                    commission
                FROM backtest_trades
                WHERE backtest_id = %s
                ORDER BY timestamp, trade_id
                """,
                (backtest_id,)
            )

            records = cur.fetchall()

            columns = [
                col.name for col in cur.description
            ]

    return [
        dict(zip(columns, row))
        for row in records
    ]