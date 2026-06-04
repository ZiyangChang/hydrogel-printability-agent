from __future__ import annotations

from typing import Any

import pandas as pd


COLUMN_ALIASES = {
    "pressure": ["pressure", "press", "pressure_mpa", "p"],
    "label": ["label", "tag", "result", "class", "extrusion_label"],
}

LABEL_SCORE_MAP = {
    "0": 0,
    "e0": 0,
    "1": 1,
    "e1": 1,
    "2": 2,
    "e2": 2,
    "3": 3,
    "e3": 3,
    "4": 4,
    "e4": 4,
}

LABEL_NAME = {
    "zh": {
        0: "E0（无出料 / 堵塞）",
        1: "E1（滴状间断，不能成丝）",
        2: "E2（滴状带拖尾或短暂成丝，尚不稳定）",
        3: "E3（连续且较均匀出丝）",
        4: "E4（连续但过快、过粗或过量出丝）",
    },
    "en": {
        0: "E0 (no extrusion or clogging)",
        1: "E1 (intermittent droplets, cannot form a filament)",
        2: "E2 (droplet with tailing or a short unstable filament)",
        3: "E3 (continuous and relatively uniform filament)",
        4: "E4 (continuous but too fast, too thick, or over-extruded)",
    },
}


def _text(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _find_column(columns: list[str], aliases: list[str], fallback_index: int) -> str | None:
    lowered = {column: str(column).strip().lower() for column in columns}
    for alias in aliases:
        for column, lowered_name in lowered.items():
            if alias in lowered_name:
                return column
    return columns[fallback_index] if len(columns) > fallback_index else None


def _normalize_label(value: Any) -> int | None:
    raw = str(value).strip().lower()
    return LABEL_SCORE_MAP.get(raw)


def _format_number(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.3f}".rstrip("0").rstrip(".")


def _label_text(label_value: int, lang: str) -> str:
    return LABEL_NAME[lang][label_value]


def analyze_needle_extrusion(records_df: pd.DataFrame, lang: str) -> dict:
    empty_result = {
        "status": "error",
        "message": _text(lang, "请先提供针尖出丝记录。", "Please provide needle-extrusion records first."),
        "summary_lines": [],
        "single_line_plan": [],
    }
    if records_df.empty:
        return empty_result

    df = records_df.copy()
    df.columns = [str(column).strip() for column in df.columns]

    pressure_col = _find_column(df.columns.tolist(), COLUMN_ALIASES["pressure"], 0)
    label_col = _find_column(df.columns.tolist(), COLUMN_ALIASES["label"], 1)
    if not pressure_col or not label_col:
        return {
            **empty_result,
            "message": _text(lang, "未识别到 pressure_MPa 和 label 列。", "Could not detect pressure_MPa and label columns."),
        }

    df = df[[pressure_col, label_col]].copy()
    df[pressure_col] = pd.to_numeric(df[pressure_col], errors="coerce")
    df["label_score"] = df[label_col].map(_normalize_label)
    df = df.dropna(subset=[pressure_col, "label_score"]).copy()
    if df.empty:
        return {
            **empty_result,
            "message": _text(lang, "没有读取到有效的针尖出丝压力和标签数据。", "No valid pressure-label needle-extrusion data were found."),
        }

    df["label_score"] = df["label_score"].astype(int)
    df = df.sort_values(pressure_col).reset_index(drop=True)

    onset_e3 = df.loc[df["label_score"] == 3, pressure_col].min() if (df["label_score"] == 3).any() else None
    onset_e4 = df.loc[df["label_score"] == 4, pressure_col].min() if (df["label_score"] == 4).any() else None
    under_pressures = df.loc[df["label_score"] <= 2, pressure_col].tolist()

    if onset_e3 is None:
        highest_score = int(df["label_score"].max())
        if highest_score <= 2:
            summary_lines = [
                _text(
                    lang,
                    "当前数据中尚未出现连续且较均匀的出丝状态，说明材料还没有形成清晰的可用出丝窗口，暂不建议直接进入单道沉积测试。",
                    "A clear usable extrusion window has not formed yet, so single-line deposition is not recommended at this stage.",
                ),
                _text(
                    lang,
                    f"综合判断：当前压力范围内主要仍表现为 {_label_text(highest_score, lang)}，说明压力尚不足以稳定形成连续丝状出料，应先回到材料状态或流变条件诊断。",
                    f"Overall, the sampled pressure range is still dominated by {_label_text(highest_score, lang)}, which suggests pressure remains insufficient for stable filament extrusion.",
                ),
            ]
            single_line_plan = [
                _text(
                    lang,
                    "建议先检查配方浓度、溶解均一性、温度条件和喷嘴堵塞风险，再决定是否补做更高压力点或转向流变诊断，而不是直接开展单道窗口判断。",
                    "Check formulation concentration, mixing uniformity, temperature conditions, and clogging risk before moving to single-line window tests.",
                )
            ]
        else:
            summary_lines = [
                _text(
                    lang,
                    "当前数据中没有形成稳定的连续均匀出丝区间，说明针尖出丝窗口过窄或边界跳变较快，暂时还不能把某一压力点作为稳妥的单道起点。",
                    "No stable continuous-uniform extrusion interval has formed, so the current pressure set is still too narrow or changes too abruptly.",
                ),
                _text(
                    lang,
                    "综合判断：现有压力点已从过渡状态很快进入过量风险区附近，说明可用窗口可能夹在相邻压力点之间，边界还不够清晰。",
                    "Overall, the usable window likely lies between neighboring pressure points and its boundaries are not clear enough yet.",
                ),
            ]
            single_line_plan = [
                _text(
                    lang,
                    "建议优先在相邻压力点之间补测更细压力梯度，先把连续出丝起点和过量出料起点夹出来，再进入单道沉积测试。",
                    "Add finer pressure steps between neighboring points before moving into single-line deposition tests.",
                )
            ]
        return {
            "status": "ok",
            "message": _text(lang, "已完成针尖出丝窗口识别。", "Needle-extrusion window analysis completed."),
            "summary_lines": summary_lines,
            "single_line_plan": single_line_plan,
            "continuous_onset_pressure": onset_e3,
            "over_extrusion_onset_pressure": onset_e4,
            "recommended_single_line_range": None,
            "priority_pressure": None,
        }

    recommended_low = float(df.loc[df[pressure_col] <= onset_e3, pressure_col].max())
    recommended_high = (
        float(df.loc[df[pressure_col] < onset_e4, pressure_col].max())
        if onset_e4 is not None
        else float(df.loc[df["label_score"] == 3, pressure_col].max())
    )
    recommended_range = (recommended_low, recommended_high)

    under_zone = [value for value in under_pressures if value < onset_e3]
    under_text = (
        f"{_format_number(under_zone[0])}-{_format_number(under_zone[-1])} MPa"
        if under_zone
        else f"< {_format_number(float(onset_e3))} MPa"
    )
    range_text = f"{_format_number(recommended_low)}-{_format_number(recommended_high)} MPa"

    if onset_e4 is not None:
        summary_lines = [
            _text(
                lang,
                f"该样品在 {_format_number(float(onset_e3))} MPa 首次出现连续且较均匀的出丝状态，说明其已具备进入单道沉积测试的基础可挤出性。{under_text} 仍处于滴状或拖尾过渡状态，压力不足以稳定形成连续丝状出料；{_format_number(float(onset_e4))} MPa 已进入过量出料区，后续单道实验中容易出现线条偏粗、局部堆积或铺展。",
                f"The sample first reaches continuous and relatively uniform extrusion at {_format_number(float(onset_e3))} MPa. Lower pressures remain transitional, while {_format_number(float(onset_e4))} MPa has entered the over-extrusion region.",
            ),
            _text(
                lang,
                f"综合判断：当前可用出丝窗口约为 {range_text}，其中 {_format_number(float(onset_e3))} MPa 更适合作为首轮单道沉积测试的起始压力。",
                f"Overall, the current usable extrusion window is about {range_text}, with {_format_number(float(onset_e3))} MPa as the preferred starting pressure.",
            ),
        ]
    else:
        summary_lines = [
            _text(
                lang,
                f"该样品在 {_format_number(float(onset_e3))} MPa 首次出现连续且较均匀的出丝状态，说明其已具备进入单道沉积测试的基础可挤出性。{under_text} 仍处于滴状或拖尾过渡状态，压力不足以稳定形成连续丝状出料。",
                f"The sample first reaches continuous and relatively uniform extrusion at {_format_number(float(onset_e3))} MPa, while lower pressures remain transitional.",
            ),
            _text(
                lang,
                f"综合判断：当前可用出丝窗口约为 {range_text}，其中 {_format_number(float(onset_e3))} MPa 更适合作为首轮单道沉积测试的起始压力。",
                f"Overall, the current usable extrusion window is about {range_text}, with {_format_number(float(onset_e3))} MPa as the preferred starting pressure.",
            ),
        ]

    lower_neighbor = df.loc[df[pressure_col] < onset_e3, pressure_col].max()
    upper_neighbor = df.loc[df[pressure_col] > onset_e3, pressure_col].min()
    lower_compare = float(lower_neighbor) if pd.notna(lower_neighbor) else float(onset_e3)
    upper_compare = float(upper_neighbor) if pd.notna(upper_neighbor) else recommended_high

    single_line_plan = [
        _text(
            lang,
            f"建议以 {_format_number(float(onset_e3))} MPa 作为首轮单道沉积测试起点，并补充 {_format_number(lower_compare)} MPa 和 {_format_number(upper_compare)} MPa 作为相邻对照。{_format_number(lower_compare)} MPa 用于判断低压边界是否仍存在欠挤出，{_format_number(upper_compare)} MPa 用于观察是否开始出现过量沉积。",
            f"Use {_format_number(float(onset_e3))} MPa as the first single-line starting point, with {_format_number(lower_compare)} MPa and {_format_number(upper_compare)} MPa as adjacent comparisons.",
        )
    ]
    if onset_e4 is not None:
        single_line_plan.append(
            _text(
                lang,
                f"暂不建议从 {_format_number(float(onset_e4))} MPa 及以上压力开始单道测试，因为该区间已表现出明显过量出料趋势，容易将材料本身的沉积保持问题与参数过量问题混淆。",
                f"Do not start from {_format_number(float(onset_e4))} MPa and above, because over-extrusion is already evident there.",
            )
        )
    single_line_plan.append(
        _text(
            lang,
            f"若 {_format_number(float(onset_e3))} MPa 下单道仍出现明显铺展或线宽过大，则主要瓶颈可能不再是基础可挤出性，而是沉积后结构保持能力或低剪切恢复能力不足。",
            "If the priority pressure still causes spreading or excessive line width, the main bottleneck is more likely shape retention or low-shear recovery rather than basic extrudability.",
        )
    )

    return {
        "status": "ok",
        "message": _text(lang, "已完成针尖出丝窗口识别。", "Needle-extrusion window analysis completed."),
        "summary_lines": summary_lines,
        "single_line_plan": single_line_plan,
        "continuous_onset_pressure": onset_e3,
        "over_extrusion_onset_pressure": onset_e4,
        "recommended_single_line_range": recommended_range,
        "priority_pressure": onset_e3,
    }
