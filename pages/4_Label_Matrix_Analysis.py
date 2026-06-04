from __future__ import annotations

from io import BytesIO
from pathlib import Path
import zipfile

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from src.i18n import t
from src.skills.label_matrix_analyzer import analyze_label_matrix
from src.skills.needle_extrusion_analyzer import analyze_needle_extrusion
from src.shared.case_draft import open_case_draft, save_case_draft_to_library
from src.shared.ui import apply_page_config, initialize_app_state, inject_base_styles, render_sidebar, render_top_nav


apply_page_config("Printing Experiment Analysis")
initialize_app_state()
inject_base_styles()
render_sidebar("label_matrix")
render_top_nav()

lang = st.session_state.lang
query_params = st.query_params
demo_mode = query_params.get("demo", "0") == "1"
demo_stage = query_params.get("demo_stage", "edit")
PRINTING_SAMPLE_ROOT = Path("sample_data/white_silicone_2026-04-20/printing_experiment")
P2_VALIDATION_PATH = Path(
    "sample_data/white_silicone_2026-04-20/printing_experiment/single_line/white_silicone_026mm_nozzle_single_line.csv"
)
NEEDLE_VALIDATION_PATH = Path(
    "sample_data/white_silicone_2026-04-20/printing_experiment/needle_extrusion/white_silicone_needle_extrusion.csv"
)

LABEL_COLORS = {
    "0": "#f7d8d8",
    "1": "#f6c8a3",
    "2": "#fff1cc",
    "3": "#e6dcff",
    "": "#ffffff",
}


def _render_copyable_query(query: str, button_text: str, copied_text: str, key: str) -> None:
    safe_query = query.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    safe_button = button_text.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    safe_copied = copied_text.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    components.html(
        f"""
        <div style="display:flex; gap:8px; align-items:flex-start; margin-bottom:10px;">
            <pre style="flex:1; margin:0; padding:12px 14px; background:#f8fafc; border:1px solid rgba(0,0,0,0.08); border-radius:12px; white-space:pre-wrap; word-break:break-word; font-size:14px;">{safe_query}</pre>
            <button id="{key}" style="border:1px solid rgba(0,0,0,0.12); border-radius:10px; padding:10px 14px; background:#ffffff; cursor:pointer; font-size:14px;">{safe_button}</button>
        </div>
        <script>
        const btn = document.getElementById("{key}");
        if (btn) {{
          btn.addEventListener("click", async () => {{
            await navigator.clipboard.writeText(`{safe_query}`);
            const oldText = btn.innerText;
            btn.innerText = "{safe_copied}";
            setTimeout(() => btn.innerText = oldText, 1400);
          }});
        }}
        </script>
        """,
        height=74,
    )


def _seed_records() -> pd.DataFrame:
    return pd.read_csv(P2_VALIDATION_PATH)


def _seed_needle_records() -> pd.DataFrame:
    return pd.read_csv(NEEDLE_VALIDATION_PATH)


def _read_uploaded_table(uploaded_file) -> pd.DataFrame:
    if uploaded_file is None:
        return _seed_records()
    if uploaded_file.name.lower().endswith(".xlsx"):
        return pd.read_excel(uploaded_file)
    return pd.read_csv(uploaded_file)


def _read_needle_table(uploaded_file) -> pd.DataFrame:
    if uploaded_file is None:
        return _seed_needle_records()
    if uploaded_file.name.lower().endswith(".xlsx"):
        return pd.read_excel(uploaded_file)
    return pd.read_csv(uploaded_file)


def _build_template_bytes() -> bytes:
    buffer = BytesIO()
    _seed_records().to_csv(buffer, index=False)
    return buffer.getvalue()


def _build_needle_template_bytes() -> bytes:
    buffer = BytesIO()
    _seed_needle_records().to_csv(buffer, index=False)
    return buffer.getvalue()


def _build_folder_zip(folder: Path) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in folder.rglob("*"):
            if file_path.is_file():
                archive.write(file_path, arcname=file_path.relative_to(folder))
    return buffer.getvalue()


def _style_label_matrix(display_df: pd.DataFrame):
    def cell_style(value: str) -> str:
        color = LABEL_COLORS.get(str(value), "#ffffff")
        return f"background-color: {color}; color: #111827; text-align: center; font-weight: 700;"

    return (
        display_df.style.map(cell_style)
        .set_properties(**{"text-align": "center"})
        .set_table_styles(
            [
                {"selector": "th", "props": [("text-align", "center"), ("font-weight", "700")]},
                {"selector": "td", "props": [("min-width", "54px"), ("height", "40px")]},
            ]
        )
    )


def _render_label_legend() -> None:
    legend_items = [
        ("0", LABEL_COLORS["0"], t(lang, "matrix_page.label_0")),
        ("1", LABEL_COLORS["1"], t(lang, "matrix_page.label_1")),
        ("2", LABEL_COLORS["2"], t(lang, "matrix_page.label_2")),
        ("3", LABEL_COLORS["3"], t(lang, "matrix_page.label_3")),
    ]
    cols = st.columns(4)
    for col, (label_value, color, description) in zip(cols, legend_items):
        col.markdown(
            f"""
            <div style="border:1px solid rgba(0,0,0,0.1); border-radius:14px; padding:12px; min-height:96px;">
                <div style="display:inline-block; min-width:28px; text-align:center; padding:4px 10px; border-radius:10px; background-color:{color}; font-weight:700;">{label_value}</div>
                <div style="margin-top:10px; font-size:0.92rem; line-height:1.5;">{description}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def _render_bullet_block(title: str, items: list[str]) -> None:
    if not items:
        return
    bullet_html = "".join(f"<li>{item}</li>" for item in items)
    st.markdown(
        f"""
        <div class="result-card">
            <h4>{title}</h4>
            <ul>{bullet_html}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


st.title(t(lang, "matrix_page.title"))
st.caption(t(lang, "matrix_page.caption"))

if st.session_state.get("home_entry") == "low_cost_gate_tests":
    st.markdown(
        f"""
        <div class="result-card">
            <h4>{t(lang, "matrix_page.gate_tests_header")}</h4>
            <p style="line-height:1.8; margin-bottom:0.7rem;">{t(lang, "matrix_page.gate_tests_body_1")}</p>
            <p style="line-height:1.8; margin-bottom:0;">{t(lang, "matrix_page.gate_tests_body_2")}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.session_state.home_entry = ""

st.markdown(f"### {t(lang, 'matrix_page.needle_header')}")
with st.container(border=True):
    needle_left, needle_right = st.columns([1.2, 1.0])
    with needle_left:
        st.markdown(f"#### {t(lang, 'matrix_page.needle_example_header')}")
        st.dataframe(_seed_needle_records(), width="stretch", hide_index=True)
    with needle_right:
        st.markdown(f"#### {t(lang, 'matrix_page.needle_upload_header')}")
        st.markdown(t(lang, "matrix_page.needle_upload_body"))
        st.download_button(
            t(lang, "matrix_page.needle_download"),
            data=_build_needle_template_bytes(),
            file_name="needle_extrusion_template.csv",
            mime="text/csv",
            key="needle_template_download",
        )
        st.download_button(
            "下载测试硅胶打印实验示例文件夹（zip）" if lang == "zh" else "Download white silicone printing sample folder (zip)",
            data=_build_folder_zip(PRINTING_SAMPLE_ROOT),
            file_name="white_silicone_printing_experiment_sample.zip",
            mime="application/zip",
            key="printing_sample_zip_download",
        )

needle_uploaded = st.file_uploader(t(lang, "matrix_page.needle_upload"), type=["csv", "xlsx"], key="needle_upload")
needle_df = _read_needle_table(needle_uploaded)
needle_df = st.data_editor(needle_df, width="stretch", num_rows="dynamic", hide_index=True, key="needle_editor")

needle_col1, _ = st.columns([0.24, 0.76])
if needle_col1.button(t(lang, "matrix_page.needle_run"), type="secondary", width="stretch"):
    st.session_state.needle_extrusion_result = analyze_needle_extrusion(needle_df, lang)

if st.session_state.needle_extrusion_result:
    needle_result = st.session_state.needle_extrusion_result
    if needle_result.get("status") == "error":
        st.warning(needle_result.get("message", ""))
    else:
        st.success(needle_result.get("message", ""))
        _render_bullet_block(t(lang, "matrix_page.needle_window_header"), needle_result.get("summary_lines", []))
        _render_bullet_block(t(lang, "matrix_page.needle_plan_header"), needle_result.get("single_line_plan", []))

st.divider()

st.markdown(f"### {t(lang, 'matrix_page.single_line_header')}")

with st.container(border=True):
    st.markdown(f"### {t(lang, 'matrix_page.guide_title')}")
    st.markdown(t(lang, "matrix_page.guide_body"))
    st.markdown(f"**{t(lang, 'matrix_page.label_guide')}**")
    _render_label_legend()
    st.download_button(
        t(lang, "matrix_page.download_template"),
        data=_build_template_bytes(),
        file_name="label_matrix_template.csv",
        mime="text/csv",
    )

guide_left, guide_right = st.columns([1.1, 0.9])
with guide_left:
    st.markdown(f"#### {t(lang, 'matrix_page.example_header')}")
    st.caption(t(lang, "matrix_page.example_caption"))
    st.dataframe(_seed_records(), width="stretch", hide_index=True)
with guide_right:
    st.markdown(f"#### {t(lang, 'matrix_page.upload_header')}")
    st.markdown(t(lang, "matrix_page.upload_body"))

uploaded = st.file_uploader(t(lang, "matrix_page.upload"), type=["csv", "xlsx"])
st.markdown(t(lang, "matrix_page.seed_table"))
records_df = _read_uploaded_table(uploaded)
records_df = st.data_editor(records_df, width="stretch", num_rows="dynamic", hide_index=True)

if st.button(t(lang, "common.run_analysis"), type="primary"):
    st.session_state.label_matrix_result = analyze_label_matrix(records_df, lang)

if demo_mode and demo_stage == "result" and not st.session_state.label_matrix_result:
    st.session_state.label_matrix_result = analyze_label_matrix(records_df, lang)

has_printing_case_content = bool(st.session_state.needle_extrusion_result) or bool(st.session_state.label_matrix_result)

if st.session_state.label_matrix_result:
    result = st.session_state.label_matrix_result
    if result.get("status") == "error":
        st.warning(result.get("message", ""))
    else:
        st.success(result.get("message", ""))
        st.markdown(f"#### {t(lang, 'matrix_page.matrix_header')}")
        st.dataframe(_style_label_matrix(result.get("matrix_display_df", pd.DataFrame())), width="stretch")

        window_summary_df = result.get("window_summary_df", pd.DataFrame())
        if not window_summary_df.empty:
            st.markdown(f"#### {t(lang, 'matrix_page.window_header')}")
            st.dataframe(window_summary_df, width="stretch", hide_index=True)

        _render_bullet_block(t(lang, "matrix_page.analysis_header"), result.get("analysis_lines", []))
        _render_bullet_block(t(lang, "matrix_page.next_step_header"), result.get("next_step_lines", []))


if has_printing_case_content:
    draft_col1, draft_col2 = st.columns([0.42, 0.58])
    case_name_value = draft_col1.text_input(
        "案例命名（可选）" if lang == "zh" else "Case name (optional)",
        value=st.session_state.material_profile.get("case_name", "") or st.session_state.material_profile.get("material_name", ""),
        key="printing_case_name",
    )
    if draft_col2.button(
        "保存本轮为案例草稿" if lang == "zh" else "Save this round as a case draft",
        type="secondary",
        width="stretch",
        key="printing_save_case_draft",
    ):
        st.session_state.material_profile["case_name"] = case_name_value
        save_case_draft_to_library(lang, case_name=case_name_value)
        open_case_draft(lang, case_name=case_name_value)
        st.switch_page("pages/6_Case_Library.py")
