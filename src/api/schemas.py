from typing import Literal

from pydantic import BaseModel, Field, model_validator
from datetime import date

class BacktestRequest(BaseModel):

    symbol: str = Field(
        default="SBIN.NS",
        min_length=1,
        max_length=20
    )

    interval: Literal["1d"] = "1d"

    initial_capital: float = Field(
        default=100000,
        gt=0
    )

    fast_period: int = Field(
        default=20,
        gt=0
    )

    slow_period: int = Field(
        default=50,
        gt=0
    )

    max_allocation: float = Field(
        default=0.20,
        gt=0,
        le=1
    )

    cash_reserve: float = Field(
        default=0.05,
        ge=0,
        lt=1
    )

    slippage: float = Field(
        default=0.0005,
        ge=0,
        lt=1
    )

    commission_rate: float = Field(
        default=0.001,
        ge=0,
        lt=1
                            )
    strategy: Literal["ema", "ml"] = "ema"

    probability_threshold: float = Field(
    default=0.5,
    gt=0,
    lt=1
                                        )

    start_date: str | None = Field(
    default=None,
    pattern=r"^\d{4}-\d{2}-\d{2}$"
                                )

    end_date: str | None = Field(
    default=None,
    pattern=r"^\d{4}-\d{2}-\d{2}$"
                                )
    @model_validator(mode="after")
    def validate_periods(self):

        if self.strategy == "ema":

            if self.fast_period >= self.slow_period:

                raise ValueError(
                "Fast EMA must be smaller than Slow EMA"
                )

        start = (
        date.fromisoformat(self.start_date)
        if self.start_date else None
        )

        end = (
        date.fromisoformat(self.end_date)
        if self.end_date else None
        )

        if start and end and start > end:

            raise ValueError(
            "Start date must be before or equal to end date"
        )

        return self


class OptimizationRequest(BacktestRequest):
    strategy: Literal["ema"] = "ema"
    fast_periods: list[int] = Field(
        default_factory=lambda: [5, 10, 15, 20],
        min_length=1,
        max_length=10
    )

    slow_periods: list[int] = Field(
        default_factory=lambda: [30, 50, 100],
        min_length=1,
        max_length=10
    )

    @model_validator(mode="after")
    def validate_optimization(self):

        if any(
            period <= 0
            for period in self.fast_periods + self.slow_periods
        ):
            raise ValueError("EMA periods must be positive")

        if not any(
            fast < slow
            for fast in self.fast_periods
            for slow in self.slow_periods
        ):
            raise ValueError("No valid EMA combinations")

        return self


class StockSyncRequest(BaseModel):

    symbol: str = Field(
        min_length=1,
        max_length=20,
        pattern=r"^[A-Z0-9&-]+\.NS$"
    )

    company_name: str = Field(
        min_length=1,
        max_length=200
    )

    force_refresh: bool = False