from __future__ import annotations

import pandas as pd


def build_training_features(
    frame: pd.DataFrame,
    *,
    group_columns: tuple[str, ...] = ("crop", "district"),
    target_column: str = "modal_price",
    lag_days: tuple[int, ...] = (1, 3, 7, 14),
    rolling_windows: tuple[int, ...] = (3, 7, 14),
) -> pd.DataFrame:
    enriched = frame.copy()
    enriched["date"] = pd.to_datetime(enriched["date"])
    enriched = enriched.sort_values([*group_columns, "date"]).reset_index(drop=True)

    grouped = enriched.groupby(list(group_columns), sort=False)

    for lag in lag_days:
        enriched[f"{target_column}_lag_{lag}"] = grouped[target_column].shift(lag)

    for window in rolling_windows:
        rolling = grouped[target_column].rolling(window=window, min_periods=window)
        enriched[f"{target_column}_roll_mean_{window}"] = rolling.mean().reset_index(level=list(range(len(group_columns))), drop=True)
        enriched[f"{target_column}_roll_std_{window}"] = rolling.std().reset_index(level=list(range(len(group_columns))), drop=True)

    enriched["day_of_week"] = enriched["date"].dt.dayofweek
    enriched["week_of_year"] = enriched["date"].dt.isocalendar().week.astype(int)
    enriched["month"] = enriched["date"].dt.month
    enriched["quarter"] = enriched["date"].dt.quarter
    enriched["price_spread"] = enriched["max_price"] - enriched["min_price"]
    enriched["target_next_day"] = grouped[target_column].shift(-1)

    return enriched.dropna().reset_index(drop=True)
