from __future__ import annotations

import shutil
from pathlib import Path

from src.shared.io import DATA_DIR, ensure_directory


def _copy_if_missing(source: Path, target: Path) -> None:
    if target.exists() or not source.exists():
        return
    ensure_directory(target.parent)
    shutil.copyfile(source, target)


def bootstrap_data_files() -> None:
    ensure_directory(DATA_DIR)

    bundled_dir = Path(__file__).resolve().parents[2] / "data"
    required_files = [
        "target_requirements_zh_en.json",
        "material_rules_zh_en.json",
        "literature_cases.csv",
        "experiment_cases.csv",
    ]
    for filename in required_files:
        _copy_if_missing(bundled_dir / filename, DATA_DIR / filename)
