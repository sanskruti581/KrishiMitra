from __future__ import annotations

import argparse
import json
from pathlib import Path

import joblib
from sklearn.ensemble import HistGradientBoostingRegressor

try:
    from .config import MLConfig
    from .data_loader import load_market_prices
    from .evaluate import regression_metrics
    from .features import build_training_features
except ImportError:  # pragma: no cover - script execution fallback
    from config import MLConfig
    from data_loader import load_market_prices
    from evaluate import regression_metrics
    from features import build_training_features

try:
    from xgboost import XGBRegressor
except Exception:  # pragma: no cover - optional dependency fallback
    XGBRegressor = None


def train_xgb_pipeline(dataset_path: str | Path | None = None) -> dict[str, object]:
    config = MLConfig()
    input_path = Path(dataset_path) if dataset_path else config.raw_data_path
    frame = load_market_prices(input_path)
    features = build_training_features(
        frame,
        group_columns=config.group_columns,
        target_column=config.target_column,
        lag_days=config.lag_days,
        rolling_windows=config.rolling_windows,
    )

    feature_columns = [
        column
        for column in features.columns
        if column not in {"date", "mandi_name", "target_next_day", *config.group_columns}
    ]
    encoded = features.copy()
    encoded["crop_code"] = encoded["crop"].astype("category").cat.codes
    encoded["district_code"] = encoded["district"].astype("category").cat.codes
    feature_columns.extend(["crop_code", "district_code"])

    split_index = max(int(len(encoded) * 0.8), 1)
    train_frame = encoded.iloc[:split_index]
    valid_frame = encoded.iloc[split_index:] if split_index < len(encoded) else encoded.iloc[-min(len(encoded), 50):]

    x_train = train_frame[feature_columns]
    y_train = train_frame["target_next_day"]
    x_valid = valid_frame[feature_columns]
    y_valid = valid_frame["target_next_day"]

    if XGBRegressor is not None:
        model = XGBRegressor(
            n_estimators=250,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            objective="reg:squarederror",
            random_state=42,
        )
    else:
        model = HistGradientBoostingRegressor(random_state=42)

    model.fit(x_train, y_train)
    predictions = model.predict(x_valid)
    metrics = regression_metrics(y_valid, predictions)

    model_path = config.artifacts_dir / config.xgb_model_name
    joblib.dump({"model": model, "feature_columns": feature_columns}, model_path)

    metadata = {
        "model_version": "xgb-v1",
        "framework": "xgboost" if XGBRegressor is not None else "sklearn-hgb",
        "training_rows": int(len(train_frame)),
        "validation_rows": int(len(valid_frame)),
        "feature_count": len(feature_columns),
        "metrics": metrics,
        "artifact_path": str(model_path),
    }
    metadata_path = config.artifacts_dir / config.metadata_name
    metadata_path.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Train KrushiMitra XGBoost price model")
    parser.add_argument("--dataset", default=None, help="Path to CSV or parquet price dataset")
    args = parser.parse_args()
    metadata = train_xgb_pipeline(args.dataset)
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
