import streamlit as st
import streamlit.components.v1 as components

from src.i18n import t
from src.skills.literature_retriever import retrieve_literature_cases
from src.skills.material_classifier import classify_material
from src.skills.target_parser import parse_target
from src.shared.ui import apply_page_config, initialize_app_state, inject_base_styles, render_sidebar, render_top_nav


apply_page_config("Material Suitability")
initialize_app_state()
inject_base_styles()
render_sidebar("material_suitability")
render_top_nav()

lang = st.session_state.lang
profile = st.session_state.material_profile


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


MATERIAL_QUERY_MAP = {
    "PVA/明胶复合水凝胶": {
        "material": ["PVA", "\"poly(vinyl alcohol)\"", "gelatin"],
        "mechanism": ["hydrogel*", "print*", "rheolog*"],
    },
    "海藻酸钠/明胶复合水凝胶": {
        "material": ["alginate", "\"sodium alginate\"", "gelatin"],
        "mechanism": ["hydrogel*", "print*", "\"ionic crosslink*\""],
    },
    "GelMA/HA复合水凝胶": {
        "material": ["GelMA", "\"gelatin methacryloyl\"", "\"hyaluronic acid\""],
        "mechanism": ["hydrogel*", "bioprint*", "\"photo crosslink*\""],
    },
}


def _or_group(terms: list[str]) -> str:
    clean = _dedupe(terms)
    if not clean:
        return ""
    if len(clean) == 1:
        return clean[0]
    return "(" + " OR ".join(clean) + ")"


def _build_search_strings(material_result: dict, target_result: dict, target_text: str) -> list[str]:
    material_name = material_result.get("category", "")
    class_type = material_result.get("class_type", "")
    target_name = target_result.get("application_type") or target_text.strip()
    suitable = material_result.get("suitable_targets", [])[:3]
    query_map = MATERIAL_QUERY_MAP.get(material_name, {})

    search_strings = []
    material_group = _or_group(query_map.get("material", []) or [f'"{material_name}"'])
    mechanism_group = _or_group(query_map.get("mechanism", []) or ["hydrogel*", "print*", "rheolog*"])
    target_group = _or_group(target_result.get("case_search_terms", [])[:3] or ([f'"{target_name}"'] if target_name else []))

    if material_group and target_group:
        search_strings.append(f"{material_group} AND {target_group}")
    if material_group and mechanism_group:
        search_strings.append(f"{material_group} AND {mechanism_group}")
    if target_name and suitable:
        search_strings.append(_or_group(target_result.get("case_search_terms", [])[:4] or suitable[:4]))

    return _dedupe([query for query in search_strings if query])


def _target_alignment_lines(material_result: dict, target_result: dict, target_text: str) -> list[str]:
    if not target_result and not target_text.strip():
        return []

    target_name = str(target_result.get("application_type") or target_text).strip()
    target_lower = target_name.lower()
    suitable = [str(item) for item in material_result.get("suitable_targets", [])]
    less_suitable = [str(item) for item in material_result.get("less_suitable_targets", [])]
    risks = [str(item) for item in material_result.get("main_risks", [])]
    lines: list[str] = []

    less_hit = any(target_lower and (target_lower in item.lower() or item.lower() in target_lower) for item in less_suitable)
    suitable_hit = any(target_lower and (target_lower in item.lower() or item.lower() in target_lower) for item in suitable)

    if less_hit:
        lines.append(
            _text(
                f"若当前目标是{target_name}，该体系并不属于优先匹配方向，更像是可继续改性的基础体系，而不是直接面向终端功能的现成方案。",
                f"If the current target is {target_name}, this system is not a priority fit and is better treated as a modifiable base matrix than a ready-to-use end application.",
            )
        )
    elif suitable_hit:
        lines.append(
            _text(
                f"若当前目标是{target_name}，该体系与目标方向基本相符，但仍需结合打印成形和后处理窗口进一步确认。",
                f"If the current target is {target_name}, this system is broadly aligned with the application, but printability and post-processing windows still need confirmation.",
            )
        )
    elif target_name:
        lines.append(
            _text(
                f"若当前目标是{target_name}，建议重点对照该目标的核心需求来判断这套材料是更适合作为直接候选体系，还是更适合作为后续功能改性的基底。",
                f"If the current target is {target_name}, compare the target's core demands first to judge whether this material is a direct candidate or mainly a base for later functional modification.",
            )
        )

    if risks:
        lines.append(
            _text(
                f"从当前材料门类看，优先关注的短板仍是：{'；'.join(risks[:2])}。",
                f"For this material class, the first weaknesses to watch are: {'; '.join(risks[:2])}.",
            )
        )

    return lines


st.title(t(lang, "material_page.title"))
st.caption(t(lang, "material_page.caption"))
st.info(
    _text(
        "这个模块面向“已经有材料体系，想判断它适不适合目标”的情况。系统会调用材料规则库，给出门类识别、门类共性特征、潜在不足和可复制的文献检索式。",
        "This module is for users who already have a material system and want to judge whether it fits a target. It uses the material-rule library to output class identification, shared class features, potential shortcomings, and copyable literature search strings.",
    )
)

material_name = st.text_input(t(lang, "material_page.material_name"), value=profile.get("material_name", ""))
formulation = st.text_area(t(lang, "material_page.formulation"), value=profile.get("formulation", ""), height=120)
observation = st.text_area(
    t(lang, "material_page.observation"),
    height=120,
    placeholder=_text("例如：能挤出但转角铺展，或高压下断丝/堵头", "Example: extrudes but corners spread, or breaks / clogs at high pressure"),
)
target_text = st.text_input(t(lang, "material_page.target_input"))

if st.button(t(lang, "common.run_analysis"), type="primary"):
    material_result = classify_material(material_name, formulation, observation, st.session_state.material_rules, lang)
    target_result = parse_target(target_text, st.session_state.target_requirements, lang) if target_text else {}
    st.session_state.material_profile.update({"material_name": material_name, "formulation": formulation})
    st.session_state.material_result = {
        "material": material_result,
        "target": target_result,
        "target_text": target_text,
        "observation_text": observation,
    }

if st.session_state.material_result:
    bundle = st.session_state.material_result
    material_result = bundle["material"]
    target_result = bundle.get("target", {})
    current_target = bundle.get("target_text", "")

    _render_card(
        _text("材料门类识别", "Material-class identification"),
        material_result.get("identified_result", [])
        or [
            _text(
                f"当前材料体系被识别为：{material_result.get('category', '未识别')}。",
                f"The current material system is identified as: {material_result.get('category', 'unknown')}.",
            ),
            _text(
                f"所属门类：{material_result.get('class_type', '未标注')}。",
                f"Material class: {material_result.get('class_type', 'unlabeled')}.",
            ),
        ],
    )

    _render_card(
        _text("门类共性特征", "Shared class features"),
        material_result.get("inferred_requirements", []) or [_text("暂未提取到明确门类特征。", "No clear shared class features were extracted.")],
    )

    _render_card(
        _text("适配性与潜在不足", "Fit and potential shortcomings"),
        (material_result.get("recommendations", []) + _target_alignment_lines(material_result, target_result, current_target))
        or [_text("暂未提取到明确适配性判断。", "No clear fit judgment was extracted.")],
    )

    search_strings = _build_search_strings(material_result, target_result, current_target)
    st.markdown(f"#### {_text('推荐文献检索式', 'Recommended literature search strings')}")
    st.caption(
        _text(
            "以下检索式仅供复制使用，不生成数据库链接。可在 Web of Science、Scopus、Google Scholar、PubMed 或学校图书馆数据库中直接检索。",
            "These search strings are provided for copy-paste use only. You can run them in Web of Science, Scopus, Google Scholar, PubMed, or your university library databases.",
        )
    )
    for index, query in enumerate(search_strings):
        _render_copyable_query(query, key=f"material_query_{index}")

    target_query = ", ".join(target_result.get("case_search_terms", [])) or current_target
    material_query = material_name or ", ".join(material_result.get("suitable_targets", [])[:4])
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
