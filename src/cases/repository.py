from __future__ import annotations

from typing import Dict

import pandas as pd


def append_case(case_df: pd.DataFrame, record: Dict[str, object]) -> pd.DataFrame:
    return pd.concat([case_df, pd.DataFrame([record])], ignore_index=True)
