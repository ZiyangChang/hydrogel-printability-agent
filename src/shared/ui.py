from __future__ import annotations

from typing import Any

import streamlit as st

from src.i18n import t
from src.shared.session import initialize_state


PAGE_ROUTES = {
    "home": "app.py",
    "target_matching": "pages/1_Target_Material_Matching.py",
    "material_suitability": "pages/2_Material_Suitability.py",
    "literature_cases": "pages/3_Literature_Cases.py",
    "label_matrix": "pages/4_Label_Matrix_Analysis.py",
    "rheology": "pages/5_Rheology_Diagnosis.py",
    "case_library": "pages/6_Case_Library.py",
}


def apply_page_config(page_title: str) -> None:
    st.set_page_config(
        page_title=f"{page_title} | Printability-Aware Hydrogel Agent",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def initialize_app_state() -> None:
    initialize_state()


def switch_language(lang: str) -> None:
    st.session_state.lang = lang


def render_language_switch(location_key: str) -> str:
    current_lang = st.session_state.lang
    choice = st.radio(
        t(current_lang, "common.language_switch"),
        options=["zh", "en"],
        format_func=lambda code: t(current_lang, f"common.language_option_{code}"),
        horizontal=True,
        index=0 if current_lang == "zh" else 1,
        key=f"language_switch_{location_key}",
        label_visibility="collapsed",
    )
    if choice != current_lang:
        switch_language(choice)
        st.rerun()
    return choice


def inject_base_styles() -> None:
    st.markdown(
        """
        <style>
        :root {
            --agent-border: rgba(127, 127, 127, 0.18);
            --agent-shadow: 0 10px 30px rgba(0, 0, 0, 0.08);
            --agent-shadow-soft: 0 8px 22px rgba(0, 0, 0, 0.06);
            --agent-accent: var(--primary-color);
            --agent-bg: var(--background-color);
            --agent-surface: var(--secondary-background-color);
            --agent-text: var(--text-color);
        }
        [data-testid="stSidebarNav"] {
            display: none;
        }
        .stApp {
            background: var(--agent-bg);
            color: var(--agent-text);
        }
        .block-container {
            padding-top: 1.4rem;
            padding-bottom: 2.6rem;
        }
        .hero-card {
            background:
                radial-gradient(circle at top right, color-mix(in srgb, var(--agent-accent) 10%, transparent) 0%, transparent 32%),
                linear-gradient(180deg, color-mix(in srgb, var(--agent-surface) 92%, var(--agent-bg) 8%) 0%, var(--agent-surface) 100%);
            border: 1px solid var(--agent-border);
            border-radius: 30px;
            box-shadow: var(--agent-shadow);
            padding: 26px 30px 30px 30px;
        }
        .hero-title {
            font-size: 2.8rem;
            font-weight: 800;
            line-height: 1.14;
            color: var(--agent-text);
            margin-bottom: 0.8rem;
        }
        .hero-subtitle {
            font-size: 1.05rem;
            line-height: 1.8;
            color: color-mix(in srgb, var(--agent-text) 82%, transparent);
            max-width: 900px;
        }
        .nav-shell {
            background: color-mix(in srgb, var(--agent-surface) 88%, var(--agent-bg) 12%);
            border: 1px solid var(--agent-border);
            border-radius: 999px;
            box-shadow: var(--agent-shadow-soft);
            padding: 8px 16px;
            margin-bottom: 16px;
        }
        .nav-title {
            font-size: 1rem;
            font-weight: 800;
            color: var(--agent-text);
            letter-spacing: 0.01em;
        }
        .top-nav-wrap {
            background: color-mix(in srgb, var(--agent-surface) 88%, var(--agent-bg) 12%);
            border: 1px solid var(--agent-border);
            border-radius: 999px;
            box-shadow: var(--agent-shadow-soft);
            padding: 10px 16px;
            margin-bottom: 18px;
        }
        .top-nav-wrap div[data-testid="stButton"] > button {
            min-height: 44px;
            white-space: normal;
            line-height: 1.15;
            padding-top: 0.45rem;
            padding-bottom: 0.45rem;
        }
        .top-nav-wrap div[data-testid="stRadio"] {
            display: flex;
            justify-content: flex-end;
        }
        .top-nav-wrap div[data-testid="stRadio"] label {
            line-height: 1.1;
        }
        .task-card {
            background: color-mix(in srgb, var(--agent-surface) 94%, var(--agent-bg) 6%);
            border: 1px solid var(--agent-border);
            border-radius: 20px;
            box-shadow: var(--agent-shadow-soft);
            padding: 18px 18px 14px 18px;
            min-height: 220px;
        }
        .task-card h4 {
            font-size: 1.1rem;
            line-height: 1.5;
            color: var(--agent-text);
            margin-bottom: 0.65rem;
        }
        .task-card p {
            color: color-mix(in srgb, var(--agent-text) 78%, transparent);
            font-size: 0.95rem;
            line-height: 1.7;
            margin-bottom: 0;
        }
        .section-kicker {
            color: var(--agent-accent);
            font-size: 0.85rem;
            font-weight: 700;
            letter-spacing: 0.04em;
            text-transform: uppercase;
            margin-bottom: 0.35rem;
        }
        .section-title {
            color: var(--agent-text);
            font-size: 1.5rem;
            font-weight: 800;
            margin-bottom: 0.25rem;
        }
        .section-caption {
            color: color-mix(in srgb, var(--agent-text) 76%, transparent);
            font-size: 0.96rem;
            margin-bottom: 1rem;
        }
        .result-card {
            background: color-mix(in srgb, var(--agent-surface) 94%, var(--agent-bg) 6%);
            border: 1px solid var(--agent-border);
            border-radius: 20px;
            padding: 18px 20px;
            box-shadow: var(--agent-shadow-soft);
            margin-bottom: 14px;
        }
        .result-card h4 {
            margin-bottom: 0.65rem;
            color: var(--agent-text);
        }
        .result-card ul {
            margin: 0;
            padding-left: 1.1rem;
        }
        .result-card li {
            margin-bottom: 0.35rem;
        }
        .soft-note {
            color: color-mix(in srgb, var(--agent-text) 78%, transparent);
            font-size: 0.92rem;
            line-height: 1.7;
        }
        .small-pill {
            display: inline-block;
            padding: 0.25rem 0.7rem;
            border-radius: 999px;
            background: color-mix(in srgb, var(--agent-accent) 16%, var(--agent-surface) 84%);
            color: var(--agent-text);
            font-size: 0.82rem;
            font-weight: 700;
            margin-right: 0.45rem;
            margin-bottom: 0.35rem;
        }
        .result-card ul,
        .result-card li,
        .result-card p,
        .stMarkdown,
        .stCaption,
        .stText,
        label,
        h1, h2, h3, h4, h5, h6 {
            color: var(--agent-text);
        }
        </style>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar(current_page: str) -> None:
    lang = st.session_state.lang
    with st.sidebar:
        st.markdown(f"### {t(lang, 'app.short_name')}")
        st.caption(t(lang, "sidebar.caption"))
        st.divider()
        for page_key in [
            "home",
            "target_matching",
            "material_suitability",
            "literature_cases",
            "label_matrix",
            "rheology",
            "case_library",
        ]:
            label = t(lang, f"nav.{page_key}")
            button_type = "primary" if page_key == current_page else "secondary"
            if st.button(label, width="stretch", type=button_type, key=f"nav_{page_key}"):
                if page_key != current_page:
                    st.switch_page(PAGE_ROUTES[page_key])
        st.divider()
        st.markdown(f"**{t(lang, 'sidebar.current_material')}**")
        st.write(st.session_state.material_profile.get("material_name") or t(lang, "common.not_filled"))
        st.markdown(f"**{t(lang, 'sidebar.readiness')}**")
        st.dataframe(
            [
                {
                    t(lang, "sidebar.module"): t(lang, "nav.target_matching"),
                    t(lang, "sidebar.status"): _status_text(bool(st.session_state.target_result), lang),
                },
                {
                    t(lang, "sidebar.module"): t(lang, "nav.material_suitability"),
                    t(lang, "sidebar.status"): _status_text(bool(st.session_state.material_result), lang),
                },
                {
                    t(lang, "sidebar.module"): t(lang, "nav.rheology"),
                    t(lang, "sidebar.status"): _status_text(bool(st.session_state.rheology_summary), lang),
                },
            ],
            hide_index=True,
            width="stretch",
        )


def _status_text(flag: bool, lang: str) -> str:
    return t(lang, "common.ready") if flag else t(lang, "common.pending")


def render_top_nav() -> None:
    lang = st.session_state.lang
    st.markdown('<div class="top-nav-wrap">', unsafe_allow_html=True)
    bar_left, bar_mid, bar_right = st.columns([1.55, 3.45, 1.0])
    with bar_left:
        st.markdown(f'<div class="nav-title">{t(lang, "common.brand_name")}</div>', unsafe_allow_html=True)
    with bar_mid:
        nav_cols = st.columns([1.0, 1.28, 1.0, 1.0, 0.92])
        targets = [
            ("home", PAGE_ROUTES["home"]),
            ("knowledge_base", PAGE_ROUTES["target_matching"]),
            ("rheology_top", PAGE_ROUTES["rheology"]),
            ("cases_top", PAGE_ROUTES["case_library"]),
            ("about", None),
        ]
        labels = [
            t(lang, "top_nav.home"),
            t(lang, "top_nav.knowledge_base"),
            t(lang, "top_nav.rheology"),
            t(lang, "top_nav.cases"),
            t(lang, "top_nav.about"),
        ]
        for index, (key, route) in enumerate(targets):
            if route is None:
                nav_cols[index].button(labels[index], disabled=True, width="stretch", key=f"top_{key}")
            elif nav_cols[index].button(labels[index], width="stretch", key=f"top_{key}"):
                st.switch_page(route)
    with bar_right:
        render_language_switch("top")
    st.markdown("</div>", unsafe_allow_html=True)


def render_structured_output(result: dict[str, Any], lang: str) -> None:
    sections = [
        ("current_judgment", "output.current_judgment"),
        ("basis", "output.basis"),
        ("next_step", "output.next_step"),
        ("required_data", "output.required_data"),
    ]
    for result_key, text_key in sections:
        content = result.get(result_key, [])
        if isinstance(content, str):
            items = [content]
        else:
            items = [str(item) for item in content if str(item).strip()]
        bullet_items = items or [t(lang, "common.none")]
        bullet_html = "".join(f"<li>{item}</li>" for item in bullet_items)
        st.markdown(
            f"""
            <div class="result-card">
                <h4>{t(lang, text_key)}</h4>
                <ul>{bullet_html}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_agent_answer(result: dict[str, Any], lang: str) -> None:
    title_map = {
        "zh": {
            "output.identified_result": "识别结果",
            "output.inferred_requirements": "推断出的核心需求",
            "output.recommendations": "推荐材料体系或适用目标",
            "output.main_risks": "主要风险",
            "output.literature_guidance": "推荐参考案例",
            "output.minimal_validation": "下一步最小验证",
        },
        "en": {
            "output.identified_result": "Identified result",
            "output.inferred_requirements": "Inferred core requirements",
            "output.recommendations": "Recommended material systems or suitable targets",
            "output.main_risks": "Main risks",
            "output.literature_guidance": "Recommended reference cases",
            "output.minimal_validation": "Minimal next-step validation",
        },
    }
    sections = [
        ("identified_result", "output.identified_result"),
        ("inferred_requirements", "output.inferred_requirements"),
        ("recommendations", "output.recommendations"),
        ("main_risks", "output.main_risks"),
        ("literature_guidance", "output.literature_guidance"),
        ("minimal_validation", "output.minimal_validation"),
    ]
    rendered = False
    for result_key, text_key in sections:
        content = result.get(result_key, [])
        if isinstance(content, str):
            items = [content]
        else:
            items = [str(item) for item in content if str(item).strip()]
        if not items:
            continue
        rendered = True
        bullet_html = "".join(f"<li>{item}</li>" for item in items)
        title = title_map.get(lang, title_map["en"]).get(text_key, text_key)
        st.markdown(
            f"""
            <div class="result-card">
                <h4>{title}</h4>
                <ul>{bullet_html}</ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    if not rendered:
        render_structured_output(result, lang)


def render_agent_narrative(result: dict[str, Any], mode: str, lang: str) -> None:
    if mode == "target":
        title = "Agent 建议" if lang == "zh" else "Agent Guidance"
        target_name = result.get("application_type", "")
        requirements = [str(item) for item in result.get("inferred_requirements", []) if str(item).strip()]
        materials = [str(item) for item in result.get("recommendations", []) if str(item).strip()]
        risks = [str(item) for item in result.get("main_risks", []) if str(item).strip()]
        validations = [str(item) for item in result.get("minimal_validation", []) if str(item).strip()]
        literature = [str(item) for item in result.get("literature_guidance", []) if str(item).strip()]
        intro = (
            f"我将这个需求识别为 **{target_name}**。"
            if lang == "zh"
            else f"I identify this request as **{target_name}**."
        )
        blocks = [intro]
        if requirements:
            blocks.append(
                "这类目标背后真正需要优先考虑的，不只是材料名字本身，而是这些隐含要求："
                if lang == "zh"
                else "What matters first here is not just the material name, but the hidden requirements behind the target:"
            )
            blocks.append("\n".join(f"- {item}" for item in requirements[:6]))
        if materials:
            blocks.append(
                "基于当前知识库，更适合作为起点去探索的材料体系包括："
                if lang == "zh"
                else "Based on the current knowledge base, these material systems are the more reasonable starting points:"
            )
            blocks.append("\n".join(f"- {item}" for item in materials[:5]))
        if risks:
            blocks.append(
                "需要提前警惕的风险是："
                if lang == "zh"
                else "The main risks to watch early are:"
            )
            blocks.append("\n".join(f"- {item}" for item in risks[:5]))
        if validations:
            blocks.append(
                "我更建议你先做一轮低成本最小验证，而不是直接扫大量参数。当前更合适的起步动作是："
                if lang == "zh"
                else "I would start with a low-cost minimal validation round instead of a broad parameter scan. A better first move is:"
            )
            blocks.append("\n".join(f"- {item}" for item in validations[:5]))
        if literature:
            blocks.append(
                "文献案例这一步更适合拿来校准方向，而不是直接当作最优答案。当前可参考的提示是："
                if lang == "zh"
                else "The literature step is better used to calibrate direction than to claim an optimal answer. Useful guidance includes:"
            )
            blocks.append("\n".join(f"- {item}" for item in literature[:3]))
    else:
        title = "Agent 判断" if lang == "zh" else "Agent Assessment"
        material_name = result.get("category", "")
        requirements = [str(item) for item in result.get("inferred_requirements", []) if str(item).strip()]
        recommendations = [str(item) for item in result.get("recommendations", []) if str(item).strip()]
        risks = [str(item) for item in result.get("main_risks", []) if str(item).strip()]
        validations = [str(item) for item in result.get("minimal_validation", []) if str(item).strip()]
        intro = (
            f"我识别到你当前的材料体系更接近 **{material_name}**。"
            if lang == "zh"
            else f"I identify your current material system as **{material_name}**."
        )
        blocks = [intro]
        if requirements:
            blocks.append(
                "从材料机理和你提供的现象来看，它当前更像是这样一类体系："
                if lang == "zh"
                else "From the material mechanism and the behavior you described, it currently looks like this kind of system:"
            )
            blocks.append("\n".join(f"- {item}" for item in requirements[:5]))
        if recommendations:
            blocks.append(
                "这类体系通常更适合这些方向，或者至少可以优先从这些方向判断是否值得继续："
                if lang == "zh"
                else "This class of material is usually more suitable for these directions, or at least they are the first places to check:"
            )
            blocks.append("\n".join(f"- {item}" for item in recommendations[:5]))
        if risks:
            blocks.append(
                "它当前最值得优先排查的风险包括："
                if lang == "zh"
                else "The main risks worth checking first are:"
            )
            blocks.append("\n".join(f"- {item}" for item in risks[:5]))
        if validations:
            blocks.append(
                "所以我不建议你立刻大范围扫参数，而是先做下面这几个最小验证动作："
                if lang == "zh"
                else "So instead of jumping into a broad parameter scan, I would first run these minimal validation steps:"
            )
            blocks.append("\n".join(f"- {item}" for item in validations[:5]))

    body = "\n\n".join(blocks)
    st.markdown(
        f"""
        <div class="result-card">
            <h4>{title}</h4>
        </div>
        """,
        unsafe_allow_html=True,
    )
    st.markdown(body)


def render_agent_chat_response(result: dict[str, Any], mode: str, lang: str) -> None:
    if lang != "zh":
        render_agent_narrative(result, mode, lang)
        return

    def pick(values: Any, limit: int) -> list[str]:
        if isinstance(values, str):
            items = [values]
        else:
            items = [str(value).strip() for value in (values or []) if str(value).strip()]
        return items[:limit]

    def numbered(items: list[str]) -> str:
        return "\n".join(f"{i}. {item}" for i, item in enumerate(items, start=1))

    st.markdown(
        """
        <div class="result-card">
            <h4>Agent 回复</h4>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if mode == "target":
        target_name = str(result.get("application_type", "")).strip() or "当前目标"
        requirements = pick(result.get("inferred_requirements", []), 6)
        materials = pick(result.get("recommendations", []), 4)
        risks = pick(result.get("main_risks", []), 4)
        validations = pick(result.get("minimal_validation", []), 5)
        case_terms = pick(result.get("case_search_terms", []), 6)

        paragraphs = [f"我将该需求识别为：**{target_name}**。"]
        if requirements:
            paragraphs.append(
                "这类目标的核心，不是先去猜一个最优配方，而是先把它背后的隐含需求补全。当前更值得优先考虑的是：\n"
                + numbered(requirements)
            )
        if materials:
            paragraphs.append(
                "基于当前知识库，更适合作为起点去探索的材料体系包括：\n"
                + numbered(materials)
            )
        if risks:
            paragraphs.append("需要提前警惕的风险主要是：\n" + numbered(risks))
        if validations:
            paragraphs.append(
                "建议下一步不要直接大范围扫参数，而是先做最小验证。可以优先从这几步开始：\n"
                + numbered(validations)
            )
        if case_terms:
            paragraphs.append(
                "如果要继续查相近案例，建议优先围绕这些关键词去看文献："
                + "，".join(case_terms)
                + "。当前案例库更适合帮助你校准方向，而不是直接替你下最优结论。"
            )
    else:
        material_name = str(result.get("category", "")).strip() or "当前材料体系"
        requirements = pick(result.get("inferred_requirements", []), 5)
        recommendations = pick(result.get("recommendations", []), 5)
        risks = pick(result.get("main_risks", []), 4)
        validations = pick(result.get("minimal_validation", []), 5)

        paragraphs = [f"我识别到你当前的材料体系更接近：**{material_name}**。"]
        if requirements:
            paragraphs.append(
                "从材料机理和你当前描述的现象来看，它更像是这样一类体系：\n"
                + numbered(requirements)
            )
        if recommendations:
            paragraphs.append(
                "这类体系通常更适合这些方向，或者至少应该优先从这些方向判断是否值得继续：\n"
                + numbered(recommendations)
            )
        if risks:
            paragraphs.append("它当前最值得先排查的风险包括：\n" + numbered(risks))
        if validations:
            paragraphs.append(
                "所以我更建议你先做一轮小而明确的验证，而不是立刻进入大范围参数扫描。当前更合适的起步动作是：\n"
                + numbered(validations)
            )

    st.markdown("\n\n".join(paragraphs))
