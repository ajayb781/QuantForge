
from time import perf_counter
import pandas as pd
from sklearn.metrics import roc_auc_score, balanced_accuracy_score
from sklearn.model_selection import TimeSeriesSplit


def compare(data, features, trainers):
    # Freeze Day 11's original test boundary even if the database has grown.
    dev = data.loc[data.target_date.dt.strftime("%Y-%m-%d") < "2025-02-18"].copy()
    if dev.duplicated(["Symbol", "Date"]).any():
        raise ValueError("Duplicate symbol/date pairs")
    dates = dev.Date.drop_duplicates().sort_values().reset_index(drop=True)
    rows = []
    for fold, (past, future) in enumerate(TimeSeriesSplit(n_splits=5).split(dates), 1):
        start = dates.iloc[future[0]]
        train = dev[dev.Date.isin(dates.iloc[past]) & (dev.target_date < start)]
        val = dev[dev.Date.isin(dates.iloc[future])]
        assert train.target_date.max() < val.Date.min()
        if min(train.target.nunique(), val.target.nunique()) < 2:
            raise ValueError(f"Fold {fold} requires both classes")
        print(f"Fold {fold}: {start.date()} to {val.Date.max().date()} | "
              f"train={len(train)} validation={len(val)}")
        for name, fit in trainers.items():
            timer = perf_counter()
            model = fit(train)
            p = model.predict_proba(val[features])[:, 1]
            pred = p >= 0.5
            rows.append(dict(fold=fold, model=name,
                auc=roc_auc_score(val.target, p),
                balanced=balanced_accuracy_score(val.target, pred),
                accuracy=(pred == val.target).mean(),
                baseline=(val.target == train.target.mode().iloc[0]).mean(),
                up_rate=pred.mean(), actual_up=val.target.mean(),
                seconds=perf_counter()-timer))
    results = pd.DataFrame(rows)
    print(results.round(4).to_string(index=False))
    summary = results.groupby("model").agg(
        mean_auc=("auc","mean"), worst_auc=("auc","min"),
        auc_std=("auc","std"), balanced=("balanced","mean"),
        mean_seconds=("seconds","mean"))
    print(summary.sort_values("mean_auc", ascending=False).round(4))
    return results


def main():
    from catboost import CatBoostClassifier
    from src.ingestion.bulk_sync import TRAINING_STOCKS
    from src.ml.dataset import generate_multi_stock_dataset
    from src.ml.features import FEATURE_COLUMNS
    from src.ml.trainer import (train_logistic_regression, train_random_forest,
                                train_xgboost)

    def cat(train):
        return CatBoostClassifier(iterations=250, depth=4, learning_rate=0.03,
            l2_leaf_reg=10, random_seed=42, verbose=False,
            allow_writing_files=False).fit(train[FEATURE_COLUMNS], train.target)

    data = generate_multi_stock_dataset(TRAINING_STOCKS.keys(), horizon=5)
    missing = set(TRAINING_STOCKS) - set(data.Symbol.unique())
    if missing:
        raise ValueError(f"Missing training stocks: {missing}")
    compare(data, FEATURE_COLUMNS, {"Logistic": train_logistic_regression,
        "Forest": train_random_forest, "XGBoost": train_xgboost, "CatBoost": cat})


if __name__ == "__main__":
    main()
