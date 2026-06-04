from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


DEFAULT_CASES = Path("data") / "literature_cases.csv"
DEFAULT_TARGET_OUTPUT = Path("outputs") / "target_requirements_generated.json"
DEFAULT_MATERIAL_OUTPUT = Path("outputs") / "material_rules_generated.json"


APP_TEMPLATES: dict[str, dict[str, Any]] = {
    "tissue engineering": {
        "target_id": "tissue_engineering_scaffold",
        "target_name_zh": "组织工程支架",
        "target_name_en": "Tissue engineering scaffold",
        "complexity": "high",
        "natural_queries_zh": [
            "我想做组织工程支架",
            "我想打印一个细胞支架",
            "想做有孔结构的水凝胶支架",
        ],
        "natural_queries_en": [
            "I want a tissue engineering scaffold",
            "I want to print a cell scaffold",
            "I need a porous hydrogel scaffold",
        ],
        "aliases": ["组织工程", "支架", "scaffold", "tissue engineering"],
        "application_intent_zh": ["构建兼顾形状保持、生物相容性和结构支撑的三维支架。"],
        "application_intent_en": ["Build a 3D scaffold balancing shape retention, biocompatibility, and structural support."],
        "required_material_features_zh": ["生物相容性", "沉积后结构保持", "连续成丝", "孔结构保真"],
        "required_material_features_en": ["biocompatibility", "post-deposition stability", "continuous filament formation", "pore fidelity"],
        "printing_related_requirements_zh": ["单道连续", "网格孔不明显闭合", "层间堆叠后不塌陷"],
        "printing_related_requirements_en": ["continuous single-line deposition", "limited pore closure in grids", "no obvious collapse after stacking"],
        "minimal_validation_tests_zh": ["单道连续性", "小网格孔保持", "层间堆叠测试", "基础流变筛查"],
        "minimal_validation_tests_en": ["single-line continuity", "mini-grid pore retention", "stacking test", "basic rheology screening"],
        "output_priority_zh": ["先判断是否具备基础成形能力", "再匹配材料体系和案例", "最后安排验证实验"],
        "output_priority_en": ["first judge baseline printability", "then match material systems and cases", "finally schedule validation"],
    },
    "scaffold": {
        "target_id": "scaffold_printing",
        "target_name_zh": "支架成形",
        "target_name_en": "Scaffold printing",
        "complexity": "high",
        "natural_queries_zh": ["我想做打印支架", "想做小孔支架结构", "我需要网格支架成形"],
        "natural_queries_en": ["I want a printed scaffold", "I need a porous scaffold", "I need a lattice scaffold"],
        "aliases": ["支架", "scaffold", "grid scaffold", "porous scaffold"],
        "application_intent_zh": ["构建具有清晰孔隙和层间支撑能力的打印支架。"],
        "application_intent_en": ["Build a printed scaffold with clear pores and interlayer support."],
        "required_material_features_zh": ["孔隙保真", "层间支撑", "连续成丝", "沉积后不明显塌陷"],
        "required_material_features_en": ["pore fidelity", "interlayer support", "continuous filament formation", "limited collapse after deposition"],
        "printing_related_requirements_zh": ["转角和网格边界清晰", "单道线宽可控", "多层后仍保持外形"],
        "printing_related_requirements_en": ["clear corners and grid boundaries", "controllable line width", "shape retained after multilayer printing"],
        "minimal_validation_tests_zh": ["单道线宽观察", "3x3网格", "4层堆叠", "必要时补流变"],
        "minimal_validation_tests_en": ["single-line width check", "3x3 grid", "4-layer stacking", "add rheology if needed"],
        "output_priority_zh": ["先判断孔隙和层间支撑", "再比较材料方向", "最后缩小参数窗口"],
        "output_priority_en": ["first judge pore fidelity and support", "then compare material directions", "finally narrow the parameter window"],
    },
    "bioink": {
        "target_id": "cell_laden_bioink",
        "target_name_zh": "细胞负载生物墨水",
        "target_name_en": "Cell-laden bioink",
        "complexity": "high",
        "natural_queries_zh": ["我想做细胞负载生物墨水", "想把细胞混进水凝胶里打印", "我需要一个bioink"],
        "natural_queries_en": ["I want a cell-laden bioink", "I want to print cells in a hydrogel", "I need a bioink"],
        "aliases": ["bioink", "细胞负载", "cell-laden", "bioprinting ink"],
        "application_intent_zh": ["构建兼顾成形性与细胞友好性的挤出式生物墨水。"],
        "application_intent_en": ["Build an extrusion bioink balancing printability and cytocompatibility."],
        "required_material_features_zh": ["低损伤挤出", "温和交联", "较快恢复", "低压连续出丝"],
        "required_material_features_en": ["low-damage extrusion", "mild crosslinking", "fast recovery", "continuous extrusion at low pressure"],
        "printing_related_requirements_zh": ["低压稳定出丝", "沉积后不明显塌陷", "与细胞活性兼容"],
        "printing_related_requirements_en": ["stable extrusion at low pressure", "limited collapse after deposition", "compatible with cell viability"],
        "minimal_validation_tests_zh": ["无细胞先做单道与网格", "筛查压力和喷嘴温和性", "再做细胞活性验证"],
        "minimal_validation_tests_en": ["run single-line and grid tests without cells first", "screen pressure and nozzle gentleness", "then validate cell viability"],
        "output_priority_zh": ["先确认无细胞状态下能成形", "再判断细胞友好性", "最后进入复杂结构验证"],
        "output_priority_en": ["first confirm shaping without cells", "then judge cytocompatibility", "finally move to complex structures"],
    },
    "wound dressing": {
        "target_id": "hemostatic_anti_inflammatory_patch",
        "target_name_zh": "止血/抗炎贴片",
        "target_name_en": "Hemostatic or anti-inflammatory patch",
        "complexity": "medium",
        "natural_queries_zh": ["我想做止血贴片", "想做抗炎水凝胶敷料", "做一个伤口修复贴片"],
        "natural_queries_en": ["I want a hemostatic patch", "I want an anti-inflammatory hydrogel dressing", "I need a wound-repair patch"],
        "aliases": ["止血", "抗炎", "敷料", "伤口", "贴片", "dressing", "wound patch"],
        "application_intent_zh": ["构建适合湿态组织环境的功能性敷料或贴片。"],
        "application_intent_en": ["Build a functional dressing or patch for wet-tissue environments."],
        "required_material_features_zh": ["湿态贴附能力", "吸液/保湿能力", "生物相容性", "适度柔软和结构稳定"],
        "required_material_features_en": ["wet-state adhesion", "fluid uptake and moisture retention", "biocompatibility", "moderate softness with structural stability"],
        "printing_related_requirements_zh": ["薄片或图案化成形", "湿态下轮廓不快速失稳", "功能组分加入后仍可成形"],
        "printing_related_requirements_en": ["sheet or patterned forming", "limited outline loss in wet state", "printability retained after functional additives"],
        "minimal_validation_tests_zh": ["成膜/成胶观察", "湿态贴附初筛", "吸液或溶胀测试", "单道或薄片打印"],
        "minimal_validation_tests_en": ["observe film or gel formation", "screen wet-state adhesion", "run uptake or swelling tests", "try single-line or sheet-form printing"],
        "output_priority_zh": ["先判断3D打印是否必要", "再选择功能材料方向", "最后安排低成本功能验证"],
        "output_priority_en": ["first judge whether 3D printing is necessary", "then choose functional material directions", "finally schedule low-cost validation"],
    },
    "drug delivery": {
        "target_id": "drug_delivery_patch_or_carrier",
        "target_name_zh": "药物递送贴片/载体",
        "target_name_en": "Drug-delivery patch or carrier",
        "complexity": "medium",
        "natural_queries_zh": ["我想做药物递送水凝胶", "想做缓释贴片", "我需要一个载药水凝胶"],
        "natural_queries_en": ["I want a drug-delivery hydrogel", "I need a sustained-release patch", "I need a drug-loaded hydrogel carrier"],
        "aliases": ["药物递送", "缓释", "载药", "drug delivery", "release hydrogel"],
        "application_intent_zh": ["构建兼顾载药、释放和结构保持的水凝胶载体。"],
        "application_intent_en": ["Build a hydrogel carrier balancing drug loading, release, and structural integrity."],
        "required_material_features_zh": ["载药均匀性", "结构完整性", "释放行为可调", "温和制备条件"],
        "required_material_features_en": ["loading uniformity", "structural integrity", "tunable release behavior", "mild preparation conditions"],
        "printing_related_requirements_zh": ["载药后仍可成形", "打印前后结构稳定", "溶胀后不立即失稳"],
        "printing_related_requirements_en": ["maintain formability after loading", "structure remains stable before and after printing", "no immediate failure after swelling"],
        "minimal_validation_tests_zh": ["成胶与溶胀测试", "载药前后流动性比较", "初步释放曲线", "打印前后形状保持"],
        "minimal_validation_tests_en": ["gelation and swelling tests", "compare flow before and after loading", "generate a preliminary release curve", "compare shape retention before and after printing"],
        "output_priority_zh": ["先确认载药与释放逻辑", "再判断打印是否带来结构价值", "最后安排释放和成形验证"],
        "output_priority_en": ["first confirm loading and release logic", "then judge whether printing adds structural value", "finally validate release and shaping"],
    },
    "fine filament": {
        "target_id": "fine_filament_printing",
        "target_name_zh": "细线/高精度成形",
        "target_name_en": "Fine filament printing",
        "complexity": "high",
        "natural_queries_zh": ["我想打印细线条", "想做高精度线条成形", "我需要细丝打印"],
        "natural_queries_en": ["I want to print fine filaments", "I need high-precision line printing", "I need fine-strand deposition"],
        "aliases": ["细线", "高精度", "fine filament", "corner fidelity"],
        "application_intent_zh": ["构建低线宽扩展、转角清晰、起停稳定的细线打印结果。"],
        "application_intent_en": ["Build fine printed lines with limited broadening, clear corners, and stable start-stop behavior."],
        "required_material_features_zh": ["低线宽扩展", "转角保真", "起挤稳定", "不易拉丝拖尾"],
        "required_material_features_en": ["minimal line broadening", "corner fidelity", "stable start-up", "limited tailing or stringing"],
        "printing_related_requirements_zh": ["单道宽度可控", "转角不明显变圆", "重复起停后仍连续"],
        "printing_related_requirements_en": ["controllable single-line width", "limited corner rounding", "continuous deposition after repeated starts and stops"],
        "minimal_validation_tests_zh": ["单道打印", "90度转角", "重复起停路径", "必要时补流变"],
        "minimal_validation_tests_en": ["single-line printing", "90-degree corner test", "repeated start-stop paths", "add rheology if needed"],
        "output_priority_zh": ["先看线宽和转角", "再判断材料还是参数是主问题", "最后缩小参数窗口"],
        "output_priority_en": ["first check line width and corners", "then decide whether material or parameters dominate", "finally narrow the parameter window"],
    },
    "unspecified extrusion hydrogel application": {
        "target_id": "generic_extrusion_hydrogel",
        "target_name_zh": "通用挤出式水凝胶应用",
        "target_name_en": "Generic extrusion hydrogel application",
        "complexity": "medium",
        "natural_queries_zh": ["我想做一个可打印水凝胶", "先看看这个水凝胶能不能打", "我想试试挤出打印"],
        "natural_queries_en": ["I want a printable hydrogel", "I want to see whether this hydrogel can print", "I want to try extrusion printing"],
        "aliases": ["挤出式水凝胶", "printable hydrogel", "extrusion hydrogel"],
        "application_intent_zh": ["作为通用挤出式打印起点，先判断是否具备继续优化的基础。"],
        "application_intent_en": ["Use as a generic extrusion-printing starting point to judge whether further optimization is worthwhile."],
        "required_material_features_zh": ["连续挤出", "基础形状保持", "可继续优化参数"],
        "required_material_features_en": ["continuous extrusion", "baseline shape retention", "room for parameter optimization"],
        "printing_related_requirements_zh": ["单道能连续", "简单网格能成形", "参数变化后有可观察差异"],
        "printing_related_requirements_en": ["continuous single-line deposition", "simple grid formation", "observable differences after parameter changes"],
        "minimal_validation_tests_zh": ["单道测试", "3x3小网格", "低成本流变筛查"],
        "minimal_validation_tests_en": ["single-line test", "3x3 mini-grid", "low-cost rheology screening"],
        "output_priority_zh": ["先做最基础成形筛查", "再缩小方向", "最后决定是否继续优化"],
        "output_priority_en": ["first run baseline printability screening", "then narrow directions", "finally decide whether to keep optimizing"],
    },
}


APP_ZH = {key: value["target_name_zh"] for key, value in APP_TEMPLATES.items()}
APP_EN = {key: value["target_name_en"] for key, value in APP_TEMPLATES.items()}

MATERIAL_TEMPLATES: dict[str, dict[str, Any]] = {
    "alginate": {
        "material_class_id": "alginate_based",
        "name_zh": "海藻酸盐基水凝胶",
        "name_en": "Alginate-based hydrogel",
        "class_type_zh": "天然多糖水凝胶",
        "class_type_en": "natural polysaccharide hydrogel",
        "aliases": ["alginate", "sodium alginate", "海藻酸钠"],
        "mechanism_summary_zh": ["可通过离子交联较快建立结构支撑，是常见的挤出式水凝胶基体。"],
        "mechanism_summary_en": ["Ionic crosslinking can rapidly provide structural support, making alginate a common extrusion-hydrogel matrix."],
    },
    "gelatin": {
        "material_class_id": "gelatin_based",
        "name_zh": "明胶基水凝胶",
        "name_en": "Gelatin-based hydrogel",
        "class_type_zh": "天然蛋白水凝胶",
        "class_type_en": "natural protein hydrogel",
        "aliases": ["gelatin", "明胶"],
        "mechanism_summary_zh": ["明胶提供温敏增稠和一定生物来源特征，常用于改善初始成形与细胞相容性叙述。"],
        "mechanism_summary_en": ["Gelatin provides thermoresponsive thickening and a biologically derived component, often helping early-stage shaping and cell-related narratives."],
    },
    "GelMA": {
        "material_class_id": "gelma",
        "name_zh": "GelMA水凝胶",
        "name_en": "GelMA hydrogel",
        "class_type_zh": "光交联明胶衍生水凝胶",
        "class_type_en": "photo-crosslinkable gelatin-derived hydrogel",
        "aliases": ["gelma", "gelatin methacryloyl", "甲基丙烯酰化明胶"],
        "mechanism_summary_zh": ["GelMA结合了明胶的细胞黏附特征与光交联能力，常见于生物打印场景。"],
        "mechanism_summary_en": ["GelMA combines gelatin-like cell adhesion with photocrosslinkability and is common in bioprinting contexts."],
    },
    "chitosan": {
        "material_class_id": "chitosan_based",
        "name_zh": "壳聚糖基水凝胶",
        "name_en": "Chitosan-based hydrogel",
        "class_type_zh": "天然多糖水凝胶",
        "class_type_en": "natural polysaccharide hydrogel",
        "aliases": ["chitosan", "CS", "壳聚糖"],
        "mechanism_summary_zh": ["壳聚糖具有一定功能材料背景，常用于抗菌、止血和伤口修复相关方向。"],
        "mechanism_summary_en": ["Chitosan has a function-oriented background and often appears in antibacterial, hemostatic, and wound-repair contexts."],
    },
    "hyaluronic acid": {
        "material_class_id": "ha_based",
        "name_zh": "透明质酸基水凝胶",
        "name_en": "HA-based hydrogel",
        "class_type_zh": "天然ECM相关多糖水凝胶",
        "class_type_en": "natural ECM-related polysaccharide hydrogel",
        "aliases": ["ha", "hyaluronic acid", "透明质酸"],
        "mechanism_summary_zh": ["透明质酸与细胞外基质和组织修复场景联系紧密，常作为复合体系的一部分。"],
        "mechanism_summary_en": ["Hyaluronic acid is strongly linked to extracellular-matrix and tissue-repair contexts and often works as part of a composite system."],
    },
    "cellulose": {
        "material_class_id": "cellulose_based",
        "name_zh": "纤维素基水凝胶",
        "name_en": "Cellulose-based hydrogel",
        "class_type_zh": "多糖增稠/复合水凝胶",
        "class_type_en": "polysaccharide thickening or composite hydrogel",
        "aliases": ["cellulose", "methyl cellulose", "carboxymethyl cellulose", "纤维素"],
        "mechanism_summary_zh": ["纤维素类组分常作为增稠和支撑来源，用于改善沉积后的形状保持与流变响应。"],
        "mechanism_summary_en": ["Cellulose-family components often act as thickeners and support builders that improve post-deposition shape retention and rheological response."],
    },
    "nanoclay": {
        "material_class_id": "nanoclay_reinforced",
        "name_zh": "纳米黏土增强水凝胶",
        "name_en": "Nanoclay-reinforced hydrogel",
        "class_type_zh": "无机填料增强复合水凝胶",
        "class_type_en": "inorganic filler-reinforced composite hydrogel",
        "aliases": ["nanoclay", "laponite", "clay", "纳米黏土"],
        "mechanism_summary_zh": ["纳米黏土常作为增稠和增强填料，用于提升打印分辨率、结构支撑和形状保持。"],
        "mechanism_summary_en": ["Nanoclay often acts as a thickening and reinforcing filler that improves resolution, structural support, and shape retention."],
    },
    "hydroxyapatite": {
        "material_class_id": "hydroxyapatite_composite",
        "name_zh": "羟基磷灰石复合水凝胶",
        "name_en": "Hydroxyapatite composite hydrogel",
        "class_type_zh": "生物陶瓷复合水凝胶",
        "class_type_en": "bioceramic composite hydrogel",
        "aliases": ["hydroxyapatite", "HA nanoparticles", "羟基磷灰石"],
        "mechanism_summary_zh": ["羟基磷灰石常作为骨相关功能填料加入水凝胶体系。"],
        "mechanism_summary_en": ["Hydroxyapatite is often incorporated as a bone-related functional filler in hydrogel systems."],
    },
    "collagen": {
        "material_class_id": "collagen_based",
        "name_zh": "胶原基水凝胶",
        "name_en": "Collagen-based hydrogel",
        "class_type_zh": "天然蛋白水凝胶",
        "class_type_en": "natural protein hydrogel",
        "aliases": ["collagen", "胶原"],
        "mechanism_summary_zh": ["胶原提供较强的生物背景，但单独使用时常需与其他组分复合以改善成形性。"],
        "mechanism_summary_en": ["Collagen provides strong biological relevance, but often needs blending with other components to improve printability."],
    },
    "PEG": {
        "material_class_id": "peg_based",
        "name_zh": "PEG基复合水凝胶",
        "name_en": "PEG-based composite hydrogel",
        "class_type_zh": "合成高分子复合水凝胶",
        "class_type_en": "synthetic polymer composite hydrogel",
        "aliases": ["peg", "polyethylene glycol", "PEG"],
        "mechanism_summary_zh": ["PEG常作为可调交联或网络调节组分引入复合水凝胶。"],
        "mechanism_summary_en": ["PEG is often introduced as a tunable crosslinking or network-modifying component in composite hydrogels."],
    },
    "silk fibroin": {
        "material_class_id": "silk_fibroin_based",
        "name_zh": "丝素蛋白基水凝胶",
        "name_en": "Silk fibroin-based hydrogel",
        "class_type_zh": "天然蛋白水凝胶",
        "class_type_en": "natural protein hydrogel",
        "aliases": ["silk fibroin", "silk", "丝素蛋白"],
        "mechanism_summary_zh": ["丝素蛋白常用于改善结构稳定性和生物相容性叙述。"],
        "mechanism_summary_en": ["Silk fibroin is often used to support structural stability and biocompatibility narratives."],
    },
    "unspecified hydrogel": {
        "material_class_id": "unspecified_hydrogel",
        "name_zh": "通用水凝胶",
        "name_en": "Unspecified hydrogel",
        "class_type_zh": "未细分复合水凝胶",
        "class_type_en": "unspecified composite hydrogel",
        "aliases": ["hydrogel", "水凝胶"],
        "mechanism_summary_zh": ["当前案例只支持粗分类，需结合具体组分再做细分判断。"],
        "mechanism_summary_en": ["The current cases only support coarse classification and need specific components for finer judgment."],
    },
}


RHEOLOGY_FEATURE_MAP = {
    "shear-thinning": ("剪切变稀支持挤出时流动而沉积后阻止过度铺展", "shear-thinning behavior to ease extrusion while limiting spreading after deposition"),
    "recovery": ("剪切后恢复有助于沉积后更快建立自支撑", "recovery after shear helps rebuild self-support after deposition"),
    "viscoelasticity": ("黏弹响应有助于平衡可挤出性与结构保持", "viscoelastic response helps balance extrudability and structural retention"),
    "yield stress": ("一定屈服应力有助于限制线条扩展", "some yield stress can help limit line broadening"),
}


RHEOLOGY_TEST_MAP = {
    "shear-thinning": ("流动曲线或剪切变稀筛查", "flow curve or shear-thinning screening"),
    "recovery": ("触变恢复测试", "thixotropic recovery test"),
    "viscoelasticity": ("G'/G''或黏弹响应测试", "G'/G'' or viscoelastic response test"),
    "yield stress": ("屈服应力估计", "yield-stress estimation"),
}


RISK_TRANSLATIONS = {
    "clogging risk": "堵头风险",
    "collapse risk": "塌陷风险",
    "spreading risk": "铺展风险",
    "weak mechanics": "力学支撑偏弱",
    "temperature sensitivity": "温度敏感",
    "Failure mode not explicit in abstract; review full text if this case becomes important.": "摘要中未明确失败模式，必要时需回看全文。",
}


ADV_TRANSLATIONS = {
    "good shape fidelity": "形状保真较好",
    "stable extrusion": "出丝较稳定",
    "good pore fidelity": "孔结构保持较好",
    "shear-thinning support": "具备剪切变稀支持",
    "good recovery": "具备较快恢复信号",
    "Relevant extrusion-hydrogel case; use abstract and DOI for manual refinement.": "可作为挤出式水凝胶案例参考，具体优势仍需结合摘要或全文核查。",
    "Relevant article for extrusion hydrogel design; requires manual review for specific strengths.": "可作为挤出式水凝胶案例参考，具体优势仍需人工复核。",
}


GENERIC_ADVANTAGES_ZH = {
    "wound dressing": "与敷料/伤口场景相关案例中出现，可作为功能性敷料方向参考。",
    "tissue engineering": "与组织工程场景相关案例中出现，可作为结构成形方向参考。",
    "scaffold": "与支架成形案例相关，可作为网格或多层结构起点。",
    "bioink": "与生物墨水案例相关，可作为细胞负载方向初筛参考。",
}


GENERIC_ADVANTAGES_EN = {
    "wound dressing": "appears in wound-dressing-related literature and can serve as a functional dressing reference",
    "tissue engineering": "appears in tissue-engineering-related literature and can serve as a structural-printing reference",
    "scaffold": "appears in scaffold-printing cases and can serve as a grid or multilayer starting point",
    "bioink": "appears in bioink-related cases and can serve as an early cell-laden screening reference",
}


def load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def dump_json(data: Any, path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def split_tags(raw: str) -> list[str]:
    return [item.strip() for item in (raw or "").split(",") if item.strip()]


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_") or "item"


def unique_keep_order(values: list[str]) -> list[str]:
    seen: set[str] = set()
    output: list[str] = []
    for value in values:
        item = str(value).strip()
        key = item.lower()
        if item and key not in seen:
            seen.add(key)
            output.append(item)
    return output


def top_items(counter: Counter[str], limit: int) -> list[str]:
    return [item for item, _ in counter.most_common(limit) if str(item).strip()]


def append_unique(base: list[str], extras: list[str], limit: int | None = None) -> list[str]:
    output = unique_keep_order(base + extras)
    return output[:limit] if limit else output


def zh_material_name(material: str) -> str:
    template = MATERIAL_TEMPLATES.get(material)
    return template["name_zh"] if template else material


def en_material_name(material: str) -> str:
    template = MATERIAL_TEMPLATES.get(material)
    return template["name_en"] if template else material


def zh_risk(text: str) -> str:
    return RISK_TRANSLATIONS.get(text, text)


def zh_advantage(text: str, app_hint: str = "") -> str:
    if text in ADV_TRANSLATIONS:
        return ADV_TRANSLATIONS[text]
    if app_hint and app_hint in GENERIC_ADVANTAGES_ZH:
        return GENERIC_ADVANTAGES_ZH[app_hint]
    return text


def en_advantage(text: str, app_hint: str = "") -> str:
    if text in ADV_TRANSLATIONS:
        return text
    if app_hint and app_hint in GENERIC_ADVANTAGES_EN:
        return GENERIC_ADVANTAGES_EN[app_hint]
    return text


def collect_case_search_keywords(app: str, target_tags: list[str], materials: list[str]) -> list[str]:
    extras = [app]
    if app == "wound dressing":
        extras.extend(["wound dressing", "wound healing", "printable dressing"])
    elif app == "tissue engineering":
        extras.extend(["tissue engineering scaffold", "extrusion hydrogel scaffold"])
    elif app == "scaffold":
        extras.extend(["printed scaffold", "pore fidelity"])
    elif app == "bioink":
        extras.extend(["cell-laden bioink", "extrusion bioprinting"])
    elif app == "drug delivery":
        extras.extend(["drug-delivery hydrogel", "printable drug carrier"])
    elif app == "fine filament":
        extras.extend(["fine filament printing", "corner fidelity"])
    extras.extend(materials[:4])
    extras.extend(target_tags[:4])
    return unique_keep_order(extras)[:8]


def add_rheology_features(
    base_zh: list[str],
    base_en: list[str],
    rheology_tags: list[str],
) -> tuple[list[str], list[str]]:
    zh = list(base_zh)
    en = list(base_en)
    for tag in rheology_tags:
        mapped = RHEOLOGY_FEATURE_MAP.get(tag)
        if mapped:
            zh = append_unique(zh, [mapped[0]])
            en = append_unique(en, [mapped[1]])
    return zh, en


def add_rheology_tests(
    base_zh: list[str],
    base_en: list[str],
    rheology_tags: list[str],
) -> tuple[list[str], list[str]]:
    zh = list(base_zh)
    en = list(base_en)
    for tag in rheology_tags:
        mapped = RHEOLOGY_TEST_MAP.get(tag)
        if mapped:
            zh = append_unique(zh, [mapped[0]])
            en = append_unique(en, [mapped[1]])
    return zh, en


def build_runtime_target_kb(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
    grouped: dict[str, dict[str, Counter[str]]] = defaultdict(
        lambda: {
            "targets": Counter(),
            "materials": Counter(),
            "risks": Counter(),
            "rheology": Counter(),
        }
    )

    for row in cases:
        app = row.get("application") or "unspecified extrusion hydrogel application"
        for tag in split_tags(row.get("target_keywords", "")):
            grouped[app]["targets"][tag] += 1
        for tag in split_tags(row.get("material_keywords", "")):
            grouped[app]["materials"][tag] += 1
        for tag in split_tags(row.get("rheology_signals", "")):
            grouped[app]["rheology"][tag] += 1
        risk = row.get("observed_risk", "")
        if risk:
            grouped[app]["risks"][risk] += 1

    ordered_apps = list(APP_TEMPLATES.keys())
    entries: list[dict[str, Any]] = []
    for app in ordered_apps:
        template = APP_TEMPLATES[app]
        counters = grouped.get(app, {"targets": Counter(), "materials": Counter(), "risks": Counter(), "rheology": Counter()})
        target_tags = top_items(counters["targets"], 5)
        material_tags = top_items(counters["materials"], 5)
        risk_tags = top_items(counters["risks"], 4)
        rheology_tags = top_items(counters["rheology"], 4)

        aliases = append_unique(template["aliases"], target_tags + material_tags)
        pref_zh = [zh_material_name(tag) for tag in material_tags] or [zh_material_name(tag) for tag in ["alginate", "gelatin", "GelMA"] if tag in MATERIAL_TEMPLATES]
        pref_en = [en_material_name(tag) for tag in material_tags] or [en_material_name(tag) for tag in ["alginate", "gelatin", "GelMA"] if tag in MATERIAL_TEMPLATES]
        required_zh, required_en = add_rheology_features(
            template["required_material_features_zh"],
            template["required_material_features_en"],
            rheology_tags,
        )
        validation_zh, validation_en = add_rheology_tests(
            template["minimal_validation_tests_zh"],
            template["minimal_validation_tests_en"],
            rheology_tags,
        )
        risk_zh = [zh_risk(item) for item in risk_tags] or ["当前案例中失败模式信息有限，需结合摘要或全文进一步核查。"]
        risk_en = risk_tags or ["failure modes are limited in the current case sample and need abstract or full-text review"]

        entries.append(
            {
                "target_id": template["target_id"],
                "target_name_zh": template["target_name_zh"],
                "target_name_en": template["target_name_en"],
                "complexity": template["complexity"],
                "natural_queries_zh": template["natural_queries_zh"],
                "natural_queries_en": template["natural_queries_en"],
                "aliases": aliases,
                "application_intent_zh": template["application_intent_zh"],
                "application_intent_en": template["application_intent_en"],
                "required_material_features_zh": required_zh,
                "required_material_features_en": required_en,
                "printing_related_requirements_zh": template["printing_related_requirements_zh"],
                "printing_related_requirements_en": template["printing_related_requirements_en"],
                "preferred_material_classes_zh": pref_zh,
                "preferred_material_classes_en": pref_en,
                "risk_flags_zh": risk_zh,
                "risk_flags_en": risk_en,
                "minimal_validation_tests_zh": validation_zh,
                "minimal_validation_tests_en": validation_en,
                "case_search_keywords": collect_case_search_keywords(app, target_tags, material_tags),
                "output_priority_zh": template["output_priority_zh"],
                "output_priority_en": template["output_priority_en"],
            }
        )
    return entries


def build_runtime_material_kb(cases: list[dict[str, Any]]) -> list[dict[str, Any]]:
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
        apps = split_tags(row.get("target_keywords", "")) or [row.get("application") or "unspecified extrusion hydrogel application"]
        rheology = split_tags(row.get("rheology_signals", ""))
        advantage = row.get("observed_advantage", "")
        risk = row.get("observed_risk", "")

        for material in materials:
            for app in apps:
                grouped[material]["applications"][app] += 1
            for signal in rheology:
                grouped[material]["rheology"][signal] += 1
            if advantage:
                grouped[material]["advantages"][advantage] += 1
            if risk:
                grouped[material]["risks"][risk] += 1

    ordered_materials = sorted(grouped.keys(), key=str.lower)
    entries: list[dict[str, Any]] = []
    for material in ordered_materials:
        template = MATERIAL_TEMPLATES.get(material, {
            "material_class_id": slugify(material),
            "name_zh": material,
            "name_en": material,
            "class_type_zh": "复合水凝胶",
            "class_type_en": "composite hydrogel",
            "aliases": [material],
            "mechanism_summary_zh": ["当前案例仅支持对该材料做粗分类，具体机理仍需结合配方与全文判断。"],
            "mechanism_summary_en": ["The current cases only support coarse classification for this material; detailed mechanisms still need formulation and full-text review."],
        })
        counters = grouped[material]
        apps = top_items(counters["applications"], 4)
        rheology = top_items(counters["rheology"], 4)
        advs = top_items(counters["advantages"], 4)
        risks = top_items(counters["risks"], 4)

        if not advs:
            advs = [GENERIC_ADVANTAGES_EN.get(apps[0], "appears in the current extrusion-hydrogel case sample") if apps else "appears in the current extrusion-hydrogel case sample"]
        advantages_zh = [zh_advantage(item, apps[0] if apps else "") for item in advs]
        advantages_en = [en_advantage(item, apps[0] if apps else "") for item in advs]
        for tag in rheology:
            mapped = RHEOLOGY_FEATURE_MAP.get(tag)
            if mapped:
                advantages_zh = append_unique(advantages_zh, [mapped[0]])
                advantages_en = append_unique(advantages_en, [mapped[1]])

        if not risks:
            risks = ["Failure mode not explicit in abstract; review full text if this case becomes important."]
        risks_zh = [zh_risk(item) for item in risks]
        recommended_zh = ["先做单道连续性观察", "再做简单网格或堆叠测试"]
        recommended_en = ["start with single-line continuity checks", "then run simple grid or stacking tests"]
        recommended_zh, recommended_en = add_rheology_tests(recommended_zh, recommended_en, rheology)
        if material in {"alginate", "gelatin", "cellulose", "GelMA"}:
            recommended_zh = append_unique(recommended_zh, ["比较不同预处理或交联条件下的形状保持"])
            recommended_en = append_unique(recommended_en, ["compare shape retention under different preprocessing or crosslinking conditions"])

        suitable_targets_zh = [APP_ZH.get(app, app) for app in apps] or ["通用挤出式水凝胶应用"]
        suitable_targets_en = [APP_EN.get(app, app) for app in apps] or ["Generic extrusion hydrogel application"]

        entries.append(
            {
                "material_class_id": template["material_class_id"],
                "name_zh": template["name_zh"],
                "name_en": template["name_en"],
                "class_type_zh": template["class_type_zh"],
                "class_type_en": template["class_type_en"],
                "keywords": unique_keep_order([material] + template["aliases"][:1]),
                "aliases": unique_keep_order(template["aliases"]),
                "mechanism_summary_zh": template["mechanism_summary_zh"],
                "mechanism_summary_en": template["mechanism_summary_en"],
                "advantages_zh": advantages_zh[:5],
                "advantages_en": advantages_en[:5],
                "risks_zh": risks_zh[:5],
                "risks_en": risks[:5],
                "suitable_targets_zh": suitable_targets_zh[:5],
                "suitable_targets_en": suitable_targets_en[:5],
                "recommended_tests_zh": recommended_zh[:6],
                "recommended_tests_en": recommended_en[:6],
            }
        )

    return entries


def main() -> None:
    parser = argparse.ArgumentParser(description="Build runtime-compatible target and material knowledge bases from literature cases.")
    parser.add_argument("--cases", type=Path, default=DEFAULT_CASES, help="Input literature cases CSV.")
    parser.add_argument("--target-output", type=Path, default=DEFAULT_TARGET_OUTPUT, help="Generated runtime target KB output.")
    parser.add_argument("--material-output", type=Path, default=DEFAULT_MATERIAL_OUTPUT, help="Generated runtime material KB output.")
    args = parser.parse_args()

    cases = load_csv(args.cases)
    target_kb = build_runtime_target_kb(cases)
    material_kb = build_runtime_material_kb(cases)

    dump_json(target_kb, args.target_output)
    dump_json(material_kb, args.material_output)

    print("Runtime-compatible KB build summary")
    print(f"- Literature cases used: {len(cases)}")
    print(f"- Generated target entries: {len(target_kb)}")
    print(f"- Generated material entries: {len(material_kb)}")
    print(f"- Target output: {args.target_output}")
    print(f"- Material output: {args.material_output}")


if __name__ == "__main__":
    main()
