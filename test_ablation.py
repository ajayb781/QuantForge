import pandas as pd

from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, roc_auc_score

from src.ingestion.bulk_sync import TRAINING_STOCKS

from src.ml.dataset import (
    generate_multi_stock_dataset,
    split_multi_stock_dataset
)

from src.ml.features import FEATURE_COLUMNS


dataset = generate_multi_stock_dataset(
    TRAINING_STOCKS.keys(),
    horizon=5
)

train, validation, test = split_multi_stock_dataset(
    dataset
)

original_features = FEATURE_COLUMNS[:10]

advanced_features = FEATURE_COLUMNS[:20]

market_features = FEATURE_COLUMNS[20:]

feature_groups = {
    "Original": original_features,

    "Advanced Technical": advanced_features,

    "Original + Market": (
        original_features + market_features
    ),

    "All Features": FEATURE_COLUMNS,

    "Market Only": market_features
}

results = []

for name, columns in feature_groups.items():

    model = Pipeline([
        ("scaler", StandardScaler()),

        ("classifier", LogisticRegression(
            max_iter=1000,
            random_state=42
        ))
    ])

    X_train = train[columns]
    y_train = train["target"]

    X_val = validation[columns]
    y_val = validation["target"]

    model.fit(X_train, y_train)

    predictions = model.predict(X_val)

    probabilities = model.predict_proba(X_val)[:, 1]

    results.append({
        "configuration": name,
        "features": len(columns),
        "accuracy": accuracy_score(
            y_val, predictions
        ),
        "roc_auc": roc_auc_score(
            y_val, probabilities
        )
    })


comparison = pd.DataFrame(results)

comparison = comparison.sort_values(
    "roc_auc", ascending=False
)

print("\nFeature Ablation Results:")

print(
    comparison.round(4).to_string(index=False)
)