from __future__ import annotations


def _pick_localized(entry: dict, base_key: str, lang: str) -> list[str]:
    value = entry.get(f"{base_key}_{lang}") or entry.get(f"{base_key}_en") or []
    return [str(item).strip() for item in value if str(item).strip()]


def _localized_name(entry: dict, lang: str) -> str:
    return str(entry.get(f"name_{lang}") or entry.get(f"name_en") or entry.get("material_class_id") or "Unknown material")


def _text(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _normalize_text(text: str) -> str:
    return str(text).strip().lower()


def _collect_terms(entry: dict) -> list[str]:
    fields = [
        entry.get("material_class_id", ""),
        entry.get("name_zh", ""),
        entry.get("name_en", ""),
        entry.get("class_type_zh", ""),
        entry.get("class_type_en", ""),
    ]
    fields.extend(entry.get("aliases", []))
    fields.extend(entry.get("keywords", []))
    return [str(item).strip().lower() for item in fields if str(item).strip()]


def _character_ngrams(text: str, n: int = 2) -> set[str]:
    compact = "".join(ch for ch in text if not ch.isspace())
    if len(compact) <= n:
        return {compact} if compact else set()
    return {compact[i : i + n] for i in range(len(compact) - n + 1)}


def _score_rule(normalized_text: str, rule: dict) -> tuple[int, int, list[str]]:
    exact_score = 0
    soft_score = 0
    matched_terms: list[str] = []
    input_ngrams = _character_ngrams(normalized_text)

    for term in _collect_terms(rule):
        if term and term in normalized_text:
            matched_terms.append(term)
            exact_score += 5 if len(term) > 4 else 3
            continue
        term_ngrams = _character_ngrams(term)
        if input_ngrams and term_ngrams:
            overlap = len(input_ngrams & term_ngrams)
            if overlap >= 2:
                soft_score += min(4, overlap)

    return exact_score, soft_score, matched_terms


def _merge_unique(list_of_lists: list[list[str]], limit: int | None = None) -> list[str]:
    merged: list[str] = []
    seen: set[str] = set()
    for group in list_of_lists:
        for item in group:
            clean = str(item).strip()
            if clean and clean not in seen:
                seen.add(clean)
                merged.append(clean)
                if limit is not None and len(merged) >= limit:
                    return merged
    return merged


def _confidence_note(mode: str, similar_count: int, lang: str) -> str:
    if mode == "exact":
        return _text(lang, "高可信：知识库命中。", "High confidence: knowledge-base hit.")
    if similar_count >= 2:
        return _text(lang, "中可信：相似材料族迁移，仍需实验验证。", "Medium confidence: transferred from similar material families and still needs experimental validation.")
    return _text(lang, "低可信：机制假设，需实验验证。", "Low confidence: mechanism-based hypothesis and needs experimental validation.")


def _observed_flags(normalized_text: str, lang: str) -> list[str]:
    flags = []
    if any(token in normalized_text for token in ["spread", "collapse", "塌陷", "扩散", "铺展"]):
        flags.append("shape retention risk" if lang == "en" else "成形后形状保持风险")
    if any(token in normalized_text for token in ["clog", "block", "堵头", "堵塞"]):
        flags.append("clogging risk" if lang == "en" else "堵头风险")
    if any(token in normalized_text for token in ["broken", "discontinuous", "断丝", "不连续"]):
        flags.append("filament continuity risk" if lang == "en" else "出丝连续性风险")
    return flags


def _clean_sentence(text: str) -> str:
    return str(text).replace("。。", "。").replace("..", ".")


def classify_material(material_name: str, formulation: str, observation: str, rules: list[dict], lang: str) -> dict:
    combined = " ".join([material_name, formulation, observation]).strip()
    normalized = _normalize_text(combined)
    if not normalized:
        prompt = _text(
            lang,
            "请先输入材料名称、配方组成或当前观察到的现象。",
            "Please add the material name, formulation, or observed behavior first.",
        )
        return {
            "category": "unknown",
            "class_type": "",
            "mechanism_summary": [],
            "advantages": [],
            "risks": [],
            "bottlenecks": [],
            "pathways": [],
            "suitable_targets": [],
            "less_suitable_targets": [],
            "recommended_tests": [],
            "current_judgment": [prompt],
            "basis": [],
            "next_step": [],
            "required_data": [],
            "identified_result": [prompt],
            "inferred_requirements": [],
            "recommendations": [],
            "main_risks": [],
            "literature_guidance": [],
            "minimal_validation": [],
            "case_search_terms": [],
            "match_mode": "empty",
            "confidence_note": _text(lang, "无输入，无法判断。", "No input, so no judgment can be made."),
        }

    scored_rules: list[tuple[int, int, dict, list[str]]] = []
    for rule in rules:
        exact_score, soft_score, matched_terms = _score_rule(normalized, rule)
        scored_rules.append((exact_score, soft_score, rule, matched_terms))
    scored_rules.sort(key=lambda item: (item[0], item[1]), reverse=True)

    best_exact, best_soft, best_rule, matched_terms = scored_rules[0]
    if best_exact > 0:
        mode = "exact"
        active_rules = [best_rule]
        exact_lines = [
            _text(lang, f"知识库明确命中的材料门类：{_localized_name(best_rule, lang)}。", f"Knowledge-base material hit: {_localized_name(best_rule, lang)}."),
        ]
        similar_lines: list[str] = []
    else:
        mode = "fallback"
        active_rules = [rule for _, soft_score, rule, _ in scored_rules if soft_score > 0][:2] or [rule for _, _, rule, _ in scored_rules[:2]]
        exact_lines = [
            _text(
                lang,
                "未找到完全匹配词条，以下为基于相似规则和材料机制的探索性推断。",
                "No exact material entry was found. The following output is exploratory reasoning based on similar rules and material mechanisms.",
            )
        ]
        similar_lines = [
            _text(
                lang,
                f"相似材料族更接近：{'、'.join(_localized_name(rule, lang) for rule in active_rules[:2])}。",
                f"The closest similar material families are: {', '.join(_localized_name(rule, lang) for rule in active_rules[:2])}.",
            )
        ]

    class_type = str(active_rules[0].get(f"class_type_{lang}") or active_rules[0].get("class_type_en") or "")
    mechanism = _merge_unique([_pick_localized(rule, "mechanism_summary", lang) for rule in active_rules], limit=3)
    advantages = _merge_unique([_pick_localized(rule, "advantages", lang) for rule in active_rules], limit=4)
    risks = _merge_unique([_pick_localized(rule, "risks", lang) for rule in active_rules], limit=4)
    suitable_targets = _merge_unique([_pick_localized(rule, "suitable_targets", lang) for rule in active_rules], limit=5)
    less_suitable_targets = _merge_unique([_pick_localized(rule, "less_suitable_targets", lang) for rule in active_rules], limit=4)
    recommended_tests = _merge_unique([_pick_localized(rule, "recommended_tests", lang) for rule in active_rules], limit=5)
    observed_flags = _observed_flags(normalized, lang)

    confidence_note = _confidence_note(mode, len(active_rules), lang)
    identified_result = exact_lines + similar_lines + [_text(lang, f"材料门类：{class_type or '待进一步判断'}。", f"Material class: {class_type or 'still needs further judgment'}.")] + [confidence_note]

    shared_features = []
    if mechanism:
        prefix = "知识库明确命中的门类共性特征" if mode == "exact" else "相似材料族迁移得到的共性特征"
        shared_features.append(_clean_sentence(_text(lang, f"{prefix}：{'；'.join(mechanism[:2])}。", f"{prefix}: {'; '.join(mechanism[:2])}.")))
    if advantages:
        shared_features.append(_text(lang, f"典型流变/成形优势：{'；'.join(advantages[:3])}。", f"Typical rheology/forming advantages: {'; '.join(advantages[:3])}."))
    if risks:
        shared_features.append(_text(lang, f"打印相关风险：{'；'.join(risks[:3])}。", f"Print-related risks: {'; '.join(risks[:3])}."))

    fit_lines = []
    if suitable_targets:
        source_prefix = "知识库支持的适配目标" if mode == "exact" else "相似材料族推断的适配目标"
        fit_lines.append(_text(lang, f"{source_prefix}：{'、'.join(suitable_targets[:4])}。", f"{source_prefix}: {', '.join(suitable_targets[:4])}."))
    if less_suitable_targets:
        fit_lines.append(_text(lang, f"潜在不足或不宜直接优先投入的方向：{'、'.join(less_suitable_targets[:3])}。", f"Potential shortcomings or less suitable directions: {', '.join(less_suitable_targets[:3])}."))
    if observed_flags:
        fit_lines.append(_text(lang, f"结合当前现象，优先排查：{'；'.join(observed_flags[:3])}。", f"Based on the current observation, first inspect: {'; '.join(observed_flags[:3])}."))
    if mode == "fallback" and mechanism:
        fit_lines.append(_text(lang, "基于材料机制的假设：该体系可能仍需要依赖剪切变稀、沉积后恢复或后处理交联来获得更稳定的打印成形。", "Mechanism-based hypothesis: this system may still rely on shear thinning, post-deposition recovery, or post-processing crosslinking for stable print forming."))
    fit_lines.append(_text(lang, f"需要实验验证的部分：{'；'.join(recommended_tests[:3]) if recommended_tests else '建议补充基础出丝、单道或流变观察'}。", f"Still needs experimental validation: {'; '.join(recommended_tests[:3]) if recommended_tests else 'add basic extrusion, single-line, or rheology observations'}."))

    return {
        "category": _localized_name(active_rules[0], lang) if mode == "exact" else _text(lang, "探索性推断材料体系", "Exploratory inferred material system"),
        "class_type": class_type,
        "mechanism_summary": mechanism,
        "advantages": advantages,
        "risks": risks,
        "bottlenecks": observed_flags,
        "pathways": recommended_tests,
        "suitable_targets": suitable_targets,
        "less_suitable_targets": less_suitable_targets,
        "recommended_tests": recommended_tests,
        "current_judgment": identified_result,
        "basis": similar_lines,
        "next_step": recommended_tests[:4],
        "required_data": [confidence_note],
        "identified_result": identified_result,
        "inferred_requirements": shared_features,
        "recommendations": fit_lines,
        "main_risks": risks,
        "literature_guidance": [
            _text(
                lang,
                "推荐文献检索式仅提供可复制关键词组合，不生成数据库链接。",
                "Recommended literature strings are copyable keyword combinations only and do not generate database links.",
            ),
            confidence_note,
        ],
        "minimal_validation": recommended_tests,
        "case_search_terms": suitable_targets,
        "match_mode": mode,
        "confidence_note": confidence_note,
    }
