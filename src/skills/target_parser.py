from __future__ import annotations

from collections import Counter

DOMAIN_HINTS = [
    "支架",
    "组织工程",
    "细胞",
    "生物墨水",
    "孔结构",
    "止血",
    "抗炎",
    "伤口",
    "敷料",
    "贴片",
    "湿态",
    "贴附",
    "吸液",
    "透明",
    "传感",
    "导电",
    "皮肤",
    "可拉伸",
    "柔性",
    "载药",
    "释放",
    "缓释",
]

MATERIAL_LABELS_ZH = {
    "chitosan-based hydrogel": "壳聚糖基水凝胶",
    "alginate-based hydrogel": "海藻酸盐基水凝胶",
    "gelatin-based hydrogel": "明胶基水凝胶",
    "HA-based hydrogel": "透明质酸基水凝胶",
    "PVA/gelatin functional composite": "PVA/明胶功能复合体系",
    "alginate/gelatin": "海藻酸盐/明胶复合体系",
    "GelMA": "GelMA体系",
    "GelMA/HA": "GelMA/HA复合体系",
    "alginate-based composite": "海藻酸盐复合体系",
    "collagen/gelatin bioink": "胶原/明胶生物墨水",
    "PVA-based ionic hydrogel": "PVA基离子导电水凝胶",
    "PAM-based hydrogel": "PAM基水凝胶",
    "PVA/PAM double network": "PVA/PAM双网络体系",
    "HA/PAM composite": "HA/PAM复合体系",
    "PVA/gelatin + ionic additive": "PVA/明胶加离子添加剂体系",
}

REQUIREMENT_EXPLANATIONS_ZH = {
    "湿态组织贴附能力": "在潮湿组织表面仍能贴住，不容易一接触体液就滑移或脱落",
    "吸液/保湿能力": "既能吸收部分渗出液，又不至于很快失水变干",
    "生物相容性": "尽量避免对细胞或组织造成明显刺激",
    "可负载活性组分": "后续可加入止血、抗炎或抗菌相关成分",
    "适度柔软和力学稳定": "既要能贴合创面，又不能一碰就散或过软塌掉",
    "高透明度": "贴片或线条在观察时尽量清晰透光",
    "柔软可拉伸": "受轻度拉伸或弯折时不容易开裂",
    "离子导电或电子导电": "能够产生可测的电学响应",
    "低迟滞或较好循环稳定性": "重复加载后信号变化不要太漂",
    "贴附性": "能贴在目标表面，不容易脱开",
    "保水性": "短时间内不容易迅速失水",
}

MATERIAL_RATIONALES_ZH = {
    "壳聚糖基水凝胶": "带有一定功能材料背景，常用于止血、抗菌和创面修复方向",
    "海藻酸盐基水凝胶": "吸液和成胶路径较清晰，且常作为创面相关体系的基础骨架",
    "明胶基水凝胶": "柔软、亲水，便于形成贴片或柔性基底",
    "透明质酸基水凝胶": "与组织修复和保水场景联系紧密，适合做创面环境相关候选",
    "PVA/明胶功能复合体系": "可作为低成本基底，在后续加入功能组分时保留一定成形和力学调节空间",
    "海藻酸盐/明胶复合体系": "兼顾离子交联支撑与温敏增稠，常用于需要成形与柔软性的平衡场景",
    "GelMA体系": "适合强调生物相关性和后交联控制的应用",
    "GelMA/HA复合体系": "更偏向高生物相关和组织修复叙事，但制备复杂度更高",
}


def _pick_localized(entry: dict, base_key: str, lang: str) -> list[str]:
    value = entry.get(f"{base_key}_{lang}") or entry.get(f"{base_key}_en") or []
    return [str(item).strip() for item in value if str(item).strip()]


def _localized_name(entry: dict, lang: str) -> str:
    return str(entry.get(f"target_name_{lang}") or entry.get(f"target_name_en") or entry.get("target_id") or "Unknown target")


def _normalize_text(text: str) -> str:
    return str(text).strip().lower()


def _collect_match_terms(entry: dict) -> list[str]:
    fields = [
        entry.get("target_id", ""),
        entry.get("target_name_zh", ""),
        entry.get("target_name_en", ""),
    ]
    for key in ("natural_queries_zh", "natural_queries_en", "aliases", "case_search_keywords"):
        fields.extend(entry.get(key, []))
    normalized_terms = [str(item).strip().lower() for item in fields if str(item).strip()]
    joined = " ".join(normalized_terms)
    for token in DOMAIN_HINTS:
        if token.lower() in joined:
            normalized_terms.append(token.lower())
    return normalized_terms


def _text(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _contains_any(text: str, tokens: list[str]) -> bool:
    return any(token in text for token in tokens)


def _format_material_name(name: str, lang: str) -> str:
    if lang == "zh":
        return MATERIAL_LABELS_ZH.get(name, name)
    return name


def _explain_requirement(item: str, lang: str) -> str:
    if lang != "zh":
        return item
    explanation = REQUIREMENT_EXPLANATIONS_ZH.get(item)
    if not explanation:
        return item
    return f"{item}：{explanation}"


def _material_bridge(core_requirements: list[str], lang: str) -> str:
    if lang != "zh":
        return "The target material should convert the above needs into concrete, observable material traits."

    cues: list[str] = []
    joined = "；".join(core_requirements)
    if any(term in joined for term in ["湿态组织贴附能力", "贴附性"]):
        cues.append("湿态接触后仍能保持贴附，而不是迅速滑移或脱落")
    if any(term in joined for term in ["吸液/保湿能力", "保水性"]):
        cues.append("能够吸收一定液体并维持湿润环境")
    if any(term in joined for term in ["适度柔软和力学稳定", "柔软可拉伸"]):
        cues.append("整体偏柔软、可贴合，但又不能过软到失去结构稳定")
    if any(term in joined for term in ["可负载活性组分", "离子导电或电子导电"]):
        cues.append("后续保留加入功能组分或构建功能复合的空间")
    if any(term in joined for term in ["生物相容性"]):
        cues.append("材料背景尽量温和，便于后续面向生物相关场景")

    if not cues:
        return "把上述需求转换成材料特性后，更希望看到的是：既能满足核心功能，又具备基本的成形与稳定能力。"
    return "把上述需求转换成目标材料特性后，更希望看到的是：" + "；".join(cues[:4]) + "。"


def _material_rationale_lines(materials: list[str], lang: str) -> list[str]:
    if lang != "zh":
        return []
    lines: list[str] = []
    for material in materials[:4]:
        rationale = MATERIAL_RATIONALES_ZH.get(material)
        if rationale:
            lines.append(f"{material}可作为候选，主要因为它{rationale}。")
    return lines


def _short_join(items: list[str], limit: int) -> str:
    return "；".join([str(item).strip() for item in items[:limit] if str(item).strip()])


def _character_ngrams(text: str, n: int = 2) -> set[str]:
    compact = "".join(ch for ch in text if not ch.isspace())
    if len(compact) <= n:
        return {compact} if compact else set()
    return {compact[i : i + n] for i in range(len(compact) - n + 1)}


def _entry_similarity(normalized_text: str, entry: dict) -> tuple[int, int, list[str]]:
    exact_score = 0
    soft_score = 0
    matched_terms: list[str] = []
    input_ngrams = _character_ngrams(normalized_text)

    for term in _collect_match_terms(entry):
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


def _build_confidence(mode: str, similar_count: int, lang: str) -> str:
    if mode == "exact":
        return _text(lang, "高可信：知识库命中。", "High confidence: knowledge-base hit.")
    if similar_count >= 2:
        return _text(lang, "中可信：相似案例迁移，仍需实验验证。", "Medium confidence: transferred from similar cases and still needs experimental validation.")
    return _text(lang, "低可信：机制假设，需实验验证。", "Low confidence: mechanism-based hypothesis and needs experimental validation.")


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


def _pick_fallback_entries(normalized_text: str, knowledge_base: list[dict]) -> list[dict]:
    scored: list[tuple[int, dict]] = []
    for entry in knowledge_base:
        _, soft_score, _ = _entry_similarity(normalized_text, entry)
        scored.append((soft_score, entry))
    scored.sort(key=lambda item: item[0], reverse=True)
    positive = [entry for score, entry in scored if score > 0]
    return positive[:2]


def parse_target(target_text: str, knowledge_base: list[dict], lang: str) -> dict:
    text = target_text.strip()
    normalized = _normalize_text(text)
    if not text:
        prompt = _text(
            lang,
            "请先描述你想做什么，例如“透明传感器贴片”“组织工程支架”或“细胞负载生物墨水”。",
            "Please describe what you want to build first, such as a transparent sensor patch, a tissue-engineering scaffold, or a cell-laden bioink.",
        )
        return {
            "matched_entry": None,
            "application_type": "unknown",
            "complexity": "medium",
            "application_intent": [],
            "output_priority": [],
            "candidate_systems": [],
            "preferred_materials": [],
            "key_performance": [],
            "risk_flags": [],
            "validation_tests": [],
            "suggested_metrics": [],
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
            "case_search_terms": summarize_keywords(text, top_k=4),
            "match_mode": "empty",
            "confidence_note": _text(lang, "无输入，无法判断。", "No input, so no judgment can be made."),
        }

    exact_scored: list[tuple[int, int, dict, list[str]]] = []
    for entry in knowledge_base:
        exact_score, soft_score, matched_terms = _entry_similarity(normalized, entry)
        exact_scored.append((exact_score, soft_score, entry, matched_terms))
    exact_scored.sort(key=lambda item: (item[0], item[1]), reverse=True)

    best_exact, best_soft, best_entry, matched_terms = exact_scored[0]
    fallback_entries = _pick_fallback_entries(normalized, knowledge_base)
    prefers_natural = _contains_any(normalized, ["天然高分子", "natural polymer", "natural polymers"])
    wet_wound_like = _contains_any(normalized, ["不规则创面", "创面", "潮湿组织", "湿态", "湿润", "wet", "wound"])

    if best_exact > 0:
        mode = "exact"
        active_entries = [best_entry]
        target_name = _localized_name(best_entry, lang)
        exact_lines = [
            _text(lang, f"知识库明确命中目标类别：{target_name}。", f"Knowledge-base target hit: {target_name}."),
        ]
        if wet_wound_like and "贴片" in target_name:
            exact_lines.append(
                _text(
                    lang,
                    "结合输入描述，这一目标更接近湿态创面环境下的功能性贴片，而不是单纯的结构打印件。",
                    "Based on the description, this goal is closer to a functional patch for wet wound environments than to a purely structural printed object.",
                )
            )
        similar_lines: list[str] = []
    else:
        mode = "fallback"
        active_entries = fallback_entries or [entry for _, _, entry, _ in exact_scored[:2]]
        names = [_localized_name(entry, lang) for entry in active_entries]
        target_name = _text(lang, "探索性推断目标", "Exploratory inferred target")
        exact_lines = [
            _text(
                lang,
                "未找到完全匹配词条，以下为基于相似规则和材料机制的探索性推断。",
                "No exact target entry was found. The following output is exploratory reasoning based on similar rules and material mechanisms.",
            )
        ]
        similar_lines = [
            _text(
                lang,
                f"相似案例/相似目标类别更接近：{'、'.join(names[:2])}。",
                f"The closest similar target categories are: {', '.join(names[:2])}.",
            )
        ]

    intent = _merge_unique([_pick_localized(entry, "application_intent", lang) for entry in active_entries], limit=2)
    core_requirements = _merge_unique([_pick_localized(entry, "required_material_features", lang) for entry in active_entries], limit=4)
    prep_requirements = _merge_unique([_pick_localized(entry, "printing_related_requirements", lang) for entry in active_entries], limit=4)
    preferred_materials = _merge_unique([_pick_localized(entry, "preferred_material_classes", lang) for entry in active_entries], limit=6)
    display_materials = [_format_material_name(item, lang) for item in preferred_materials]
    risk_flags = _merge_unique([_pick_localized(entry, "risk_flags", lang) for entry in active_entries], limit=4)
    validation_tests = _merge_unique([_pick_localized(entry, "minimal_validation_tests", lang) for entry in active_entries], limit=5)
    priorities = _merge_unique([_pick_localized(entry, "output_priority", lang) for entry in active_entries], limit=3)
    case_search_keywords = _merge_unique([[str(item) for item in entry.get("case_search_keywords", []) if str(item).strip()] for entry in active_entries], limit=6)

    auxiliary_requirements = [item for item in prep_requirements if item not in core_requirements][:3]
    mechanism_hypothesis = []
    if mode == "fallback":
        if core_requirements:
            mechanism_hypothesis.append(
                _text(
                    lang,
                    f"基于相似目标迁移，当前目标大概率仍需要优先关注：{'；'.join(core_requirements[:3])}。",
                    f"Based on similar-target transfer, this target likely still needs: {'; '.join(core_requirements[:3])}.",
                )
            )
        if prep_requirements:
            mechanism_hypothesis.append(
                _text(
                    lang,
                    f"从制备与验证角度看，可先按这些要求理解问题：{'；'.join(prep_requirements[:3])}。",
                    f"From a fabrication and validation perspective, the target can first be interpreted through: {'; '.join(prep_requirements[:3])}.",
                )
            )

    category_lines = exact_lines + similar_lines + [_build_confidence(mode, len(active_entries), lang)]

    requirement_lines: list[str] = []
    if core_requirements:
        prefix = "知识库明确命中的核心功能需求" if mode == "exact" else "相似案例推断的核心功能需求"
        explained_requirements = [_explain_requirement(item, lang) for item in core_requirements[:4]]
        requirement_lines.append(_text(lang, f"{prefix}：{'；'.join(explained_requirements)}。", f"{prefix}: {'; '.join(core_requirements[:4])}."))
    if core_requirements:
        bridge_text = _material_bridge(core_requirements, lang)
        if prefers_natural and lang == "zh":
            bridge_text += " 同时，结合输入偏好，材料起点宜尽量落在天然高分子或天然高分子复合体系。"
        requirement_lines.append(bridge_text)
    if validation_tests or prep_requirements or auxiliary_requirements:
        support_chunks: list[str] = []
        if auxiliary_requirements:
            support_chunks.append(_text(lang, f"辅助需求包括：{_short_join(auxiliary_requirements, 3)}", f"Auxiliary needs: {_short_join(auxiliary_requirements, 3)}"))
        prep_lines = validation_tests[:3] or prep_requirements[:3]
        if prep_lines:
            support_chunks.append(_text(lang, f"制备/验证时可先关注：{_short_join(prep_lines, 3)}", f"Preparation/validation can start from: {_short_join(prep_lines, 3)}"))
        if support_chunks:
            requirement_lines.append("；".join(support_chunks) + "。")
    requirement_lines.extend(mechanism_hypothesis[:1])

    candidate_lines: list[str] = []
    selected_materials = display_materials[:4]
    if display_materials:
        prefix = "知识库推荐的候选材料方向" if mode == "exact" else "相似案例迁移得到的候选材料方向"
        if prefers_natural and lang == "zh":
            natural_first = [item for item in display_materials if any(token in item for token in ["壳聚糖", "海藻酸", "明胶", "透明质酸"])]
            selected_materials = (natural_first or display_materials)[:4]
            candidate_lines.append(f"{prefix}：{'、'.join(selected_materials)}。")
        else:
            candidate_lines.append(_text(lang, f"{prefix}：{'、'.join(selected_materials)}。", f"{prefix}: {', '.join(selected_materials)}."))
    if selected_materials and lang == "zh":
        rationale_map = {
            material.split("可作为候选，主要因为它", 1)[0]: material.split("可作为候选，主要因为它", 1)[1].rstrip("。")
            for material in _material_rationale_lines(selected_materials, lang)
            if "可作为候选，主要因为它" in material
        }
        rationale_parts = []
        for material in selected_materials[:3]:
            reason = rationale_map.get(material)
            if reason:
                rationale_parts.append(f"{material}对应{reason}")
        if wet_wound_like:
            intro = "若当前重点是湿态贴附、吸液和创面适形性，可优先从这些天然高分子方向中筛选"
        else:
            intro = "这些候选之所以值得优先考虑，主要是因为"
        if rationale_parts:
            candidate_lines.append(f"{intro}：{'；'.join(rationale_parts)}。")
    elif selected_materials and wet_wound_like and lang == "zh":
        candidate_lines.append("如果当前重点是湿态贴附、吸液和创面适形性，可优先从上述候选体系中筛选，再决定是否需要进一步做功能复合。")
    if risk_flags:
        candidate_lines.append(_text(lang, f"需要实验验证的部分：{'；'.join(risk_flags[:3])}。", f"Still needs experimental validation: {'; '.join(risk_flags[:3])}."))

    confidence_note = _build_confidence(mode, len(active_entries), lang)
    current_judgment = category_lines
    inferred_requirements = core_requirements + [item for item in auxiliary_requirements if item not in core_requirements]

    return {
        "matched_entry": best_entry if mode == "exact" else None,
        "application_type": _localized_name(best_entry, lang) if mode == "exact" else target_name,
        "complexity": str(best_entry.get("complexity", "medium")) if mode == "exact" else "medium",
        "application_intent": intent,
        "output_priority": priorities,
        "candidate_systems": display_materials,
        "preferred_materials": display_materials,
        "key_performance": prep_requirements,
        "risk_flags": risk_flags,
        "validation_tests": validation_tests,
        "suggested_metrics": prep_requirements,
        "current_judgment": current_judgment,
        "basis": similar_lines,
        "next_step": validation_tests,
        "required_data": [
            _text(lang, "需要实验验证的部分请结合文献、初步打印观察或流变结果再确认。", "Validate the uncertain parts with literature, preliminary printing observations, or rheology results."),
            confidence_note,
        ],
        "identified_result": category_lines,
        "inferred_requirements": requirement_lines,
        "recommendations": candidate_lines,
        "main_risks": risk_flags,
        "literature_guidance": [
            _text(
                lang,
                "推荐文献检索式仅提供可复制关键词组合，不生成数据库链接。",
                "Recommended literature strings are copyable keyword combinations only and do not generate database links.",
            ),
            confidence_note,
        ],
        "minimal_validation": validation_tests,
        "case_search_terms": case_search_keywords or summarize_keywords(text, top_k=4),
        "match_mode": mode,
        "confidence_note": confidence_note,
    }


def summarize_keywords(text: str, top_k: int = 5) -> list[str]:
    tokens = [token.strip(" ,.;:()[]").lower() for token in text.split()]
    tokens = [token for token in tokens if token]
    return [item[0] for item in Counter(tokens).most_common(top_k)]
