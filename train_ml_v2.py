from pathlib import Path
from datetime import datetime, timezone

import joblib
import pandas as pd

from src.ingestion.bulk_sync import TRAINING_STOCKS
from src.ml.dataset import generate_multi_stock_dataset
from src.ml.trainer import train_extra_trees
from src.ml.evaluater import evaluate_model
from src.ml.features import FEATURE_COLUMNS


# Generate dataset
dataset = generate_multi_stock_dataset(
    TRAINING_STOCKS.keys(),
    horizon=5
)

# Fixed testing boundary
test_start = pd.Timestamp(
    "2025-02-18",
    tz="Asia/Kolkata"
)

# Historical development data
development_data = dataset[
    (dataset["Date"] < test_start) &
    (dataset["target_date"] < test_start)
].copy()

# Later testing data
test = dataset[
    dataset["Date"] >= test_start
].copy()

assert not development_data.empty
assert not test.empty

# Prevent overlapping training labels
assert (
    development_data["target_date"].max()
    < test["Date"].min()
)

# Train Extra Trees model
model = train_extra_trees(development_data)

# Evaluate model
metrics = evaluate_model(model, test)

majority_class = development_data["target"].mode().iloc[0]

baseline = (
    test["target"] == majority_class
).mean()

# Create model artifact
artifact = {
    "model": model,
    "model_name": "Extra Trees",
    "version": "2.0.0",
    "features": FEATURE_COLUMNS.copy(),
    "target_type": "nifty_relative_outperformance",
    "benchmark": "^NSEI",
    "prediction_horizon": 5,

    "training_symbols": sorted(
        development_data["Symbol"].unique().tolist()
    ),

    "training_start": str(
        development_data["Date"].min()
    ),

    "training_end": str(
        development_data["Date"].max()
    ),

    "last_training_target_date": str(
        development_data["target_date"].max()
    ),

    "test_start": str(test["Date"].min()),
    "test_end": str(test["Date"].max()),

    "test_metrics": metrics,
    "baseline_accuracy": float(baseline),

    "created_at": datetime.now(
        timezone.utc
    ).isoformat(),

    "status": "experimental"
}

# Save artifact
model_directory = Path("models")
model_directory.mkdir(parents=True, exist_ok=True)

model_path = model_directory / "quantforge_ml_v2.joblib"

joblib.dump(artifact, model_path)

print("\n========== MODEL V2 ==========")
print("Model:", artifact["model_name"])
print("Target:", artifact["target_type"])
print("Features:", len(FEATURE_COLUMNS))
print("Training samples:", len(development_data))
print("Testing samples:", len(test))
print("Training end:", artifact["training_end"])
print("Last training target:", artifact["last_training_target_date"])
print("Testing starts:", artifact["test_start"])
print("Baseline accuracy:", round(baseline, 4))

print("\n========== METRICS ==========")

for name, value in metrics.items():
    print(f"{name}: {value}")

print("\nModel saved successfully!")
print("Location:", model_path)
print("Size:", round(model_path.stat().st_size / 1024, 2), "KB")