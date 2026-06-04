from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pandas as pd


DATA_DIR = Path("data")
SAMPLE_DIR = Path("sample_data")


def ensure_directory(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def read_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def write_json(path: Path, payload: Any) -> None:
    ensure_directory(path.parent)
    with path.open("w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)


def read_csv_with_fallback(file_or_path: Any) -> pd.DataFrame:
    encodings = ["utf-8", "utf-8-sig", "gbk", "gb18030", "latin1"]
    last_error: Exception | None = None
    for encoding in encodings:
        try:
            if hasattr(file_or_path, "seek"):
                file_or_path.seek(0)
                return pd.read_csv(file_or_path, encoding=encoding)
            return pd.read_csv(file_or_path, encoding=encoding)
        except Exception as exc:
            last_error = exc
    if last_error is not None:
        raise last_error
    raise ValueError("Unable to load CSV data.")
