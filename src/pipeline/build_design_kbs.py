from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DEFAULT_CASES = Path("data") / "literature_cases.csv"
DEFAULT_REVIEWS = Path("outputs") / "review_evidence.csv"
DEFAULT_TARGET_OUTPUT = Path("data") / "target_requirements_zh_en.json"
DEFAULT_MATERIAL_OUTPUT = Path("data") / "material_rules_zh_en.json"

TARGET_ZH = {
    "tissue engineering": "组织工程",
    "scaffold": "支架成形",
    "bioink": "细胞负载生物墨水",
    "wound dressing": "创伤敷料",
    "drug delivery": "药物递送",
    "fine filament": "细线/高精度线条",
    "unspecified extrusion hydrogel application": "通用挤出式水凝胶应用",
}

COMPLEXITY_MAP = {
    "fine filament": "high",
    "bioink": "very_high",
    "tissue engineering": "high",
    "scaffold": "high",
    "wound dressing": "medium",
    "drug delivery": "medium",
    "unspecified extrusion hydrogel application": "medium",
}

TARGET_PERFORMANCE = {
    "tissue engineering": {
        "zh": ["形状保持", "细胞友好性", "打印后结构稳定"],
        "en": ["shape retention", "cell compatibility", "post-print structural stability"],
        "metrics_zh": ["线宽偏差", "堆高保持", "打印后细胞活率"],
        "metrics_en": ["line-width deviation", "stackability", "post-print cell viability"],
    },
    "scaffold": {
        "zh": ["孔隙保真", "层间支撑", "连续成丝"],
        "en": ["pore fidelity", "interlayer support", "continuous filament formation"],
        "metrics_zh": ["孔隙尺寸偏差", "4层堆高", "单线连续长度"],
        "metrics_en": ["pore-size deviation", "4-layer stackability", "continuous filament length"],
    },
    "bioink": {
        "zh": ["低损伤挤出", "温和交联", "快速形状保持"],
        "en": ["low-damage extrusion", "mild crosslinking", "rapid shape retention"],
        "metrics_zh": ["低压可挤出性", "细胞存活率", "恢复率"],
        "metrics_en": ["extrudability at low pressure", "cell viability", "recovery ratio"],
    },
    "wound dressing": {
        "zh": ["柔顺铺展后成形", "吸液稳定性", "生物相容性"],
        "en": ["conformal deposition", "fluid-handling stability", "biocompatibility"],
        "metrics_zh": ["形状保真", "吸液倍率", "抗菌/止血表现"],
        "metrics_en": ["shape fidelity", "swelling ratio", "antibacterial or hemostatic response"],
    },
    "drug delivery": {
        "zh": ["结构完整性", "载药均匀性", "可控释放"],
        "en": ["structural integrity", "drug-loading uniformity", "controlled release"],
        "metrics_zh": ["成形稳定性", "载药量", "释放曲线"],
        "metrics_en": ["printing stability", "drug loading", "release profile"],
    },
    "fine filament": {
        "zh": ["低线宽扩展", "转角保真", "起挤稳定"],
        "en": ["minimal line broadening", "corner fidelity", "stable start-up"],
        "metrics_zh": ["单线宽度", "90度转角质量", "起挤延迟"],
        "metrics_en": ["single-line width", "90-degree corner quality", "start-up delay"],
    },
    "unspecified extrusion hydrogel application": {
        "zh": ["连续挤出", "基础形状保持", "可调参数窗口"],
        "en": ["continuous extrusion", "baseline shape retention", "tunable parameter window"],
        "metrics_zh": ["单线质量", "3x3小网格", "参数成功率"],
        "metrics_en": ["single-line quality", "3x3 mini-grid", "parameter success ratio"],
    },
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


def load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def split_tags(raw: str) -> list[str]:
    return [item.strip() for item in (raw or "").split(",") if item.strip()]


def dump_json(data: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def build_target_kb(cases: list[dict[str, Any]], reviews: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Counter[str] | list[str]]] = defaultdict(
        lambda: {
            "materials": Counter(),
            "rheology": Counter(),
            "targets": Counter(),
            "review_materials": Counter(),
            "review_rheology": Counter(),
        }
    )

    for row in cases:
        app = row.get("application") or "unspecified extrusion hydrogel application"
        for tag in split_tags(row.get("material_keywords", "")):
            grouped[app]["materials"][tag] += 1
        for tag in split_tags(row.get("rheology_signals", "")):
            grouped[app]["rheology"][tag] += 1
        for tag in split_tags(row.get("target_keywords", "")):
            grouped[app]["targets"][tag] += 1

    for row in reviews:
        apps = split_tags(row.get("target_signals", "")) or ["unspecified extrusion hydrogel application"]
        for app in apps:
            for tag in split_tags(row.get("material_signals", "")):
                grouped[app]["review_materials"][tag] += 1
            for tag in split_tags(row.get("rheology_signals", "")):
                grouped[app]["review_rheology"][tag] += 1

    entries: list[dict[str, Any]] = []
    ordered_apps = list(TARGET_PERFORMANCE.keys())
    for app in ordered_apps:
        counters = grouped.get(app)
        if not counters:
            counters = {
                "materials": Counter(),
                "rheology": Counter(),
                "targets": Counter(),
                "review_materials": Counter(),
                "review_rheology": Counter(),
            }
        material_candidates = list((counters["materials"] + counters["review_materials"]).keys())[:3]
        if not material_candidates:
            material_candidates = ["alginate", "gelatin", "GelMA"]
        rheology_candidates = list((counters["rheology"] + counters["review_rheology"]).keys())[:3]
        perf = TARGET_PERFORMANCE[app]
        keywords = [app] + list(counters["targets"].keys())[:5]
        keywords = [item for item in keywords if item]
        entries.append(
            {
                "application_type": app,
                "name_zh": TARGET_ZH.get(app, app),
                "name_en": app,
                "complexity": COMPLEXITY_MAP.get(app, "medium"),
                "keywords": keywords,
                "recommended_systems_zh": [MATERIAL_ZH.get(item, item) for item in material_candidates],
                "recommended_systems_en": material_candidates,
                "key_performance_zh": perf["zh"],
                "key_performance_en": perf["en"],
                "suggested_metrics_zh": perf["metrics_zh"],
                "suggested_metrics_en": perf["metrics_en"],
                "rheology_features_zh": [
                    {
                        "shear-thinning": "需要明显剪切变稀",
                        "recovery": "需要较快剪切后恢复",
                        "viscoelasticity": "需要弹性主导或至少具备可支撑的黏弹响应",
                        "yield stress": "需要一定屈服应力以限制铺展",
                    }.get(item, item)
                    for item in rheology_candidates
                ],
                "rheology_features_en": rheology_candidates,
            }
        )
    return entries


def build_material_kb(cases: list[dict[str, Any]], reviews: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Counter[str] | list[str]]] = defaultdict(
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
        rheology = split_tags(row.get("rheology_signals", ""))
        for material in materials:
            grouped[material]["applications"][app] += 1
            for signal in rheology:
                grouped[material]["rheology"][signal] += 1
            grouped[material]["advantages"][row.get("observed_advantage", "")] += 1
            grouped[material]["risks"][row.get("observed_risk", "")] += 1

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
    for material, counters in grouped.items():
        applications = [item for item, _ in counters["applications"].most_common(3)]
        rheology = [item for item, _ in counters["rheology"].most_common(3)]
        risk_texts = [item for item, _ in counters["risks"].most_common(3) if item]
        advantage_texts = [item for item, _ in counters["advantages"].most_common(2) if item]

        if not risk_texts:
            risk_texts = ["Failure mode often requires full-text review."]
        if not advantage_texts:
            advantage_texts = ["Frequently appears in extrusion-hydrogel literature."]

        bottlenecks_zh = []
        bottlenecks_en = []
        if "shear-thinning" not in rheology:
            bottlenecks_zh.append("摘要里缺少明确剪切变稀证据，建议补查全文或补做流变。")
            bottlenecks_en.append("The abstract lacks explicit shear-thinning evidence; verify by full text or rheology tests.")
        if not applications:
            bottlenecks_zh.append("尚未从当前样本中归纳出稳定应用场景。")
            bottlenecks_en.append("A stable application profile has not yet emerged from the current sample.")
        if not bottlenecks_zh:
            bottlenecks_zh = [
                "优先确认该类体系在你目标场景里更容易出现的失败模式，再决定是扫参数还是改材料。",
                "如果摘要没有给出数值流变证据，后续应补充低成本测试或流变数据。",
            ]
            bottlenecks_en = [
                "Confirm the dominant failure mode for your target scenario before deciding between parameter scans and material changes.",
                "If the abstract does not provide numerical rheology evidence, add gate tests or rheology data.",
            ]

        pathways_zh = [
            "先用当前材料类别去匹配相近目标和文献案例，再决定起始配方。",
            "优先做单线连续性、2层或4层堆高这类低成本门槛测试。",
            "若门槛测试通过，再进入小范围压力-速度参数扫描；若失败，优先回到材料设计。",
        ]
        pathways_en = [
            "Match this material class to similar targets and literature cases before picking a starting formulation.",
            "Start with low-cost gate tests such as single-line continuity and 2-layer or 4-layer stacking.",
            "If gate tests pass, continue with a narrow pressure-speed scan; if not, return to material redesign first.",
        ]

        entries.append(
            {
                "category_zh": MATERIAL_ZH.get(material, material),
                "category_en": material,
                "keywords": [material],
                "risks_zh": [text.replace("Failure mode not explicit in abstract; review full text if this case becomes important.", "摘要中未明确失败模式，必要时需回看全文。") for text in risk_texts],
                "risks_en": risk_texts,
                "bottlenecks_zh": bottlenecks_zh,
                "bottlenecks_en": bottlenecks_en,
                "pathways_zh": pathways_zh,
                "pathways_en": pathways_en,
                "typical_targets_zh": [TARGET_ZH.get(app, app) for app in applications],
                "typical_targets_en": applications,
                "typical_rheology_en": rheology,
                "evidence_summary_en": advantage_texts,
            }
        )

    entries.sort(key=lambda item: item["category_en"].lower())
    generic = next((entry for entry in entries if entry["category_en"] == "unspecified hydrogel"), None)
    if not generic:
        entries.insert(
            0,
            {
                "category_zh": "通用复合水凝胶",
                "category_en": "unspecified hydrogel",
                "keywords": ["hydrogel"],
                "risks_zh": ["当前仅能做粗分类，需补充配方、交联和目标信息。"],
                "risks_en": ["Only coarse classification is possible; add formulation, crosslinking, and target details."],
                "bottlenecks_zh": ["信息不足，无法直接给出细粒度材料建议。"],
                "bottlenecks_en": ["Information is insufficient for a fine-grained material recommendation."],
                "pathways_zh": ["先补充材料组分、交联方式和目标结构，再做类别判断。"],
                "pathways_en": ["Add material components, crosslinking mode, and target structure before category judgment."],
                "typical_targets_zh": ["通用挤出式水凝胶应用"],
                "typical_targets_en": ["unspecified extrusion hydrogel application"],
                "typical_rheology_en": [],
                "evidence_summary_en": ["Generic placeholder category."],
            },
        )
    return entries


def main() -> None:
    parser = argparse.ArgumentParser(description="Build first-pass target and material knowledge bases from literature evidence.")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES, help="Cleaned literature cases CSV.")
    parser.add_argument("--reviews", type=Path, default=DEFAULT_REVIEWS, help="Review evidence CSV.")
    parser.add_argument("--target-output", type=Path, default=DEFAULT_TARGET_OUTPUT, help="Target KB JSON output.")
    parser.add_argument("--material-output", type=Path, default=DEFAULT_MATERIAL_OUTPUT, help="Material KB JSON output.")
    args = parser.parse_args()

    cases = load_csv(args.cases)
    reviews = load_csv(args.reviews)
    target_kb = build_target_kb(cases, reviews)
    material_kb = build_material_kb(cases, reviews)

    dump_json(target_kb, args.target_output)
    dump_json(material_kb, args.material_output)

    print("Design knowledge-base build summary")
    print(f"- Target KB entries: {len(target_kb)}")
    print(f"- Material KB entries: {len(material_kb)}")
    print(f"- Target output file: {args.target_output}")
    print(f"- Material output file: {args.material_output}")


if __name__ == "__main__":
    main()
