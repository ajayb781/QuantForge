from pathlib import Path

import joblib
import pandas as pd

from src.connectors.repositery import get_market_data

from src.ml.features import (
    generate_features,
    generate_market_features,
    add_market_context
)


class MLPredictor:

    def __init__(self):

        model_path = (
            Path(__file__).resolve().parents[2]
            / "models"
            / "quantforge_ml_v2.joblib"
        )

        self.artifact = joblib.load(model_path)

        self.model = self.artifact["model"]

        self.features = self.artifact["features"]


    def predict(self, symbol, as_of=None):

        # Automatically refresh data for latest predictions

        if as_of is None:

            from src.ingestion.service import (
                ensure_current_market_data,
                ensure_nifty_for_date
            )

            stock_data = ensure_current_market_data(symbol)

            if stock_data.empty:

                raise ValueError("Stock data unavailable")

            market_data = ensure_nifty_for_date(
                stock_data["Date"].max()
            )

        else:

            # Historical predictions use stored data only

            stock_data = get_market_data(symbol, "1d")

            market_data = get_market_data("^NSEI", "1d")


        if stock_data.empty or market_data.empty:

            raise ValueError("Market data unavailable")


        stock_data = stock_data.sort_values("Date")

        market_data = market_data.sort_values("Date")


        if as_of is not None:

            cutoff = pd.Timestamp(as_of)

            if cutoff.tzinfo is None:

                cutoff = cutoff.tz_localize("Asia/Kolkata")

            stock_data = stock_data[
                stock_data["Date"] <= cutoff
            ].copy()

            market_data = market_data[
                market_data["Date"] <= cutoff
            ].copy()


        if stock_data.empty or market_data.empty:

            raise ValueError("No historical data available")


        latest_date = stock_data["Date"].iloc[-1]


        market_data = market_data[
            market_data["Date"] <= latest_date
        ].copy()


        if market_data.empty:

            raise ValueError("Nifty data unavailable")


        if market_data["Date"].iloc[-1] != latest_date:

            raise ValueError("Nifty data is not up to date")


        stock_features = generate_features(stock_data)

        market_features = generate_market_features(
            market_data
        )


        data = add_market_context(
            stock_features,
            market_features
        )


        latest = data[
            data["Date"] == latest_date
        ].tail(1)


        if (
            latest.empty
            or latest[self.features].isna().any().any()
        ):

            raise ValueError("Latest features unavailable")


        if pd.Timestamp(latest_date) <= pd.Timestamp(
            self.artifact["last_training_target_date"]
        ):

            raise ValueError("Prediction overlaps training period")


        X = latest[self.features]


        positive_class = list(
            self.model.classes_
        ).index(1)


        probability = self.model.predict_proba(X)[
            0, positive_class
        ]


        return {

            "symbol": symbol,

            "timestamp": str(latest_date),

            "model": self.artifact["model_name"],

            "version": self.artifact["version"],

            "prediction_horizon": self.artifact[
                "prediction_horizon"
            ],

            "probability_outperformance": round(
                float(probability), 4
            ),

            "status": self.artifact["status"]

        }


    def predict_history(self, symbol):

        # Historical inference does not refresh market data

        stock_data = get_market_data(symbol, "1d")

        market_data = get_market_data("^NSEI", "1d")


        if stock_data.empty or market_data.empty:

            raise ValueError("Market data unavailable")


        stock_data = stock_data.sort_values("Date")

        market_data = market_data.sort_values("Date")


        stock_features = generate_features(stock_data)

        market_features = generate_market_features(
            market_data
        )


        data = add_market_context(
            stock_features,
            market_features
        )


        training_cutoff = pd.Timestamp(
            self.artifact["last_training_target_date"]
        )


        data = data[
            data["Date"] > training_cutoff
        ].copy()


        data = data[
            data["Date"].isin(market_data["Date"])
        ].copy()


        data = data.dropna(
            subset=self.features
        ).sort_values("Date")


        if data.empty:

            raise ValueError("No usable historical features")


        X = data[self.features]


        positive_class = list(
            self.model.classes_
        ).index(1)


        probabilities = self.model.predict_proba(X)[
            :, positive_class
        ]


        predictions = data[["Date", "Symbol"]].copy()


        predictions["probability_outperformance"] = (
            probabilities
        )


        return predictions.reset_index(drop=True)


if __name__ == "__main__":

    predictor = MLPredictor()

    predictions = predictor.predict_history("SBIN.NS")


    print("\n========== FIRST PREDICTIONS ==========")

    print(predictions.head(10))


    print("\n========== LAST PREDICTIONS ==========")

    print(predictions.tail(10))


    print("\nTotal predictions:", len(predictions))


    print("\n========== CONSISTENCY CHECK ==========")


    all_passed = True


    test_indices = [
        0,
        len(predictions) // 2,
        len(predictions) - 1
    ]


    for index in test_indices:

        row = predictions.iloc[index]


        individual = predictor.predict(
            "SBIN.NS",
            as_of=row["Date"]
        )


        batch_probability = round(
            float(row["probability_outperformance"]), 4
        )


        individual_probability = individual[
            "probability_outperformance"
        ]


        difference = abs(
            batch_probability - individual_probability
        )


        match = (
            batch_probability == individual_probability
        )


        print("\nDate:", row["Date"])

        print("Batch prediction:", batch_probability)

        print("Individual prediction:", individual_probability)

        print("Difference:", difference)

        print("Match:", match)


        if not match:

            all_passed = False


    print("\n========== VALIDATION RESULT ==========")


    if all_passed:

        print("All consistency checks passed!")

    else:

        raise AssertionError(
            "Batch and individual predictions are inconsistent"
        )