from __future__ import annotations

from typing import Dict, List

import pandas as pd


def retrieve_literature(literature_db: List[Dict[str, object]], filters: Dict[str, object]) -> pd.DataFrame:
    df = pd.DataFrame(literature_db)
    if df.empty:
        return df

    material_name = str(filters.get("material_name", "")).strip().lower()
    hydrogel_category = str(filters.get("hydrogel_category", "")).strip().lower()
    failure_mode = str(filters.get("failure_mode", "")).strip().lower()

    if material_name:
        df = df[df["material_name"].str.lower().str.contains(material_name, na=False)]
    if hydrogel_category:
        df = df[df["hydrogel_category"].str.lower().str.contains(hydrogel_category, na=False)]
    if failure_mode:
        df = df[df["failure_mode"].str.lower().str.contains(failure_mode, na=False)]
    return df.reset_index(drop=True)


def retrieve_similar_cases(case_df: pd.DataFrame, filters: Dict[str, object]) -> pd.DataFrame:
    df = case_df.copy()
    material_name = str(filters.get("material_name", "")).strip().lower()
    hydrogel_category = str(filters.get("hydrogel_category", "")).strip().lower()
    failure_mode = str(filters.get("failure_mode", "")).strip().lower()

    if material_name:
        df = df[df["material_name"].str.lower().str.contains(material_name, na=False)]
    if hydrogel_category:
        df = df[df["hydrogel_category"].str.lower().str.contains(hydrogel_category, na=False)]
    if failure_mode:
        df = df[df["failure_mode"].str.lower().str.contains(failure_mode, na=False)]
    return df.reset_index(drop=True)
