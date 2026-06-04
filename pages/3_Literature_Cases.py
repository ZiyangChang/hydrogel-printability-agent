import streamlit as st

from src.i18n import t
from src.skills.literature_retriever import retrieve_experiment_cases, retrieve_literature_cases
from src.shared.ui import apply_page_config, initialize_app_state, inject_base_styles, render_sidebar, render_structured_output, render_top_nav


apply_page_config("Literature Cases")
initialize_app_state()
inject_base_styles()
render_sidebar("literature_cases")
render_top_nav()

lang = st.session_state.lang

st.title(t(lang, "literature_page.title"))
st.caption(t(lang, "literature_page.caption"))

target_keywords = st.text_input(t(lang, "literature_page.target_keywords"))
material_keywords = st.text_input(t(lang, "literature_page.material_keywords"))
top_k = st.slider(t(lang, "common.top_k"), min_value=3, max_value=10, value=5)

literature_df = retrieve_literature_cases(st.session_state.literature_cases_df, target_keywords, material_keywords, top_k=top_k)
experiment_df = retrieve_experiment_cases(st.session_state.experiment_cases_df, target_keywords, material_keywords, top_k=top_k)

summary = {
    "current_judgment": [
        (
            f"当前检索到 {len(literature_df)} 条文献案例和 {len(experiment_df)} 条用户实验案例。"
            if lang == "zh"
            else f"The current search retrieved {len(literature_df)} literature cases and {len(experiment_df)} user experiment cases."
        )
    ],
    "basis": [
        (
            "当前版本使用规则和关键词重合度做检索排序。"
            if lang == "zh"
            else "This version ranks results with rules and keyword overlap."
        )
    ],
    "next_step": [
        (
            "优先比较材料体系、优势现象和风险现象，再决定是复现实验窗口还是先补门槛测试。"
            if lang == "zh"
            else "Compare the material system, observed strengths, and observed risks first, then decide whether to reproduce the window or run gate tests."
        )
    ],
    "required_data": [
        (
            "如果想提高命中率，请补充更具体的目标关键词、材料关键词或失败标签。"
            if lang == "zh"
            else "If you want higher recall, add more specific target keywords, material keywords, or failure labels."
        )
    ],
}

render_structured_output(summary, lang)

st.markdown(f"#### {t(lang, 'literature_page.results_header')}")
st.dataframe(literature_df, width="stretch", hide_index=True)

st.markdown(f"#### {t(lang, 'literature_page.experiment_header')}")
st.dataframe(experiment_df, width="stretch", hide_index=True)
