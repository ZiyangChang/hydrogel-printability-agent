import pandas as pd
import streamlit as st

from src.i18n import t
from src.shared.case_draft import save_case_draft_to_library
from src.shared.session import persist_experiment_cases
from src.shared.ui import apply_page_config, initialize_app_state, inject_base_styles, render_sidebar, render_top_nav


apply_page_config("Case Library")
initialize_app_state()
inject_base_styles()
render_sidebar("case_library")
render_top_nav()

lang = st.session_state.lang
draft = st.session_state.get("pending_case_draft", {})


def _clean(text) -> str:
    if pd.isna(text):
        return ""
    clean = str(text or "").strip()
    if clean.lower() in {"nan", "none"}:
        return ""
    return clean


def _prepare_case_df(df: pd.DataFrame) -> pd.DataFrame:
    prepared = df.copy()
    text_columns = [
        "case_name",
        "target_description",
        "material_components",
        "material_ratio",
        "preparation_method",
        "observation",
        "label_summary",
        "recommended_action",
        "detail_record",
        "record_source",
    ]
    for column in text_columns:
        if column not in prepared.columns:
            prepared[column] = ""
        prepared[column] = prepared[column].apply(_clean).astype("object")
    return prepared


st.title(t(lang, "case_page.title"))
st.caption(t(lang, "case_page.caption"))

if st.session_state.get("home_entry") == "save_case":
    st.info("这里用于沉淀个人实验案例，建议优先保存流变、针尖出丝和单道打印的关键结论。" if lang == "zh" else "Use this page to save personal experiment cases, especially the key conclusions from rheology, needle extrusion, and single-line printing.")
    st.session_state.home_entry = ""

if draft:
    st.info("系统已生成案例草稿。你可以一键保存，也可以先修改后再保存。" if lang == "zh" else "A case draft has been generated. You can save it directly or edit it first.")

all_cases_df = st.session_state.experiment_cases_df.copy()
all_cases_df = _prepare_case_df(all_cases_df)
if "record_source" in all_cases_df.columns:
    all_cases_df = all_cases_df[all_cases_df["record_source"].astype(str).str.strip().ne("seed")].copy()
if "case_name" not in all_cases_df.columns:
    all_cases_df["case_name"] = ""

st.markdown("#### 个人实验案例库" if lang == "zh" else "#### Personal experiment case library")
st.caption(
    f"当前共有 {len(all_cases_df)} 条实验案例记录。" if lang == "zh" else f"There are currently {len(all_cases_df)} experiment case records."
)

display_columns = [
    column
    for column in [
        "case_name",
        "target_description",
        "material_components",
        "material_ratio",
        "observation",
        "recommended_action",
    ]
    if column in all_cases_df.columns
]

if all_cases_df.empty:
    st.info("目前还没有保存的个人实验案例。" if lang == "zh" else "There are no saved personal experiment cases yet.")
else:
    st.dataframe(all_cases_df[display_columns], width="stretch", hide_index=True)

    case_options = all_cases_df["case_name"].astype(str).tolist()
    manage_left, manage_right = st.columns(2)

    with manage_left:
        delete_case_name = st.selectbox("选择要删除的案例" if lang == "zh" else "Select case to delete", case_options, key="delete_case_name")
        if st.button("删除该案例" if lang == "zh" else "Delete this case", type="secondary", key="delete_case_button"):
            source_df = _prepare_case_df(st.session_state.experiment_cases_df.copy())
            source_df = source_df[source_df["case_name"].astype(str).str.strip() != delete_case_name].copy()
            st.session_state.experiment_cases_df = source_df
            persist_experiment_cases()
            st.success(f"已删除：{delete_case_name}" if lang == "zh" else f"Deleted: {delete_case_name}")
            st.rerun()

    with manage_right:
        rename_case_name = st.selectbox("选择要重命名的案例" if lang == "zh" else "Select case to rename", case_options, key="rename_case_name")
        new_case_name = st.text_input("新的案例命名" if lang == "zh" else "New case name", value=rename_case_name, key="new_case_name")
        if st.button("重命名并合并同名案例" if lang == "zh" else "Rename and merge same-name cases", type="secondary", key="rename_case_button"):
            source_df = _prepare_case_df(st.session_state.experiment_cases_df.copy())
            source_df.loc[source_df["case_name"].astype(str).str.strip() == rename_case_name, "case_name"] = new_case_name.strip()
            st.session_state.experiment_cases_df = source_df
            persist_experiment_cases()
            st.success(f"已重命名：{rename_case_name} → {new_case_name}" if lang == "zh" else f"Renamed: {rename_case_name} -> {new_case_name}")
            st.rerun()

    st.markdown("##### 编辑已有案例" if lang == "zh" else "##### Edit existing case")
    edit_case_name = st.selectbox("选择要编辑的案例" if lang == "zh" else "Select case to edit", case_options, key="edit_case_name")
    edit_row = all_cases_df[all_cases_df["case_name"].astype(str) == edit_case_name].iloc[-1].to_dict()
    with st.form("edit_case_form"):
        edited_case_name = st.text_input("案例命名" if lang == "zh" else "Case name", value=_clean(edit_row.get("case_name", "")))
        edited_target = st.text_input(t(lang, "case_page.target_desc"), value=_clean(edit_row.get("target_description", "")))
        edited_components = st.text_input(t(lang, "case_page.material_components"), value=_clean(edit_row.get("material_components", "")))
        edited_ratio = st.text_input(t(lang, "case_page.material_ratio"), value=_clean(edit_row.get("material_ratio", "")))
        edited_prep = st.text_area(t(lang, "case_page.preparation_method"), value=_clean(edit_row.get("preparation_method", "")), height=90)
        edited_observation = st.text_area(t(lang, "case_page.observation"), value=_clean(edit_row.get("observation", "")), height=90)
        edited_action = st.text_area(t(lang, "case_page.recommended_action"), value=_clean(edit_row.get("recommended_action", "")), height=90)
        edited_detail = st.text_area(t(lang, "case_page.detail_record"), value=_clean(edit_row.get("detail_record", "")), height=180)
        edit_submitted = st.form_submit_button("更新该案例" if lang == "zh" else "Update this case", type="primary")

    if edit_submitted:
        source_df = _prepare_case_df(st.session_state.experiment_cases_df.copy())
        mask = source_df["case_name"].astype(str).str.strip() == edit_case_name
        if mask.any():
            idx = source_df[mask].index[-1]
            source_df.at[idx, "case_name"] = _clean(edited_case_name)
            source_df.at[idx, "target_description"] = _clean(edited_target)
            source_df.at[idx, "material_components"] = _clean(edited_components)
            source_df.at[idx, "material_ratio"] = _clean(edited_ratio)
            source_df.at[idx, "preparation_method"] = _clean(edited_prep)
            source_df.at[idx, "observation"] = _clean(edited_observation)
            source_df.at[idx, "label_summary"] = _clean(edited_observation)
            source_df.at[idx, "recommended_action"] = _clean(edited_action)
            source_df.at[idx, "detail_record"] = _clean(edited_detail)
            st.session_state.experiment_cases_df = source_df
            persist_experiment_cases()
            st.success(f"已更新：{edited_case_name}" if lang == "zh" else f"Updated: {edited_case_name}")
            st.rerun()

    if "detail_record" in all_cases_df.columns:
        st.markdown("##### 详细实验记录" if lang == "zh" else "##### Detailed experiment records")
        for _, row in all_cases_df.iterrows():
            case_title = _clean(row.get("case_name", "")) or ("未命名案例" if lang == "zh" else "Untitled case")
            detail_text = _clean(row.get("detail_record", ""))
            if detail_text:
                with st.expander(f"{case_title} · {'查看详细记录' if lang == 'zh' else 'View detailed record'}"):
                    st.code(detail_text, language="text")

default_case_name = _clean(draft.get("case_name", "") if draft else "") or _clean(st.session_state.material_profile.get("case_name", "")) or _clean(st.session_state.material_profile.get("material_name", ""))
default_target = _clean(draft.get("target_description", "") if draft else "")
default_components = _clean(draft.get("material_components", "") if draft else "")
default_ratio = _clean(draft.get("material_ratio", "") if draft else "")
default_prep = _clean(draft.get("preparation_method", "") if draft else "")
default_observation = _clean(draft.get("observation", "") if draft else "")
default_action = _clean(draft.get("recommended_action", "") if draft else "")
default_detail = _clean(draft.get("detail_record", "") if draft else "")

st.markdown("#### 保存或更新实验案例" if lang == "zh" else "#### Save or update experiment case")

if draft:
    quick_col1, quick_col2 = st.columns([0.45, 0.55])
    quick_case_name = quick_col1.text_input("案例命名（同名会自动合并）" if lang == "zh" else "Case name (same name merges automatically)", value=default_case_name, key="case_library_quick_name")
    if quick_col2.button("一键保存当前草稿" if lang == "zh" else "Save current draft", type="secondary", width="stretch", key="case_library_quick_save"):
        saved_name = save_case_draft_to_library(lang, case_name=quick_case_name)
        st.success(f"已保存：{saved_name}" if lang == "zh" else f"Saved: {saved_name}")
        st.rerun()

with st.form("save_case_form"):
    case_name = st.text_input("案例命名" if lang == "zh" else "Case name", value=default_case_name)
    target_desc = st.text_input(t(lang, "case_page.target_desc"), value=default_target)
    material_components = st.text_input(t(lang, "case_page.material_components"), value=default_components)
    material_ratio = st.text_input(t(lang, "case_page.material_ratio"), value=default_ratio)
    preparation_method = st.text_area(t(lang, "case_page.preparation_method"), value=default_prep, height=90)
    observation = st.text_area(t(lang, "case_page.observation"), value=default_observation, height=90)
    action = st.text_area(t(lang, "case_page.recommended_action"), value=default_action, height=90)
    detail_record = st.text_area(t(lang, "case_page.detail_record"), value=default_detail, height=180)
    submitted = st.form_submit_button("保存到个人实验案例库" if lang == "zh" else "Save to personal experiment case library", type="primary")

if submitted:
    st.session_state.pending_case_draft = {
        "case_name": case_name,
        "target_description": target_desc,
        "material_components": material_components,
        "material_ratio": material_ratio,
        "preparation_method": preparation_method,
        "observation": observation,
        "recommended_action": action,
        "detail_record": detail_record,
    }
    saved_name = save_case_draft_to_library(lang, case_name=case_name)
    st.session_state.pending_case_draft = {}
    st.success(f"已保存：{saved_name}" if lang == "zh" else f"Saved: {saved_name}")
    st.rerun()
