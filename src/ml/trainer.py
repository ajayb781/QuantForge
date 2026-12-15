from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import Pipeline
from xgboost import XGBClassifier
from src.ml.features import FEATURE_COLUMNS
from sklearn.ensemble import RandomForestClassifier, ExtraTreesClassifier

def train_logistic_regression(train):

    X_train = train[FEATURE_COLUMNS]
    y_train = train["target"]

    model = Pipeline([
        ("scaler", StandardScaler()),

        ("classifier", LogisticRegression(
            max_iter=1000,
            random_state=42
        ))
    ])

    model.fit(X_train, y_train)

    return model


def train_random_forest(train):

    X_train = train[FEATURE_COLUMNS]
    y_train = train["target"]

    model = RandomForestClassifier(
        n_estimators=200,
        max_depth=5,
        min_samples_split=10,
        min_samples_leaf=5,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    return model    

def train_xgboost(train):

    X_train = train[FEATURE_COLUMNS]
    y_train = train["target"]

    model = XGBClassifier(
        n_estimators=100,
        max_depth=3,
        learning_rate=0.03,
        subsample=0.8,
        colsample_bytree=0.8,
        reg_alpha=0.1,
        reg_lambda=2.0,
        objective="binary:logistic",
        eval_metric="logloss",
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    return model

def train_extra_trees(train):

    X_train = train[FEATURE_COLUMNS]
    y_train = train["target"]

    model = ExtraTreesClassifier(
        n_estimators=200,
        max_depth=6,
        min_samples_leaf=30,
        random_state=42,
        n_jobs=-1
    )

    model.fit(X_train, y_train)

    return model