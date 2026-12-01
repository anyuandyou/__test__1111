"""機器學習資料前處理、模型訓練、評估與預測管線。"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

MODEL_NAMES: tuple[str, ...] = (
    "線性迴歸",
    "Ridge 迴歸",
    "隨機森林迴歸",
    "梯度提升迴歸",
)


@dataclass
class TrainingResult:
    """封裝模型訓練後的評估指標、圖表資料與預測管線。"""

    model_name: str
    pipeline: Pipeline
    feature_columns: list[str]
    numeric_columns: list[str]
    categorical_columns: list[str]
    target_column: str
    r2: float
    rmse: float
    mae: float
    train_count: int
    test_count: int
    predictions_df: pd.DataFrame
    importance_df: pd.DataFrame


def _create_estimator(model_name: str):
    """依模型名稱建立對應的 scikit-learn 迴歸估計器。"""
    if model_name == "線性迴歸":
        return LinearRegression()
    if model_name == "Ridge 迴歸":
        return Ridge(alpha=1.0)
    if model_name == "隨機森林迴歸":
        return RandomForestRegressor(n_estimators=200, random_state=42, n_jobs=-1)
    if model_name == "梯度提升迴歸":
        return GradientBoostingRegressor(random_state=42)
    raise ValueError(f"不支援的模型名稱：{model_name}")


def split_feature_types(
    df: pd.DataFrame, feature_columns: list[str]
) -> tuple[list[str], list[str]]:
    """將選定的特徵欄位區分為數值型與類別型。"""
    numeric_cols: list[str] = []
    categorical_cols: list[str] = []
    for col in feature_columns:
        if pd.api.types.is_numeric_dtype(df[col]):
            numeric_cols.append(col)
        else:
            categorical_cols.append(col)
    return numeric_cols, categorical_cols


def _compute_feature_importance(
    pipeline: Pipeline,
    numeric_cols: list[str],
    categorical_cols: list[str],
) -> pd.DataFrame:
    """萃取並彙整各原始特徵的重要性分數。"""
    preprocessor: ColumnTransformer = pipeline.named_steps["preprocessor"]
    estimator = pipeline.named_steps["model"]

    if hasattr(estimator, "coef_"):
        raw_scores = np.abs(np.asarray(estimator.coef_, dtype=float)).ravel()
    elif hasattr(estimator, "feature_importances_"):
        raw_scores = np.asarray(estimator.feature_importances_, dtype=float).ravel()
    else:
        raw_scores = np.zeros(len(numeric_cols) + len(categorical_cols), dtype=float)

    grouped_scores: dict[str, float] = {}
    idx = 0

    for col in numeric_cols:
        grouped_scores[col] = float(raw_scores[idx]) if idx < len(raw_scores) else 0.0
        idx += 1

    if categorical_cols:
        cat_pipeline: Pipeline = preprocessor.named_transformers_["cat"]
        encoder: OneHotEncoder = cat_pipeline.named_steps["encoder"]
        for col, cats in zip(categorical_cols, encoder.categories_):
            n_cats = len(cats)
            end_idx = min(idx + n_cats, len(raw_scores))
            grouped_scores[col] = float(np.sum(raw_scores[idx:end_idx]))
            idx = end_idx

    total = sum(grouped_scores.values())
    rows = [
        {
            "特徵": feat,
            "重要性": (score / total * 100.0) if total > 0 else 0.0,
        }
        for feat, score in grouped_scores.items()
    ]
    importance_df = pd.DataFrame(rows).sort_values("重要性", ascending=False).reset_index(drop=True)
    return importance_df


def train_and_evaluate(
    df: pd.DataFrame,
    target_column: str,
    feature_columns: list[str],
    model_name: str,
    test_size: float = 0.2,
    random_state: int = 42,
) -> TrainingResult:
    """執行資料切分、前處理、模型訓練與測試集評估。"""
    if not feature_columns:
        raise ValueError("請至少選擇一個特徵欄位。")
    if target_column in feature_columns:
        raise ValueError("目標欄位不可同時作為特徵欄位。")

    clean_df = df.dropna(subset=[target_column]).copy()
    X = clean_df[feature_columns]
    y = pd.to_numeric(clean_df[target_column], errors="coerce")
    valid_mask = y.notna()
    X = X.loc[valid_mask]
    y = y.loc[valid_mask]

    if len(X) < 10:
        raise ValueError("有效資料筆數過少，無法進行訓練與測試切分。")

    numeric_cols, categorical_cols = split_feature_types(clean_df, feature_columns)

    transformers = []
    if numeric_cols:
        num_transformer = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="median")),
                ("scaler", StandardScaler()),
            ]
        )
        transformers.append(("num", num_transformer, numeric_cols))

    if categorical_cols:
        cat_transformer = Pipeline(
            steps=[
                ("imputer", SimpleImputer(strategy="most_frequent")),
                ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
            ]
        )
        transformers.append(("cat", cat_transformer, categorical_cols))

    preprocessor = ColumnTransformer(transformers=transformers)
    pipeline = Pipeline(
        steps=[
            ("preprocessor", preprocessor),
            ("model", _create_estimator(model_name)),
        ]
    )

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=test_size, random_state=random_state
    )

    pipeline.fit(X_train, y_train)
    y_pred = pipeline.predict(X_test)

    r2 = float(r2_score(y_test, y_pred))
    rmse = float(np.sqrt(mean_squared_error(y_test, y_pred)))
    mae = float(mean_absolute_error(y_test, y_pred))

    y_test_arr = np.asarray(y_test, dtype=float)
    y_pred_arr = np.asarray(y_pred, dtype=float)

    predictions_df = pd.DataFrame(
        {
            "實際值": y_test_arr,
            "預測值": y_pred_arr,
            "殘差": y_test_arr - y_pred_arr,
        }
    )

    importance_df = _compute_feature_importance(pipeline, numeric_cols, categorical_cols)

    return TrainingResult(
        model_name=model_name,
        pipeline=pipeline,
        feature_columns=list(feature_columns),
        numeric_columns=numeric_cols,
        categorical_columns=categorical_cols,
        target_column=target_column,
        r2=r2,
        rmse=rmse,
        mae=mae,
        train_count=len(X_train),
        test_count=len(X_test),
        predictions_df=predictions_df,
        importance_df=importance_df,
    )


def predict_single(result: TrainingResult, input_values: dict[str, float | str]) -> float:
    """使用已訓練的管線進行單筆預測。"""
    row = {col: [input_values[col]] for col in result.feature_columns}
    input_df = pd.DataFrame(row)
    pred = result.pipeline.predict(input_df)
    return float(pred[0])
