from __future__ import annotations

from pathlib import Path

import pandas as pd


REQUIRED_COLUMNS = {
    "date",
    "state",
    "district",
    "mandi_name",
    "crop",
    "min_price",
    "max_price",
    "modal_price",
}


def load_market_prices(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Market price dataset not found: {path}")

    if path.suffix.lower() == ".parquet":
        frame = pd.read_parquet(path)
    else:
        frame = pd.read_csv(path)

    frame.columns = [column.strip().lower() for column in frame.columns]
    missing = REQUIRED_COLUMNS.difference(frame.columns)
    if missing:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing)}")

    frame["date"] = pd.to_datetime(frame["date"]).dt.date
    numeric_columns = ["min_price", "max_price", "modal_price", "arrival_qty"]
    for column in numeric_columns:
        if column in frame.columns:
            frame[column] = pd.to_numeric(frame[column], errors="coerce")

    frame = frame.dropna(subset=["date", "crop", "district", "modal_price"])
    frame["crop"] = frame["crop"].astype(str).str.strip()
    frame["district"] = frame["district"].astype(str).str.strip()
    frame["state"] = frame["state"].astype(str).str.strip()
    frame = frame.sort_values(["crop", "district", "date", "mandi_name"]).reset_index(drop=True)
    return frame
