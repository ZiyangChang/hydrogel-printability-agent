from __future__ import annotations

import re
from typing import Iterable


def normalize_column_name(column: str) -> str:
    text = str(column).strip().lower()
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = text.replace("剪切黏度", "viscosity")
    text = text.replace("复数剪切应变", "strain")
    text = text.replace("剪切速率", "shear rate")
    text = text.replace("g‘", "g'").replace("g’", "g'")
    text = text.replace("g“", 'g"').replace("g”", 'g"')
    text = text.replace("剪切模量", "modulus")
    text = text.replace("弹性部分", "elastic")
    text = text.replace("黏性部分", "viscous")
    text = re.sub(r"\s+", " ", text)
    return text


def find_first_matching_column(columns: Iterable[str], keywords: list[str]) -> str | None:
    for column in columns:
        normalized = normalize_column_name(column)
        if all(keyword.lower() in normalized for keyword in keywords):
            return str(column)
    return None


def find_best_column(columns: Iterable[str], alias_groups: list[list[str]]) -> str | None:
    column_list = list(columns)
    for keywords in alias_groups:
        match = find_first_matching_column(column_list, keywords)
        if match is not None:
            return match
    return None
