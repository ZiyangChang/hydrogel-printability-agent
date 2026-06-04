from __future__ import annotations

from typing import Dict

import pandas as pd


def append_model_record(model_df: pd.DataFrame, record: Dict[str, object]) -> pd.DataFrame:
    return pd.concat([model_df, pd.DataFrame([record])], ignore_index=True)
