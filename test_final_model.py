import pandas as pd

from src.ingestion.bulk_sync import TRAINING_STOCKS

from src.ml.dataset import (
    generate_multi_stock_dataset,
    split_multi_stock_dataset
)

from src.ml.trainer import train_logistic_regression
from src.ml.evaluater import evaluate_model
from src.ml.features import FEATURE_COLUMNS


dataset = generate_multi_stock_dataset(
    TRAINING_STOCKS.keys(),
    horizon=5
)

train, validation, test = split_multi_stock_dataset(
    dataset
)

# Combine training and validation observations
development_data = pd.concat(
    [train, validation],
    ignore_index=True
).sort_values(["Date", "Symbol"])

# Verify that future labels do not overlap test data
assert (
    development_data["target_date"].max()
    < test["Date"].min()
)

# Train our selected model
model = train_logistic_regression(development_data)

# Evaluate on untouched test data
metrics = evaluate_model(model, test)

majority_class = development_data["target"].mode().iloc[0]

baseline = (
    test["target"] == majority_class
).mean()

print("\nFINAL MODEL EVALUATION")

print("Model: Logistic Regression")
print("Features:", len(FEATURE_COLUMNS))
print("Training samples:", len(development_data))
print("Testing samples:", len(test))

print("\nTesting period:")
print("Start:", test["Date"].min())
print("End:", test["Date"].max())

print(f"\nBaseline accuracy: {baseline:.4f}")

for name, value in metrics.items():

    if isinstance(value, float):
        print(f"{name}: {value:.4f}")
    else:
        print(f"{name}: {value}")


from pathlib import Path
from datetime import datetime, timezone
import joblib


model_directory = Path("models")
model_directory.mkdir(parents=True, exist_ok=True)

artifact = {
    "model": model,

    "model_name": "Logistic Regression",

    "version": "1.0.0",

    "features": FEATURE_COLUMNS.copy(),

    "prediction_horizon": 5,

    "training_symbols": list(TRAINING_STOCKS.keys()),

    "training_start": str(development_data["Date"].min()),

    "training_end": str(development_data["Date"].max()),

    "last_training_target_date": str(
        development_data["target_date"].max()
    ),

    "test_start": str(test["Date"].min()),

    "test_end": str(test["Date"].max()),

    "test_metrics": metrics,

    "baseline_accuracy": float(baseline),

    "created_at": datetime.now(timezone.utc).isoformat(),

    "status": "experimental"
}

model_path = model_directory / "quantforge_ml_v1.joblib"

joblib.dump(artifact, model_path)

print("\nModel saved successfully!")
print("Location:", model_path)
print("Size:", model_path.stat().st_size, "bytes")