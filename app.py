import streamlit as st

from src.i18n import t
from src.shared.case_draft import open_case_draft
from src.shared.ui import PAGE_ROUTES, apply_page_config, initialize_app_state, inject_base_styles, render_sidebar, render_top_nav


apply_page_config("Home")
initialize_app_state()
inject_base_styles()
render_sidebar("home")

lang = st.session_state.lang

render_top_nav()

st.markdown(
    f"""
    <div class="hero-card">
        <div class="hero-title">{t(lang, "home.hero_title")}</div>
        <div class="hero-subtitle">{t(lang, "home.hero_subtitle")}</div>
    </div>
    """,
    unsafe_allow_html=True,
)
hero_col1, _ = st.columns([0.25, 0.75])
if hero_col1.button(t(lang, "home.start_button"), type="primary", width="stretch"):
    st.switch_page(PAGE_ROUTES["target_matching"])

st.write("")
st.markdown(f'<div class="section-kicker">{t(lang, "home.task_kicker")}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="section-title">{t(lang, "home.task_title")}</div>', unsafe_allow_html=True)
st.markdown(f'<div class="section-caption">{t(lang, "home.task_caption")}</div>', unsafe_allow_html=True)

cards = t(lang, "home.cards")
for row_start in [0, 3]:
    columns = st.columns(3)
    for index, card in enumerate(cards[row_start: row_start + 3]):
        with columns[index]:
            st.markdown(
                f"""
                <div class="task-card">
                    <h4>{card['title']}</h4>
                    <p>{card['desc']}</p>
                </div>
                """,
                unsafe_allow_html=True,
            )
            if st.button(t(lang, "home.start_button"), key=f"card_button_{row_start}_{index}", width="stretch"):
                st.session_state.home_entry = ""
                target_page = card["page"]
                if row_start == 0 and index == 2:
                    st.session_state.home_entry = "low_cost_gate_tests"
                    target_page = "label_matrix"
                elif row_start == 3 and index == 2:
                    open_case_draft(lang)
                st.switch_page(PAGE_ROUTES[target_page])

st.write("")
st.markdown(
    f"""
    <div class="result-card">
        <h4>{t(lang, 'home.about_title')}</h4>
        <p>{t(lang, 'home.about_body')}</p>
    </div>
    """,
    unsafe_allow_html=True,
)
