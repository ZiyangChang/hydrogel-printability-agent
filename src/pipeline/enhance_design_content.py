from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DEFAULT_CASES = Path("data") / "literature_cases.csv"
DEFAULT_REVIEWS = Path("outputs") / "review_evidence.csv"
DEFAULT_TARGET_OUTPUT = Path("data") / "target_requirements_zh_en.json"
DEFAULT_MATERIAL_OUTPUT = Path("data") / "material_rules_zh_en.json"
DEFAULT_REPORT_OUTPUT = Path("outputs") / "full_text_fields_needed.txt"

TARGET_ZH = {
    "tissue engineering": "组织工程",
    "scaffold": "支架成形",
    "bioink": "细胞负载生物墨水",
    "wound dressing": "创伤敷料",
    "drug delivery": "药物递送",
    "fine filament": "细线/高精度线条",
    "unspecified extrusion hydrogel application": "通用挤出式水凝胶应用",
}

MATERIAL_ZH = {
    "alginate": "海藻酸盐类体系",
    "gelatin": "明胶类体系",
    "GelMA": "GelMA/光交联体系",
    "chitosan": "壳聚糖体系",
    "hyaluronic acid": "透明质酸体系",
    "collagen": "胶原体系",
    "PVA": "PVA物理复合体系",
    "PEG": "PEG复合体系",
    "cellulose": "纤维素增稠/复合体系",
    "nanoclay": "纳米黏土增强体系",
    "hydroxyapatite": "羟基磷灰石复合体系",
    "silk fibroin": "丝素蛋白体系",
    "Pluronic F127": "Pluronic暂态支撑体系",
    "unspecified hydrogel": "通用复合水凝胶",
}

APP_FEATURES = {
    "tissue engineering": {
        "required_material_features_zh": ["打印后结构稳定", "细胞友好", "温和交联", "基础形状保持"],
        "required_material_features_en": ["post-print structural stability", "cell compatibility", "mild crosslinking", "baseline shape retention"],
        "recommended_low_cost_tests_zh": ["先做单线连续性和 2 层堆高，确认基础成形后再评估细胞负载。", "若目标结构较厚，再补 3x3 网格和短跨距支撑测试。"] ,
        "recommended_low_cost_tests_en": ["Run single-line continuity and 2-layer stacking before adding cells.", "If the target is thicker or multilayered, add a 3x3 grid and short-span support test."],
        "discouraged_material_classes_zh": ["仅靠后固化才能勉强成形的弱预凝胶体系"],
        "discouraged_material_classes_en": ["weak pre-gel systems that rely almost entirely on post-curing"],
    },
    "scaffold": {
        "required_material_features_zh": ["孔隙保真", "层间支撑", "连续成丝", "成形后不明显塌陷"],
        "required_material_features_en": ["pore fidelity", "interlayer support", "continuous filament formation", "limited post-deposition collapse"],
        "recommended_low_cost_tests_zh": ["优先做单线、4 层堆高和 3x3 小网格。", "若计划做复杂孔隙结构，再补转角和小跨度桥接测试。"] ,
        "recommended_low_cost_tests_en": ["Start with single-line, 4-layer stacking, and a 3x3 mini-grid.", "If complex pore geometry is planned, add corner and short-bridge tests."],
        "discouraged_material_classes_zh": ["沉积后立即铺展或完全依赖支撑浴的体系"],
        "discouraged_material_classes_en": ["systems that spread immediately after deposition or rely entirely on a support bath"],
    },
    "bioink": {
        "required_material_features_zh": ["低损伤挤出", "较快恢复", "温和交联", "低压即可连续挤出"],
        "required_material_features_en": ["low-damage extrusion", "fast recovery", "mild crosslinking", "continuous extrusion at low pressure"],
        "recommended_low_cost_tests_zh": ["先在无细胞条件下做低压单线连续性测试。", "确认能在低压下成丝后，再进入细胞负载验证。"] ,
        "recommended_low_cost_tests_en": ["First validate single-line continuity under low pressure without cells.", "Only move to cell-laden tests after low-pressure filament formation is stable."],
        "discouraged_material_classes_zh": ["必须高压挤出的体系", "明显堵头或剪切损伤风险高的体系"],
        "discouraged_material_classes_en": ["systems that require high pressure", "systems with obvious clogging or shear-damage risk"],
    },
    "wound dressing": {
        "required_material_features_zh": ["表面覆盖后保持整体结构", "吸液和抗菌/止血功能兼顾", "较柔顺但不完全流淌"],
        "required_material_features_en": ["maintains overall structure after deposition", "balances fluid handling with antibacterial or hemostatic function", "conformal but not fully flowing"],
        "recommended_low_cost_tests_zh": ["先做图案保真和吸液后形状稳定性测试。", "若追求多功能敷料，再补压缩后回复或粘附行为观察。"] ,
        "recommended_low_cost_tests_en": ["Start with pattern fidelity and post-swelling shape stability tests.", "If multifunctionality matters, add recovery or adhesion observations."],
        "discouraged_material_classes_zh": ["湿态下迅速失稳的体系"],
        "discouraged_material_classes_en": ["systems that lose stability rapidly in the wet state"],
    },
    "drug delivery": {
        "required_material_features_zh": ["结构完整性", "载药均匀性", "释放行为可调"],
        "required_material_features_en": ["structural integrity", "drug-loading uniformity", "tunable release behavior"],
        "recommended_low_cost_tests_zh": ["先确认基础成形，再做吸胀和初步释放测试。"] ,
        "recommended_low_cost_tests_en": ["Confirm basic print fidelity first, then add swelling and early release tests."],
        "discouraged_material_classes_zh": ["沉积后变形严重、难以保持载药结构的体系"],
        "discouraged_material_classes_en": ["systems that deform strongly after deposition and cannot preserve the loaded structure"],
    },
    "fine filament": {
        "required_material_features_zh": ["低线宽扩展", "转角保真", "起挤稳定", "不易拉丝拖尾"],
        "required_material_features_en": ["minimal line broadening", "corner fidelity", "stable start-up", "limited tailing or stringing"],
        "recommended_low_cost_tests_zh": ["优先做单线、90 度转角和短路径重复起停测试。"] ,
        "recommended_low_cost_tests_en": ["Prioritize single-line, 90-degree corner, and repeated start-stop path tests."],
        "discouraged_material_classes_zh": ["高固含导致明显堵头的体系", "沉积后快速铺展的体系"],
        "discouraged_material_classes_en": ["systems that clog under higher solids", "systems that spread rapidly after deposition"],
    },
    "unspecified extrusion hydrogel application": {
        "required_material_features_zh": ["连续挤出", "基础形状保持", "可继续优化参数"],
        "required_material_features_en": ["continuous extrusion", "baseline shape retention", "room for parameter optimization"],
        "recommended_low_cost_tests_zh": ["先做单线和 3x3 小网格，用最小成本判断是否值得继续。"] ,
        "recommended_low_cost_tests_en": ["Start with a single-line and a 3x3 mini-grid to decide whether the material deserves further work."],
        "discouraged_material_classes_zh": ["完全没有成形证据且参数窗口未知的体系"],
        "discouraged_material_classes_en": ["systems with no shape-retention evidence and an unknown parameter window"],
    },
}


def load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def dump_json(data: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def split_tags(raw: str) -> list[str]:
    return [item.strip() for item in (raw or "").split(",") if item.strip()]


def find_all(pattern: str, text: str) -> list[str]:
    matches = re.findall(pattern, text, flags=re.IGNORECASE)
    if not matches:
        return []
    values: list[str] = []
    for match in matches:
        if isinstance(match, tuple):
            values.append(" ".join(part for part in match if part).strip())
        else:
            values.append(str(match).strip())
    seen: set[str] = set()
    unique: list[str] = []
    for value in values:
        key = value.lower()
        if key not in seen:
            seen.add(key)
            unique.append(value)
    return unique


def extract_numeric_fields(abstract: str) -> dict[str, str]:
    text = abstract or ""
    return {
        "formulation_numbers": "; ".join(find_all(r"(\d+(?:\.\d+)?)\s*(wt ?%|mol ?%|%)", text)),
        "temperature_c": "; ".join(find_all(r"(\d+(?:\.\d+)?)\s*(?:degrees c|°c|celsius)", text)),
        "nozzle_diameter_mm": "; ".join(find_all(r"(?:nozzle(?:'s)?(?: inner)?(?: outer)? diameter(?: was fixed at| was varied among| of)?|diameter)\s*(?:was fixed at|was varied among|of|=|:)?\s*(\d+(?:\.\d+)?)\s*mm", text)),
        "pressure_kpa": "; ".join(find_all(r"(\d+(?:\.\d+)?)\s*kpa", text)),
        "speed_mm_s": "; ".join(find_all(r"(\d+(?:\.\d+)?)\s*(?:mm/s|mm s-1|mm s\^-1)", text)),
        "resolution_um": "; ".join(find_all(r"(\d+(?:\.\d+)?)\s*(?:mu m|μm|um|microns?)", text)),
        "viscosity_pa_s": "; ".join(find_all(r"(\d+(?:\.\d+)?)\s*(?:pa·s|pa s|pa-s)", text)),
        "g_prime_pa": "; ".join(find_all(r"g\s*'\s*(?:~|similar to|=)?\s*(\d+(?:\.\d+)?)\s*pa", text)),
        "tan_delta": "; ".join(find_all(r"tan delta\s*(?:~|similar to|=)?\s*(\d+(?:\.\d+)?)", text)),
        "youngs_modulus_pa": "; ".join(find_all(r"young modulus\s*(?:~|similar to|=)?\s*(\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?)\s*(?:pa|kpa)", text)),
        "compressive_modulus": "; ".join(find_all(r"compressive modulus\s*(?:\(.*?\))?\s*(?:up to|=|:)?\s*(\d+(?:\.\d+)?)\s*(?:mpa|kpa|pa)", text)),
        "swelling_ratio": "; ".join(find_all(r"swelling ratio\s*(?:\(.*?\))?\s*(?:of|=|:)?\s*(\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?)", text)),
        "degradation_days": "; ".join(find_all(r"(\d+(?:\.\d+)?(?:-\d+(?:\.\d+)?)?)\s*days", text)),
        "cell_viability_percent": "; ".join(find_all(r"(\d+(?:\.\d+)?)\s*%\s*(?:cell viability|viability|hemolysis)", text)),
    }


def append_numeric_summary(case: dict[str, Any], numeric: dict[str, str]) -> tuple[str, str]:
    summary_en: list[str] = []
    summary_zh: list[str] = []
    if numeric["formulation_numbers"]:
        summary_en.append(f"formulation clues {numeric['formulation_numbers']}")
        summary_zh.append(f"配方数字线索 {numeric['formulation_numbers']}")
    if numeric["temperature_c"]:
        summary_en.append(f"temperature {numeric['temperature_c']} C")
        summary_zh.append(f"温度 {numeric['temperature_c']} C")
    if numeric["nozzle_diameter_mm"]:
        summary_en.append(f"nozzle {numeric['nozzle_diameter_mm']} mm")
        summary_zh.append(f"喷嘴 {numeric['nozzle_diameter_mm']} mm")
    if numeric["pressure_kpa"]:
        summary_en.append(f"pressure {numeric['pressure_kpa']} kPa")
        summary_zh.append(f"压力 {numeric['pressure_kpa']} kPa")
    if numeric["speed_mm_s"]:
        summary_en.append(f"speed {numeric['speed_mm_s']} mm/s")
        summary_zh.append(f"速度 {numeric['speed_mm_s']} mm/s")
    if numeric["viscosity_pa_s"]:
        summary_en.append(f"viscosity {numeric['viscosity_pa_s']} Pa·s")
        summary_zh.append(f"黏度 {numeric['viscosity_pa_s']} Pa·s")
    if numeric["tan_delta"]:
        summary_en.append(f"tan delta {numeric['tan_delta']}")
        summary_zh.append(f"tan delta {numeric['tan_delta']}")
    if numeric["g_prime_pa"]:
        summary_en.append(f"G' {numeric['g_prime_pa']} Pa")
        summary_zh.append(f"G' {numeric['g_prime_pa']} Pa")
    if numeric["resolution_um"]:
        summary_en.append(f"resolution {numeric['resolution_um']} μm")
        summary_zh.append(f"分辨率 {numeric['resolution_um']} μm")
    return "; ".join(summary_en), "; ".join(summary_zh)


def enrich_cases(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    enriched: list[dict[str, Any]] = []
    for row in cases:
        numeric = extract_numeric_fields(row.get("abstract", ""))
        summary_en, summary_zh = append_numeric_summary(row, numeric)
        new_row = dict(row)
        new_row.update(numeric)
        new_row["numeric_summary_en"] = summary_en
        new_row["numeric_summary_zh"] = summary_zh
        enriched.append(new_row)
    return enriched


def collect_numeric_examples(cases: list[dict[str, Any]], app: str | None = None, material: str | None = None) -> list[str]:
    examples: list[str] = []
    for row in cases:
        if app and row.get("application") != app:
            continue
        if material and material not in split_tags(row.get("material_keywords", "")):
            continue
        for field, label in [
            ("formulation_numbers", "formulation"),
            ("temperature_c", "temperature"),
            ("nozzle_diameter_mm", "nozzle"),
            ("pressure_kpa", "pressure"),
            ("speed_mm_s", "speed"),
            ("viscosity_pa_s", "viscosity"),
            ("g_prime_pa", "G'"),
            ("tan_delta", "tan delta"),
            ("resolution_um", "resolution"),
        ]:
            value = row.get(field, "")
            if value:
                examples.append(f"{label}: {value}")
    unique: list[str] = []
    seen: set[str] = set()
    for example in examples:
        key = example.lower()
        if key not in seen:
            seen.add(key)
            unique.append(example)
    return unique[:5]


def build_target_kb(cases: list[dict[str, Any]], reviews: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Counter[str]]] = defaultdict(
        lambda: {
            "materials": Counter(),
            "targets": Counter(),
            "rheology": Counter(),
        }
    )
    for row in cases:
        app = row.get("application") or "unspecified extrusion hydrogel application"
        for material in split_tags(row.get("material_keywords", "")):
            grouped[app]["materials"][material] += 1
        for target in split_tags(row.get("target_keywords", "")):
            grouped[app]["targets"][target] += 1
        for rheology in split_tags(row.get("rheology_signals", "")):
            grouped[app]["rheology"][rheology] += 1

    for row in reviews:
        for app in split_tags(row.get("target_signals", "")) or ["unspecified extrusion hydrogel application"]:
            for material in split_tags(row.get("material_signals", "")):
                grouped[app]["materials"][material] += 1
            for rheology in split_tags(row.get("rheology_signals", "")):
                grouped[app]["rheology"][rheology] += 1

    ordered_apps = list(APP_FEATURES.keys())
    entries: list[dict[str, Any]] = []
    for app in ordered_apps:
        info = APP_FEATURES[app]
        material_hits = [item for item, _ in grouped[app]["materials"].most_common(4)] or ["alginate", "gelatin", "GelMA"]
        target_hits = [item for item, _ in grouped[app]["targets"].most_common(5)]
        rheology_hits = [item for item, _ in grouped[app]["rheology"].most_common(4)]
        numeric_examples = collect_numeric_examples(cases, app=app)
        recommended_metrics_en = []
        recommended_metrics_zh = []
        if app in {"scaffold", "tissue engineering"}:
            recommended_metrics_en.extend(["line-width deviation", "stackability", "pore fidelity"])
            recommended_metrics_zh.extend(["线宽偏差", "堆高保持", "孔隙保真"])
        if app == "bioink":
            recommended_metrics_en.extend(["extrudability at low pressure", "recovery ratio", "post-print cell viability"])
            recommended_metrics_zh.extend(["低压可挤出性", "恢复率", "打印后细胞活率"])
        if app == "fine filament":
            recommended_metrics_en.extend(["single-line width", "corner fidelity", "start-stop stability"])
            recommended_metrics_zh.extend(["单线宽度", "转角保真", "起停稳定性"])
        if app not in {"scaffold", "tissue engineering", "bioink", "fine filament"}:
            recommended_metrics_en.extend(["shape fidelity", "stability after deposition"])
            recommended_metrics_zh.extend(["形状保真", "沉积后稳定性"])

        entries.append(
            {
                "application_type": app,
                "name_zh": TARGET_ZH.get(app, app),
                "name_en": app,
                "complexity": {
                    "bioink": "very_high",
                    "fine filament": "high",
                    "tissue engineering": "high",
                    "scaffold": "high",
                }.get(app, "medium"),
                "keywords": [app] + target_hits,
                "recommended_systems_zh": [MATERIAL_ZH.get(item, item) for item in material_hits],
                "recommended_systems_en": material_hits,
                "key_performance_zh": info["required_material_features_zh"][:3],
                "key_performance_en": info["required_material_features_en"][:3],
                "suggested_metrics_zh": recommended_metrics_zh,
                "suggested_metrics_en": recommended_metrics_en,
                "required_material_features_zh": info["required_material_features_zh"],
                "required_material_features_en": info["required_material_features_en"],
                "required_rheology_features_zh": [
                    {
                        "shear-thinning": "明显剪切变稀，保证挤出时阻力下降",
                        "recovery": "沉积后较快恢复，减少塌陷或铺展",
                        "viscoelasticity": "具备可支撑的黏弹响应而不是纯流体行为",
                        "yield stress": "具有一定屈服应力，限制线条扩展",
                    }.get(item, item)
                    for item in rheology_hits
                ],
                "required_rheology_features_en": rheology_hits,
                "recommended_low_cost_tests_zh": info["recommended_low_cost_tests_zh"],
                "recommended_low_cost_tests_en": info["recommended_low_cost_tests_en"],
                "discouraged_material_classes_zh": info["discouraged_material_classes_zh"],
                "discouraged_material_classes_en": info["discouraged_material_classes_en"],
                "numeric_hints_zh": [example.replace("formulation", "配方").replace("temperature", "温度").replace("nozzle", "喷嘴").replace("pressure", "压力").replace("speed", "速度").replace("viscosity", "黏度").replace("resolution", "分辨率") for example in numeric_examples],
                "numeric_hints_en": numeric_examples,
            }
        )
    return entries


def build_material_kb(cases: list[dict[str, Any]], reviews: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Counter[str]]] = defaultdict(
        lambda: {
            "applications": Counter(),
            "rheology": Counter(),
            "advantages": Counter(),
            "risks": Counter(),
        }
    )

    for row in cases:
        materials = split_tags(row.get("material_keywords", "")) or ["unspecified hydrogel"]
        app = row.get("application") or "unspecified extrusion hydrogel application"
        for material in materials:
            grouped[material]["applications"][app] += 1
            for signal in split_tags(row.get("rheology_signals", "")):
                grouped[material]["rheology"][signal] += 1
            if row.get("observed_advantage"):
                grouped[material]["advantages"][row["observed_advantage"]] += 1
            if row.get("observed_risk"):
                grouped[material]["risks"][row["observed_risk"]] += 1

    for row in reviews:
        materials = split_tags(row.get("material_signals", "")) or ["unspecified hydrogel"]
        apps = split_tags(row.get("target_signals", "")) or ["unspecified extrusion hydrogel application"]
        rheology = split_tags(row.get("rheology_signals", ""))
        for material in materials:
            for app in apps:
                grouped[material]["applications"][app] += 1
            for signal in rheology:
                grouped[material]["rheology"][signal] += 1

    entries: list[dict[str, Any]] = []
    for material in sorted(grouped.keys(), key=str.lower):
        app_hits = [item for item, _ in grouped[material]["applications"].most_common(3)]
        rheology_hits = [item for item, _ in grouped[material]["rheology"].most_common(3)]
        strengths_en = []
        if "shear-thinning" in rheology_hits:
            strengths_en.append("often appears with usable shear-thinning behavior")
        if "recovery" in rheology_hits:
            strengths_en.append("has literature signals for recovery after shear")
        if not strengths_en:
            strengths_en.append("appears repeatedly in extrusion-hydrogel case literature")

        strengths_zh = [
            "文献中多次出现，可作为挤出式水凝胶候选体系",
        ]
        if "shear-thinning" in rheology_hits:
            strengths_zh.append("摘要中常出现剪切变稀信号")
        if "recovery" in rheology_hits:
            strengths_zh.append("摘要中出现剪切后恢复或自支撑信号")

        risks_en = []
        risk_pool = [item for item, _ in grouped[material]["risks"].most_common(4)]
        for risk in risk_pool:
            if risk and risk not in risks_en:
                risks_en.append(risk)
        if not risks_en:
            risks_en.append("Failure mode is often not explicit in the abstract and may need full-text review.")

        risks_zh = []
        for risk in risks_en:
            translated = (
                "摘要里常不直接写明失败模式，后续需要重点回看全文。"
                if "Failure mode is often not explicit" in risk
                else risk
            )
            risks_zh.append(translated)

        gate_tests_zh = []
        gate_tests_en = []
        if material in {"alginate", "gelatin", "GelMA", "chitosan"}:
            gate_tests_zh.extend(["先做单线连续性。", "再做 2 层或 4 层堆高，确认沉积后是否塌陷。"])
            gate_tests_en.extend(["Start with single-line continuity.", "Then run a 2-layer or 4-layer stackability test."])
        if material in {"alginate", "GelMA", "cellulose"}:
            gate_tests_zh.append("补一个 3x3 小网格，快速判断孔隙保真。")
            gate_tests_en.append("Add a 3x3 mini-grid to quickly judge pore fidelity.")
        if material == "unspecified hydrogel":
            gate_tests_zh = ["先补材料组成，再做最基础的单线和堆高测试。"]
            gate_tests_en = ["Clarify the material composition first, then run the most basic single-line and stack tests."]

        adjust_zh = [
            "如果门槛测试不过，不要直接扩大参数扫描，先回到配方、交联或预处理条件。",
            "如果摘要里没有数值流变证据，下一步优先补流变或低成本打印标签，而不是只凭经验调参。",
        ]
        adjust_en = [
            "If gate tests fail, do not immediately widen the parameter scan; revisit formulation, crosslinking, or preprocessing first.",
            "If the abstract lacks numerical rheology evidence, add rheology data or low-cost print labels before more tuning.",
        ]
        numeric_examples = collect_numeric_examples(cases, material=material)

        entries.append(
            {
                "category_zh": MATERIAL_ZH.get(material, material),
                "category_en": material,
                "keywords": [material],
                "strengths_zh": strengths_zh[:4],
                "strengths_en": strengths_en[:4],
                "risks_zh": risks_zh[:4],
                "risks_en": risks_en[:4],
                "bottlenecks_zh": [
                    "先判断主要问题是铺展、塌陷、堵头，还是恢复不足，再决定后续动作。",
                    "如果当前摘要看不出明确数值边界，后续必须补低成本测试或流变数据。",
                ],
                "bottlenecks_en": [
                    "Identify whether the dominant issue is spreading, collapse, clogging, or weak recovery before deciding the next move.",
                    "If the current abstract does not give numerical boundaries, add gate tests or rheology data next.",
                ],
                "pathways_zh": [
                    "先匹配相近目标，再选起始配方，而不是只凭材料名字判断。",
                    "先过门槛测试，再进入小范围压力-速度扫描。",
                    "若门槛测试不过，优先改材料状态，再谈打印参数。",
                ],
                "pathways_en": [
                    "Match the material class to a target scenario before picking the starting formulation.",
                    "Pass gate tests before entering a narrow pressure-speed scan.",
                    "If gate tests fail, change the material state before discussing print parameters.",
                ],
                "recommended_gate_tests_zh": gate_tests_zh,
                "recommended_gate_tests_en": gate_tests_en,
                "recommended_adjustment_paths_zh": adjust_zh,
                "recommended_adjustment_paths_en": adjust_en,
                "typical_targets_zh": [TARGET_ZH.get(app, app) for app in app_hits],
                "typical_targets_en": app_hits,
                "typical_rheology_zh": [
                    {
                        "shear-thinning": "剪切变稀",
                        "recovery": "剪切后恢复",
                        "viscoelasticity": "黏弹支撑",
                        "yield stress": "屈服应力",
                    }.get(item, item)
                    for item in rheology_hits
                ],
                "typical_rheology_en": rheology_hits,
                "observed_numeric_examples_zh": [example.replace("formulation", "配方").replace("temperature", "温度").replace("nozzle", "喷嘴").replace("pressure", "压力").replace("speed", "速度").replace("viscosity", "黏度").replace("resolution", "分辨率") for example in numeric_examples],
                "observed_numeric_examples_en": numeric_examples,
            }
        )
    return entries


def write_full_text_report(path: Path) -> None:
    lines = [
        "Fields that should be filled from full text rather than abstracts alone",
        "",
        "1. Precise formulation composition",
        "- Exact component percentages for every component in a multi-component bioink.",
        "- Whether the percentage is wt%, v/v, mol%, or concentration in mg/mL.",
        "",
        "2. Printing process window",
        "- Final nozzle diameter used for the best result when multiple nozzles are tested.",
        "- Pressure-speed combinations that were actually successful or unsuccessful.",
        "- Layer height, nozzle-platform gap, extrusion multiplier, and retraction settings.",
        "",
        "3. Crosslinking and curing protocol",
        "- Crosslinker concentration.",
        "- Exposure dose or curing time.",
        "- Sequence of pre-gel, in situ, and post-print curing steps.",
        "",
        "4. Rheology protocol and numerical results",
        "- Shear-rate range, amplitude sweep range, frequency, and recovery protocol.",
        "- Exact viscosity at defined shear rates, tan delta, G', G'', recovery ratio, and yield stress.",
        "",
        "5. Failure labels and success criteria",
        "- Which parameter combinations caused spreading, collapse, discontinuity, or clogging.",
        "- The exact criterion used to call a print successful.",
        "",
        "6. Biological and mechanical validation details",
        "- Cell type, cell density, viability time point, and replicate count.",
        "- Compression protocol, modulus extraction method, and swelling/degradation conditions.",
    ]
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Enhance literature cases and rebuild target/material knowledge bases with numeric clues.")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES, help="Cleaned literature cases CSV.")
    parser.add_argument("--reviews", type=Path, default=DEFAULT_REVIEWS, help="Review evidence CSV.")
    parser.add_argument("--target-output", type=Path, default=DEFAULT_TARGET_OUTPUT, help="Target KB JSON output.")
    parser.add_argument("--material-output", type=Path, default=DEFAULT_MATERIAL_OUTPUT, help="Material KB JSON output.")
    parser.add_argument("--report-output", type=Path, default=DEFAULT_REPORT_OUTPUT, help="Report of full-text-dependent fields.")
    args = parser.parse_args()

    cases = load_csv(args.cases)
    reviews = load_csv(args.reviews)
    enriched_cases = enrich_cases(cases)
    write_csv(enriched_cases, args.cases)

    target_kb = build_target_kb(enriched_cases, reviews)
    material_kb = build_material_kb(enriched_cases, reviews)
    dump_json(target_kb, args.target_output)
    dump_json(material_kb, args.material_output)
    write_full_text_report(args.report_output)

    numeric_case_count = sum(1 for row in enriched_cases if any(row.get(field) for field in [
        "formulation_numbers",
        "temperature_c",
        "nozzle_diameter_mm",
        "pressure_kpa",
        "speed_mm_s",
        "viscosity_pa_s",
        "g_prime_pa",
        "tan_delta",
        "resolution_um",
    ]))

    print("Design content enhancement summary")
    print(f"- Literature cases updated: {len(enriched_cases)}")
    print(f"- Cases with at least one numeric clue: {numeric_case_count}")
    print(f"- Target KB entries rebuilt: {len(target_kb)}")
    print(f"- Material KB entries rebuilt: {len(material_kb)}")
    print(f"- Full-text field report: {args.report_output}")


if __name__ == "__main__":
    main()
