from __future__ import annotations

import re

import pandas as pd


def _split_terms(raw: str) -> list[str]:
    return [term.strip().lower() for term in re.split(r"[,;/|\n]+", raw or "") if term.strip()]


def retrieve_literature_cases(
    literature_df: pd.DataFrame,
    target_keywords: str,
    material_keywords: str,
    top_k: int = 5,
) -> pd.DataFrame:
    if literature_df.empty:
        return literature_df

    target_terms = _split_terms(target_keywords)
    material_terms = _split_terms(material_keywords)

    def score_row(row: pd.Series) -> int:
        haystack = " ".join(str(row[col]).lower() for col in literature_df.columns if col in row.index)
        target_score = sum(2 for term in target_terms if term in haystack)
        material_score = sum(3 for term in material_terms if term in haystack)
        return target_score + material_score

    scored = literature_df.copy()
    scored["match_score"] = scored.apply(score_row, axis=1)
    if target_terms or material_terms:
        scored = scored[scored["match_score"] > 0]
    return scored.sort_values(["match_score"], ascending=False).head(top_k).reset_index(drop=True)


def retrieve_experiment_cases(case_df: pd.DataFrame, target_keywords: str, material_keywords: str, top_k: int = 5) -> pd.DataFrame:
    return retrieve_literature_cases(case_df, target_keywords, material_keywords, top_k=top_k)
