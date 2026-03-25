from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np

try:
    from .config import MLConfig
    from .data_loader import load_market_prices
except ImportError:  # pragma: no cover - script execution fallback
    from config import MLConfig
    from data_loader import load_market_prices

try:
    from tensorflow import keras
except Exception:  # pragma: no cover - optional dependency fallback
    keras = None


def _build_sequences(values: list[float], sequence_length: int = 14) -> tuple[np.ndarray, np.ndarray]:
    if len(values) <= sequence_length:
        raise ValueError("Not enough observations to build LSTM sequences")

    x_data: list[list[float]] = []
    y_data: list[float] = []
    for index in range(sequence_length, len(values)):
        x_data.append(values[index - sequence_length : index])
        y_data.append(values[index])
    x_array = np.asarray(x_data, dtype=np.float32).reshape((-1, sequence_length, 1))
    y_array = np.asarray(y_data, dtype=np.float32)
    return x_array, y_array


def train_lstm_pipeline(dataset_path: str | Path | None = None) -> dict[str, object]:
    if keras is None:
        raise RuntimeError("TensorFlow is not available. Install ml requirements before training the LSTM fallback.")

    config = MLConfig()
    input_path = Path(dataset_path) if dataset_path else config.raw_data_path
    frame = load_market_prices(input_path)
    frame = frame.sort_values(["crop", "district", "date"])
    values = frame["modal_price"].astype(float).tolist()
    x_train, y_train = _build_sequences(values)

    model = keras.Sequential(
        [
            keras.layers.Input(shape=(x_train.shape[1], 1)),
            keras.layers.LSTM(32, return_sequences=False),
            keras.layers.Dense(16, activation="relu"),
            keras.layers.Dense(1),
        ]
    )
    model.compile(optimizer="adam", loss="mse", metrics=["mae"])
    history = model.fit(x_train, y_train, epochs=10, batch_size=32, verbose=0, validation_split=0.2)

    model_path = config.artifacts_dir / config.lstm_model_name
    model.save(model_path)
    metadata = {
        "model_version": "lstm-fallback-v1",
        "sequence_length": int(x_train.shape[1]),
        "training_sequences": int(len(x_train)),
        "final_loss": float(history.history["loss"][-1]),
        "final_val_loss": float(history.history["val_loss"][-1]),
        "artifact_path": str(model_path),
    }
    return metadata


def main() -> None:
    parser = argparse.ArgumentParser(description="Train KrushiMitra LSTM fallback model")
    parser.add_argument("--dataset", default=None, help="Path to CSV or parquet price dataset")
    args = parser.parse_args()
    metadata = train_lstm_pipeline(args.dataset)
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
