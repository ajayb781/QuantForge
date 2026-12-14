import pandas as pd

from src.ingestion.bulk_sync import TRAINING_STOCKS

from src.ml.dataset import (
    generate_multi_stock_dataset,
    split_multi_stock_dataset
)

from src.ml.trainer import (
    train_logistic_regression,
    train_random_forest,
    train_xgboost
)

from src.ml.evaluater import evaluate_model


dataset = generate_multi_stock_dataset(
    TRAINING_STOCKS.keys(),
    horizon=5
)

print("\nTotal samples:", len(dataset))
print("Total stocks:", dataset["Symbol"].nunique())

train, validation, test = split_multi_stock_dataset(
    dataset
)

print("\nTraining samples:", len(train))
print("Validation samples:", len(validation))
print("Testing samples:", len(test))

assert train["target_date"].max() < validation["Date"].min()

assert validation["target_date"].max() < test["Date"].min()

print("\nData leakage boundary checks passed!")

majority_class = train["target"].mode().iloc[0]

baseline = (
    validation["target"] == majority_class
).mean()

print(f"\nBaseline accuracy: {baseline * 100:.2f}%")

models = {
    "Logistic Regression": train_logistic_regression(train),
    "Random Forest": train_random_forest(train),
    "XGBoost": train_xgboost(train)
}

results = []

for name, model in models.items():

    metrics = evaluate_model(model, validation)

    results.append({
        "model": name,
        **metrics
    })

    print(f"\n{name}")
    print("Confusion Matrix:")
    print(metrics["confusion_matrix"])

comparison = pd.DataFrame(results)

print("\nMulti-stock Model Comparison:")

print(
    comparison.drop(columns=["confusion_matrix"])
    .round(4)
    .to_string(index=False)
)

print("\nOverfitting Analysis:")

for name, model in models.items():

    train_metrics = evaluate_model(model, train)

    val_metrics = evaluate_model(model, validation)

    train_acc = train_metrics["accuracy"]
    val_acc = val_metrics["accuracy"]

    print(f"\n{name}")

    print(f"Training accuracy: {train_acc:.4f}")
    print(f"Validation accuracy: {val_acc:.4f}")

    print(f"Accuracy gap: {train_acc - val_acc:.4f}")

    print(f"Training ROC-AUC: {train_metrics['roc_auc']:.4f}")
    print(f"Validation ROC-AUC: {val_metrics['roc_auc']:.4f}")


print("\nTraining target distribution:")
print(train["target"].value_counts(normalize=True))

print("\nValidation target distribution:")
print(validation["target"].value_counts(normalize=True))