from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path


@dataclass(slots=True)
class MLConfig:
    project_root: Path = field(default_factory=lambda: Path(__file__).resolve().parents[2])
    raw_data_path: Path = field(init=False)
    processed_data_path: Path = field(init=False)
    artifacts_dir: Path = field(init=False)
    target_column: str = "modal_price"
    date_column: str = "date"
    group_columns: tuple[str, str] = ("crop", "district")
    lag_days: tuple[int, ...] = (1, 3, 7, 14)
    rolling_windows: tuple[int, ...] = (3, 7, 14)
    xgb_model_name: str = "xgb_price_model.joblib"
    lstm_model_name: str = "lstm_fallback.keras"
    metadata_name: str = "model_metadata.json"

    def __post_init__(self) -> None:
        self.raw_data_path = self.project_root / "ml" / "data" / "raw" / "market_prices.csv"
        self.processed_data_path = self.project_root / "ml" / "data" / "processed" / "market_features.parquet"
        self.artifacts_dir = self.project_root / "ml" / "artifacts"
        self.artifacts_dir.mkdir(parents=True, exist_ok=True)
