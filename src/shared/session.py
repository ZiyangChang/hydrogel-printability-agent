from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from src.shared.bootstrap import bootstrap_data_files
from src.shared.io import DATA_DIR, read_csv_with_fallback, read_json


DEFAULT_PROFILE = {
    "material_name": "Alginate/Gelatin",
    "case_name": "",
    "material_components": "",
    "material_ratio": "",
    "preparation_method": "",
    "hydrogel_category": "",
    "formulation": "3 wt% sodium alginate + 7 wt% gelatin in water",
    "composition": "alginate / gelatin / water",
    "concentration": "10 wt% total solids",
    "crosslinking": "CaCl2 post-crosslinking",
    "storage_condition": "4 C for 12 h before printing",
}


def _load_csv(path: Path) -> pd.DataFrame:
    if not path.exists():
        return pd.DataFrame()
    return read_csv_with_fallback(path)


def initialize_state() -> None:
    bootstrap_data_files()

    if "lang" not in st.session_state:
        st.session_state.lang = "zh"
    if "material_profile" not in st.session_state:
        st.session_state.material_profile = DEFAULT_PROFILE.copy()
    if "rheology_summary" not in st.session_state:
        st.session_state.rheology_summary = {}
    if "rheology_sources" not in st.session_state:
        st.session_state.rheology_sources = {}
    if "target_result" not in st.session_state:
        st.session_state.target_result = {}
    if "target_input_text" not in st.session_state:
        st.session_state.target_input_text = ""
    if "material_result" not in st.session_state:
        st.session_state.material_result = {}
    if "pending_case_draft" not in st.session_state:
        st.session_state.pending_case_draft = {}
    if "label_matrix_result" not in st.session_state:
        st.session_state.label_matrix_result = {}
    if "needle_extrusion_result" not in st.session_state:
        st.session_state.needle_extrusion_result = {}
    if "planner_result" not in st.session_state:
        st.session_state.planner_result = {}
    if "target_requirements" not in st.session_state:
        st.session_state.target_requirements = read_json(DATA_DIR / "target_requirements_zh_en.json")
    if "material_rules" not in st.session_state:
        st.session_state.material_rules = read_json(DATA_DIR / "material_rules_zh_en.json")
    if "literature_cases_df" not in st.session_state:
        st.session_state.literature_cases_df = _load_csv(DATA_DIR / "literature_cases.csv")
    if "experiment_cases_df" not in st.session_state:
        st.session_state.experiment_cases_df = _load_csv(DATA_DIR / "experiment_cases.csv")


def persist_experiment_cases() -> None:
    st.session_state.experiment_cases_df.to_csv(DATA_DIR / "experiment_cases.csv", index=False)
