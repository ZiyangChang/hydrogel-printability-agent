import streamlit as st
import streamlit.components.v1 as components

from src.i18n import t
from src.skills.literature_retriever import retrieve_literature_cases
from src.skills.target_parser import parse_target
from src.shared.ui import apply_page_config, initialize_app_state, inject_base_styles, render_sidebar, render_top_nav


apply_page_config("Target & Material Matching")
initialize_app_state()
inject_base_styles()
render_sidebar("target_matching")
render_top_nav()

lang = st.session_state.lang


def _text(zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _render_card(title: str, lines: list[str]) -> None:
    content = "".join(f"<li>{line}</li>" for line in lines if line)
    st.markdown(
        f"""
        <div class="result-card">
            <h4>{title}</h4>
            <ul>{content}</ul>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _render_copyable_query(query: str, key: str) -> None:
    safe_query = query.replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    copy_text = _text("复制检索式", "Copy query").replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    copied_text = _text("已复制", "Copied").replace("\\", "\\\\").replace("`", "\\`").replace("$", "\\$")
    components.html(
        f"""
        <div style="display:flex; gap:8px; align-items:flex-start; margin-bottom:10px;">
            <pre style="flex:1; margin:0; padding:12px 14px; background:#f8fafc; border:1px solid rgba(0,0,0,0.08); border-radius:12px; white-space:pre-wrap; word-break:break-word; font-size:14px;">{safe_query}</pre>
            <button id="{key}" style="border:1px solid rgba(0,0,0,0.12); border-radius:10px; padding:10px 14px; background:#ffffff; cursor:pointer; font-size:14px;">{copy_text}</button>
        </div>
        <script>
        const btn = document.getElementById("{key}");
        if (btn) {{
          btn.addEventListener("click", async () => {{
            await navigator.clipboard.writeText(`{safe_query}`);
            const oldText = btn.innerText;
            btn.innerText = "{copied_text}";
            setTimeout(() => btn.innerText = oldText, 1400);
          }});
        }}
        </script>
        """,
        height=74,
    )


def _dedupe(items: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for item in items:
        clean = str(item).strip()
        if clean and clean not in seen:
            seen.add(clean)
            output.append(clean)
    return output


TARGET_QUERY_MAP = {
    "止血/抗炎贴片": {
        "application": ["hemosta*", "anti-inflamm*", "\"wound dressing\"", "\"wound patch\""],
        "format": ["hydrogel*", "patch*", "dressing*"],
        "functions": ["\"wet adhesion\"", "mucoadhes*", "\"fluid uptake\"", "swelling"],
    },
    "透明传感器贴片": {
        "application": ["sensor*", "\"wearable patch\"", "\"hydrogel sensor\""],
        "format": ["hydrogel*", "patch*", "film*"],
        "functions": ["transparent", "conductiv*", "stretch*"],
    },
    "组织工程支架": {
        "application": ["\"tissue engineering\"", "scaffold*", "bioink*"],
        "format": ["hydrogel*", "scaffold*"],
        "functions": ["\"shape fidelity\"", "\"pore fidelity\"", "print*"],
    },
}

MATERIAL_SEARCH_TERMS = {
    "壳聚糖基水凝胶": "chitosan",
    "海藻酸盐基水凝胶": "alginate",
    "明胶基水凝胶": "gelatin",
    "透明质酸基水凝胶": "\"hyaluronic acid\"",
    "PVA/明胶功能复合体系": "(PVA OR \"poly(vinyl alcohol)\") AND gelatin",
    "海藻酸盐/明胶复合体系": "alginate AND gelatin",
    "GelMA体系": "(GelMA OR \"gelatin methacryloyl\")",
    "GelMA/HA复合体系": "(GelMA OR \"gelatin methacryloyl\") AND \"hyaluronic acid\"",
}


def _or_group(terms: list[str]) -> str:
    clean = _dedupe(terms)
    if not clean:
        return ""
    if len(clean) == 1:
        return clean[0]
    return "(" + " OR ".join(clean) + ")"


def _material_search_terms(items: list[str]) -> list[str]:
    return [MATERIAL_SEARCH_TERMS.get(item, item) for item in items if item]


def _build_search_strings(result: dict) -> list[str]:
    target_name = result.get("application_type", "")
    material_terms = result.get("preferred_materials", [])[:3]
    keyword_terms = result.get("case_search_terms", [])[:5]
    query_map = TARGET_QUERY_MAP.get(target_name, {})

    search_strings = []
    if target_name:
        application_group = _or_group(query_map.get("application", []) or keyword_terms[:3] or [f'"{target_name}"'])
        material_group = _or_group(_material_search_terms(material_terms[:3]))
        function_group = _or_group(query_map.get("functions", []))
        format_group = _or_group(query_map.get("format", []))

        if application_group and material_group:
            search_strings.append(f"{application_group} AND {material_group}")
        if application_group and function_group:
            search_strings.append(f"{application_group} AND {function_group}")
        if application_group and format_group:
            search_strings.append(f"{application_group} AND {format_group}")
        if keyword_terms:
            search_strings.append(_or_group(keyword_terms[:4]))

    return _dedupe([query for query in search_strings if query])


st.title(t(lang, "target_page.title"))
st.caption(t(lang, "target_page.caption"))
st.info(
    _text(
        "这个模块面向“知道自己想做什么，但还没确定材料或验证路径”的情况。系统会从目标需求库提取目标类别、核心需求和候选材料方向，并生成可复制的文献检索式。",
        "This module is for users who know what they want to build but have not decided on materials or the validation path. It extracts the target category, hidden requirements, candidate material directions, and copyable literature search strings.",
    )
)

target_text = st.text_area(
    t(lang, "target_page.target_input"),
    height=130,
    placeholder=_text("例如：组织工程支架、透明传感器贴片、止血贴片", "Example: tissue-engineering scaffold, transparent sensor patch, hemostatic patch"),
)
material_keywords = st.text_input(t(lang, "target_page.material_keywords"))

if st.button(t(lang, "common.run_analysis"), type="primary"):
    st.session_state.target_input_text = target_text
    st.session_state.target_result = parse_target(target_text, st.session_state.target_requirements, lang)

if st.session_state.target_result:
    result = st.session_state.target_result

    _render_card(
        _text("目标类别识别", "Target category identification"),
        result.get("identified_result", [])
        or [
            _text(
                f"当前目标被识别为：{result.get('application_type', '未识别')}。",
                f"The current target is identified as: {result.get('application_type', 'unknown')}.",
            )
        ],
    )

    _render_card(
        _text("核心需求提取", "Core requirement extraction"),
        result.get("inferred_requirements", [])[:6] or [_text("暂未提取到明确需求。", "No clear requirements were extracted.")],
    )

    _render_card(
        _text("候选材料方向", "Candidate material directions"),
        result.get("recommendations", [])[:6] or [_text("暂未匹配到明确材料方向。", "No clear material direction was matched.")],
    )

    search_strings = _build_search_strings(result)
    st.markdown(f"#### {_text('推荐文献检索式', 'Recommended literature search strings')}")
    st.caption(
        _text(
            "以下检索式仅供复制使用，不生成数据库链接。可在 Web of Science、Scopus、Google Scholar、PubMed 或学校图书馆数据库中直接检索。",
            "These search strings are provided for copy-paste use only. You can run them in Web of Science, Scopus, Google Scholar, PubMed, or your university library databases.",
        )
    )
    for index, query in enumerate(search_strings):
        _render_copyable_query(query, key=f"target_query_{index}")

    target_query = ", ".join(result.get("case_search_terms", [])) or target_text
    material_query = material_keywords or ", ".join(result.get("preferred_materials", [])[:4])
    matched = retrieve_literature_cases(
        st.session_state.literature_cases_df,
        target_keywords=target_query,
        material_keywords=material_query,
        top_k=5,
    )
    with st.expander(_text("查看静态文献案例库参考", "View static literature-case reference")):
        st.caption(
            _text(
                "这里的案例仅作为补充参考，用于帮助你校准方向，不替代上面的结构化判断。",
                "These cases are only supplementary references and do not replace the structured judgment above.",
            )
        )
        st.dataframe(matched, width="stretch", hide_index=True)
