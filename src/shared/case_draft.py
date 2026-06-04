from __future__ import annotations

import pandas as pd
import streamlit as st

from src.skills.rheology_analyzer import diagnose_rheology


def _first_line(items: list[str] | None) -> str:
    if not items:
        return ""
    for item in items:
        clean = str(item).strip()
        if clean:
            return clean
    return ""


def build_case_draft(lang: str, case_name: str = "") -> dict[str, str]:
    rheology_summary = st.session_state.get("rheology_summary", {})
    rheology_result = diagnose_rheology(rheology_summary, lang) if rheology_summary else {}
    material_name = st.session_state.material_profile.get("material_name", "")

    draft = {
        "target_description": "",
        "case_name": case_name.strip() or st.session_state.material_profile.get("case_name", "") or material_name,
        "material_components": st.session_state.material_profile.get("material_components", "") or material_name,
        "material_ratio": st.session_state.material_profile.get("material_ratio", ""),
        "preparation_method": st.session_state.material_profile.get("preparation_method", ""),
        "observation": "",
        "recommended_action": "",
        "detail_record": "",
    }

    material_bundle = st.session_state.get("material_result", {})
    label_result = st.session_state.get("label_matrix_result", {})
    needle_result = st.session_state.get("needle_extrusion_result", {})
    draft["target_description"] = material_bundle.get("target_text", "").strip()

    observation_parts = [
        _first_line(rheology_result.get("current_judgment", [])[1:2]),
        _first_line(needle_result.get("summary_lines", [])),
        _first_line(label_result.get("analysis_lines", [])),
    ]
    draft["observation"] = " | ".join(part for part in observation_parts if part)

    action_parts = [
        _first_line(rheology_result.get("next_step", [])),
        _first_line(needle_result.get("single_line_plan", [])),
        _first_line(label_result.get("next_step_lines", [])),
    ]
    draft["recommended_action"] = " | ".join(part for part in action_parts if part)

    detail_lines: list[str] = []
    if rheology_summary:
        detail_lines.append("【流变参数摘要】")
        if "viscosity_1s_pa_s" in rheology_summary:
            detail_lines.append(f"η(1 s^-1): {rheology_summary['viscosity_1s_pa_s']:.1f} Pa·s")
        if "n_index" in rheology_summary:
            detail_lines.append(f"n: {rheology_summary['n_index']:.3f}")
        if "g_prime_pa" in rheology_summary:
            detail_lines.append(f"G': {rheology_summary['g_prime_pa']:.1f} Pa")
        if "g_double_prime_pa" in rheology_summary:
            detail_lines.append(f'G": {rheology_summary["g_double_prime_pa"]:.1f} Pa')
        if "recovery_percent_end" in rheology_summary or "recovery_percent" in rheology_summary:
            recovery = rheology_summary.get("recovery_percent_end", rheology_summary.get("recovery_percent", 0))
            detail_lines.append(f"恢复率: {float(recovery):.1f}%")
        for line in rheology_result.get("current_judgment", [])[:2]:
            if line:
                detail_lines.append(f"- {line}")
        for line in rheology_result.get("next_step", [])[:2]:
            if line:
                detail_lines.append(f"- {line}")

    if needle_result:
        if detail_lines:
            detail_lines.append("")
        detail_lines.append("【针尖出丝初筛】")
        for line in needle_result.get("summary_lines", [])[:2]:
            if line:
                detail_lines.append(f"- {line}")
        for line in needle_result.get("single_line_plan", [])[:2]:
            if line:
                detail_lines.append(f"- {line}")

    if label_result:
        if detail_lines:
            detail_lines.append("")
        detail_lines.append("【单道标签窗口】")
        for line in label_result.get("analysis_lines", [])[:3]:
            if line:
                detail_lines.append(f"- {line}")
        for line in label_result.get("next_step_lines", [])[:2]:
            if line:
                detail_lines.append(f"- {line}")

    draft["detail_record"] = "\n".join(detail_lines).strip()
    return draft


def open_case_draft(lang: str, case_name: str = "") -> None:
    st.session_state.home_entry = "save_case"
    st.session_state.pending_case_draft = build_case_draft(lang, case_name=case_name)


def _merge_text(existing: str, new_value: str) -> str:
    left = str(existing or "").strip()
    right = str(new_value or "").strip()
    if not left:
        return right
    if not right or right == left or right in left:
        return left
    if left in right:
        return right
    return f"{left}\n\n{right}"


def save_case_draft_to_library(lang: str, case_name: str = "") -> str:
    from src.shared.session import persist_experiment_cases

    draft = build_case_draft(lang, case_name=case_name)
    resolved_name = (
        draft.get("case_name", "").strip()
        or st.session_state.material_profile.get("case_name", "").strip()
        or st.session_state.material_profile.get("material_name", "").strip()
        or "未命名实验案例"
    )
    draft["case_name"] = resolved_name

    df = st.session_state.experiment_cases_df.copy()
    if "case_name" not in df.columns:
        df["case_name"] = ""

    match_mask = df["case_name"].astype(str).str.strip() == resolved_name
    if match_mask.any():
        idx = df[match_mask].index[-1]
        for column in [
            "target_description",
            "material_components",
            "material_ratio",
            "preparation_method",
        ]:
            new_value = str(draft.get(column, "") or "").strip()
            if new_value:
                df.at[idx, column] = new_value

        for column in ["observation", "recommended_action", "detail_record"]:
            df.at[idx, column] = _merge_text(df.at[idx, column] if column in df.columns else "", draft.get(column, ""))

        df.at[idx, "record_source"] = "user"
    else:
        new_row = pd.DataFrame(
            [
                {
                    "case_name": resolved_name,
                    "target_description": draft.get("target_description", ""),
                    "material_components": draft.get("material_components", ""),
                    "material_ratio": draft.get("material_ratio", ""),
                    "preparation_method": draft.get("preparation_method", ""),
                    "observation": draft.get("observation", ""),
                    "label_summary": draft.get("observation", ""),
                    "recommended_action": draft.get("recommended_action", ""),
                    "detail_record": draft.get("detail_record", ""),
                    "pressure_kpa": "",
                    "speed_mm_s": "",
                    "record_source": "user",
                }
            ]
        )
        df = pd.concat([df, new_row], ignore_index=True)

    st.session_state.experiment_cases_df = df
    st.session_state.pending_case_draft = draft
    persist_experiment_cases()
    return resolved_name
