from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import pandas as pd


COLUMN_ALIASES = {
    "pressure": ["pressure", "press", "气压", "压力", "p"],
    "speed": ["speed", "velocity", "打印速度", "速度", "v"],
    "label": ["label", "tag", "result", "class", "标签", "结果"],
    "note": ["note", "remark", "comment", "observation", "备注", "现象"],
}

LABEL_VALUE_MAP = {
    "0": 0,
    "1": 1,
    "2": 2,
    "3": 3,
    "broken": 0,
    "discontinuous": 0,
    "under": 0,
    "under-extrusion": 0,
    "insufficient": 0,
    "good": 1,
    "continuous": 1,
    "printable": 1,
    "pass": 1,
    "over": 2,
    "over-extrusion": 2,
    "thick": 2,
    "buildup": 2,
    "wavy": 3,
    "zigzag": 3,
    "instability": 3,
    "unstable": 3,
}

LABEL_NAME = {
    "zh": {
        0: "0（不连续/欠挤）",
        1: "1（连续且较优）",
        2: "2（偏粗/局部堆积）",
        3: "3（锯齿/波折明显）",
    },
    "en": {
        0: "0 (discontinuous/under-extruded)",
        1: "1 (continuous and favorable)",
        2: "2 (thick or local buildup)",
        3: "3 (zigzag or wavy)",
    },
}


@dataclass
class WindowSegment:
    pressure: float
    speed_min: float
    speed_max: float
    width: float
    center_speed: float
    label1_count: int
    continuity: str
    left_fail_label: str
    right_fail_label: str
    left_boundary_clear: bool
    right_boundary_clear: bool
    speeds: list[float]


def _text(lang: str, zh: str, en: str) -> str:
    return zh if lang == "zh" else en


def _find_column(columns: list[str], aliases: list[str], fallback_index: int) -> str | None:
    lowered = {column: str(column).strip().lower() for column in columns}
    for alias in aliases:
        for column, lowered_name in lowered.items():
            if alias in lowered_name:
                return column
    return columns[fallback_index] if len(columns) > fallback_index else None


def _normalize_label_value(value: Any) -> int | None:
    raw = str(value).strip().lower()
    if raw in LABEL_VALUE_MAP:
        return LABEL_VALUE_MAP[raw]
    try:
        numeric = int(float(raw))
    except ValueError:
        return None
    return numeric if numeric in {0, 1, 2, 3} else None


def _format_number(value: float) -> str:
    if abs(value - round(value)) < 1e-9:
        return str(int(round(value)))
    return f"{value:.3f}".rstrip("0").rstrip(".")


def _dominant_label(labels: pd.Series) -> int | None:
    valid = labels.dropna().astype(int)
    if valid.empty:
        return None
    counts = valid.value_counts().sort_values(ascending=False)
    return int(counts.index[0])


def _label_name(label_value: int | None, lang: str) -> str:
    if label_value is None:
        return _text(lang, "边界未测", "boundary untested")
    return LABEL_NAME[lang].get(int(label_value), str(label_value))


def _boundary_label(row: pd.Series, start_idx: int, direction: int, lang: str) -> tuple[str, bool]:
    idx = start_idx + direction
    while 0 <= idx < len(row):
        value = row.iloc[idx]
        if pd.notna(value):
            label_value = int(value)
            return _label_name(label_value, lang), label_value != 1
        idx += direction
    return _text(lang, "边界未测", "boundary untested"), False


def _build_segments(matrix_pivot_df: pd.DataFrame, lang: str) -> list[WindowSegment]:
    segments: list[WindowSegment] = []
    if matrix_pivot_df.empty:
        return segments

    speed_columns = matrix_pivot_df.columns.tolist()
    for pressure, row in matrix_pivot_df.iterrows():
        label1_indices = [idx for idx, value in enumerate(row.tolist()) if pd.notna(value) and int(value) == 1]
        if not label1_indices:
            continue

        groups: list[list[int]] = [[label1_indices[0]]]
        for idx in label1_indices[1:]:
            if idx == groups[-1][-1] + 1:
                groups[-1].append(idx)
            else:
                groups.append([idx])

        for group in groups:
            left_idx = group[0]
            right_idx = group[-1]
            speeds = [float(speed_columns[idx]) for idx in group]
            v_min = speeds[0]
            v_max = speeds[-1]
            left_label, left_clear = _boundary_label(row, left_idx, -1, lang)
            right_label, right_clear = _boundary_label(row, right_idx, 1, lang)
            segments.append(
                WindowSegment(
                    pressure=float(pressure),
                    speed_min=v_min,
                    speed_max=v_max,
                    width=float(v_max - v_min),
                    center_speed=float((v_min + v_max) / 2),
                    label1_count=len(group),
                    continuity=_text(lang, "连续" if len(group) >= 2 else "单点", "continuous" if len(group) >= 2 else "single-point"),
                    left_fail_label=left_label,
                    right_fail_label=right_label,
                    left_boundary_clear=left_clear,
                    right_boundary_clear=right_clear,
                    speeds=speeds,
                )
            )
    return segments


def _best_segment_for_pressure(segments: list[WindowSegment]) -> list[WindowSegment]:
    by_pressure: dict[float, list[WindowSegment]] = {}
    for segment in segments:
        by_pressure.setdefault(segment.pressure, []).append(segment)

    best_segments: list[WindowSegment] = []
    for pressure, pressure_segments in by_pressure.items():
        ordered = sorted(
            pressure_segments,
            key=lambda segment: (segment.width, segment.label1_count, segment.center_speed),
            reverse=True,
        )
        best_segments.append(ordered[0])
    return sorted(best_segments, key=lambda segment: segment.pressure)


def _window_summary_df(best_segments: list[WindowSegment], pressure_col: str, lang: str) -> pd.DataFrame:
    rows = []
    for segment in best_segments:
        rows.append(
            {
                pressure_col: segment.pressure,
                "v_min": segment.speed_min,
                "v_max": segment.speed_max,
                "window_width": segment.width,
                "center_speed": segment.center_speed,
                "label1_count": segment.label1_count,
                "continuity": segment.continuity,
                "left_fail_label": segment.left_fail_label,
                "right_fail_label": segment.right_fail_label,
            }
        )
    df = pd.DataFrame(rows)
    if lang == "zh" and not df.empty:
        return df.rename(
            columns={
                pressure_col: "pressure_MPa",
                "v_min": "左边界速度",
                "v_max": "右边界速度",
                "window_width": "窗口宽度",
                "center_speed": "中心速度",
                "label1_count": "标签1数量",
                "continuity": "窗口连续性",
                "left_fail_label": "左侧主要标签",
                "right_fail_label": "右侧主要标签",
            }
        )
    return df


def _reason_for_fail(label_text: str, side: str, lang: str) -> str:
    if "0" in label_text:
        return _text(
            lang,
            f"{side}容易出现断丝或欠挤，说明该侧速度继续升高时，单位长度沉积量开始不足。",
            f"{side} tends to break or under-extrude, which means deposited material per unit length becomes insufficient there.",
        )
    if "2" in label_text:
        return _text(
            lang,
            f"{side}更容易偏粗或局部堆积，说明该侧沉积量偏大、速度匹配偏慢。",
            f"{side} tends to become thick or locally accumulated, which suggests excessive deposition or overly slow motion there.",
        )
    if "3" in label_text:
        return _text(
            lang,
            f"{side}更容易出现锯齿或波折，说明该侧已进入高压高速下的运动匹配不稳定区。",
            f"{side} tends to become zigzag or wavy, which suggests motion mismatch and instability there.",
        )
    return _text(lang, f"{side}边界仍需补测确认。", f"The {side} boundary still needs confirmation.")


def _boundary_explanation(segment: WindowSegment, lang: str) -> str:
    if segment.left_fail_label == segment.right_fail_label:
        return _text(
            lang,
            f"窗口两侧主要都表现为 {segment.left_fail_label}，说明该气压下窗口外侧整体更容易偏离稳定成形区。",
            f"Both sides of the window are dominated by {segment.left_fail_label}, which suggests the material moves out of the stable forming region on both sides.",
        )
    return _text(
        lang,
        f"低速侧主要表现为 {segment.left_fail_label}，{_reason_for_fail(segment.left_fail_label, '低速侧', lang)} 高速侧主要表现为 {segment.right_fail_label}，{_reason_for_fail(segment.right_fail_label, '高速侧', lang)}",
        f"The low-speed side is mainly {segment.left_fail_label}; {_reason_for_fail(segment.left_fail_label, 'the low-speed side', lang)} The high-speed side is mainly {segment.right_fail_label}; {_reason_for_fail(segment.right_fail_label, 'the high-speed side', lang)}",
    )


def _compare_other_pressures(best_segments: list[WindowSegment], best_segment: WindowSegment, lang: str) -> str | None:
    lower_segments = [segment for segment in best_segments if segment.pressure < best_segment.pressure]
    higher_segments = [segment for segment in best_segments if segment.pressure > best_segment.pressure]
    parts: list[str] = []

    if lower_segments:
        low_extreme = lower_segments[0]
        low_near = lower_segments[-1]
        if low_extreme.pressure == low_near.pressure:
            lower_text = _text(
                lang,
                f"{_format_number(low_extreme.pressure)} MPa 下虽然存在较优窗口，但窗口较窄，约为 {_format_number(low_extreme.speed_min)}-{_format_number(low_extreme.speed_max)} mm/s；{_reason_for_fail(low_extreme.right_fail_label, '高速侧', lang)}",
                f"At {_format_number(low_extreme.pressure)} MPa there is a favorable window, but it is narrow at about {_format_number(low_extreme.speed_min)}-{_format_number(low_extreme.speed_max)} mm/s; {_reason_for_fail(low_extreme.right_fail_label, 'the high-speed side', lang)}",
            )
        else:
            lower_text = _text(
                lang,
                f"较低气压侧如 {_format_number(low_extreme.pressure)} MPa 下仅形成较窄窗口或单点，而靠近最优气压的 {_format_number(low_near.pressure)} MPa 下窗口也仍偏窄；这说明在较低气压范围内，速度一旦升高就更容易出现供料不足、断丝或欠挤。",
                f"On the lower-pressure side, {_format_number(low_extreme.pressure)} MPa only forms a very narrow window or a single point, and even {_format_number(low_near.pressure)} MPa remains relatively narrow; this suggests that once speed rises at lower pressure, feeding quickly becomes insufficient.",
            )
        parts.append(
            lower_text
        )

    if higher_segments:
        high_near = higher_segments[0]
        high_extreme = higher_segments[-1]
        if high_near.pressure == high_extreme.pressure:
            higher_text = _text(
                lang,
                f"{_format_number(high_near.pressure)} MPa 及以上气压下较优区间开始收窄，约为 {_format_number(high_near.speed_min)}-{_format_number(high_near.speed_max)} mm/s；{_reason_for_fail(high_near.right_fail_label, '高压高速侧', lang)}",
                f"At {_format_number(high_near.pressure)} MPa and above, the favorable interval shrinks to about {_format_number(high_near.speed_min)}-{_format_number(high_near.speed_max)} mm/s; {_reason_for_fail(high_near.right_fail_label, 'the high-pressure high-speed side', lang)}",
            )
        else:
            higher_text = _text(
                lang,
                f"{_format_number(high_near.pressure)} MPa 及以上气压下较优区间逐渐收窄，而到 {_format_number(high_extreme.pressure)} MPa 时甚至只剩单点可打印；这说明高压区虽然供料更足，但高压高速组合下更容易进入沉积不稳或成形失真区域。",
                f"At {_format_number(high_near.pressure)} MPa and above, the favorable interval gradually shrinks, and by {_format_number(high_extreme.pressure)} MPa it falls to a single printable point; this suggests that while feeding is stronger at high pressure, high-pressure high-speed combinations more easily become unstable.",
            )
        parts.append(
            higher_text
        )

    if not parts:
        return None
    cleaned_parts = [part.rstrip("；。 ") for part in parts]
    return "；".join(cleaned_parts) + ("。" if lang == "zh" else "") if lang == "zh" else " ".join(cleaned_parts)


def _priority_speeds(segment: WindowSegment) -> list[str]:
    if not segment.speeds:
        return []
    if len(segment.speeds) >= 3:
        mid_idx = len(segment.speeds) // 2
        selected = [segment.speeds[0], segment.speeds[mid_idx], segment.speeds[-1]]
    elif len(segment.speeds) == 2:
        selected = [segment.speeds[0], segment.speeds[-1]]
    else:
        selected = [segment.speeds[0]]
    unique_selected: list[str] = []
    for value in selected:
        formatted = _format_number(value)
        if formatted not in unique_selected:
            unique_selected.append(formatted)
    return unique_selected


def _analysis_lines(best_segments: list[WindowSegment], lang: str) -> tuple[list[str], list[str]]:
    if not best_segments:
        return (
            [
                _text(
                    lang,
                    "当前尚未形成连续的标签1区间，说明稳定可打印窗口还不明确。",
                    "No continuous label-1 interval is present yet, so a stable printable window has not formed.",
                )
            ],
            [
                _text(
                    lang,
                    "建议先转向材料状态或流变诊断，而不是继续做参数窗口判断。",
                    "Shift to material-state or rheology diagnosis before further window analysis.",
                )
            ],
        )

    best_segment = sorted(
        best_segments,
        key=lambda segment: (segment.width, segment.label1_count, -segment.center_speed),
        reverse=True,
    )[0]

    lines = [
        _text(
            lang,
            f"当前数据中存在多个气压下的较优打印速度窗口，其中 {_format_number(best_segment.pressure)} MPa 下窗口最宽，较优速度范围约为 {_format_number(best_segment.speed_min)}-{_format_number(best_segment.speed_max)} mm/s。",
            f"The widest printable speed window appears at {_format_number(best_segment.pressure)} MPa, spanning about {_format_number(best_segment.speed_min)}-{_format_number(best_segment.speed_max)} mm/s.",
        ),
        _text(
            lang,
            f"以窗口宽度衡量，该气压下的速度容忍度最高，窗口宽度约为 {_format_number(best_segment.width)} mm/s，中心速度约为 {_format_number(best_segment.center_speed)} mm/s，说明该气压下挤出量与平台运动速度的匹配范围更宽。",
            f"By window width, this pressure has the highest speed tolerance. The width is about {_format_number(best_segment.width)} mm/s and the center speed is about {_format_number(best_segment.center_speed)} mm/s, which means extrusion and platform motion match over a wider range.",
        ),
        _text(
            lang,
            f"其左边界外主要标签为 {best_segment.left_fail_label}，右边界外主要标签为 {best_segment.right_fail_label}；{_boundary_explanation(best_segment, lang)}",
            f"The main label outside the left boundary is {best_segment.left_fail_label} and outside the right boundary is {best_segment.right_fail_label}. {_boundary_explanation(best_segment, lang)}",
        ),
    ]

    comparison_line = _compare_other_pressures(best_segments, best_segment, lang)
    if comparison_line:
        lines.append(comparison_line)

    priority_speeds = _priority_speeds(best_segment)
    speed_text = "、".join(priority_speeds) if lang == "zh" else ", ".join(priority_speeds)

    if best_segment.width > 0 and best_segment.label1_count >= 2 and best_segment.left_boundary_clear and best_segment.right_boundary_clear:
        next_steps = [
            _text(
                lang,
                f"建议优先固定气压 {_format_number(best_segment.pressure)} MPa，速度范围设为 {_format_number(best_segment.speed_min)}-{_format_number(best_segment.speed_max)} mm/s，并在该窗口内进行稍复杂结构验证。",
                f"Prefer fixing the pressure at {_format_number(best_segment.pressure)} MPa and using {_format_number(best_segment.speed_min)}-{_format_number(best_segment.speed_max)} mm/s for more complex structure validation.",
            ),
            _text(
                lang,
                f"优先验证速度可选 {speed_text} mm/s；若时间有限，优先选择中心速度 {_format_number(best_segment.center_speed)} mm/s 附近。",
                f"Priority validation speeds can be {speed_text} mm/s; if time is limited, start near the center speed {_format_number(best_segment.center_speed)} mm/s.",
            ),
        ]
    else:
        next_steps = [
            _text(
                lang,
                f"当前窗口边界还不够明确，建议优先在 {_format_number(best_segment.pressure)} MPa 下围绕 {_format_number(best_segment.speed_min)} mm/s 和 {_format_number(best_segment.speed_max)} mm/s 附近补测速度点。",
                f"The boundaries are not clear enough yet. Add speeds near {_format_number(best_segment.speed_min)} mm/s and {_format_number(best_segment.speed_max)} mm/s at {_format_number(best_segment.pressure)} MPa first.",
            ),
            _text(
                lang,
                "若补测后仍难形成连续窗口，则建议转向材料状态或流变诊断。",
                "If a continuous window still does not appear after boundary tests, shift to material-state or rheology diagnosis.",
            ),
        ]

    return lines, next_steps


def analyze_label_matrix(records_df: pd.DataFrame, lang: str) -> dict:
    if records_df.empty:
        return {
            "status": "error",
            "message": _text(lang, "请先提供离散实验记录。", "Please provide discrete experiment records first."),
            "matrix_pivot_df": pd.DataFrame(),
            "matrix_display_df": pd.DataFrame(),
            "window_summary_df": pd.DataFrame(),
            "analysis_lines": [],
            "next_step_lines": [],
        }

    df = records_df.copy()
    df.columns = [str(column).strip() for column in df.columns]

    pressure_col = _find_column(df.columns.tolist(), COLUMN_ALIASES["pressure"], 0)
    speed_col = _find_column(df.columns.tolist(), COLUMN_ALIASES["speed"], 1)
    label_col = _find_column(df.columns.tolist(), COLUMN_ALIASES["label"], 2)

    if not pressure_col or not speed_col or not label_col:
        return {
            "status": "error",
            "message": _text(lang, "未识别到气压、速度、标签列。", "Could not detect pressure, speed, and label columns."),
            "matrix_pivot_df": pd.DataFrame(),
            "matrix_display_df": pd.DataFrame(),
            "window_summary_df": pd.DataFrame(),
            "analysis_lines": [],
            "next_step_lines": [],
        }

    df = df[[pressure_col, speed_col, label_col]].copy()
    df[pressure_col] = pd.to_numeric(df[pressure_col], errors="coerce")
    df[speed_col] = pd.to_numeric(df[speed_col], errors="coerce")
    df["normalized_label"] = df[label_col].map(_normalize_label_value)
    df = df.dropna(subset=[pressure_col, speed_col, "normalized_label"]).copy()

    if df.empty:
        return {
            "status": "error",
            "message": _text(lang, "没有读取到有效的气压、速度、标签数据。", "No valid pressure, speed, and label data were found."),
            "matrix_pivot_df": pd.DataFrame(),
            "matrix_display_df": pd.DataFrame(),
            "window_summary_df": pd.DataFrame(),
            "analysis_lines": [],
            "next_step_lines": [],
        }

    aggregated_df = (
        df.groupby([pressure_col, speed_col], dropna=False)["normalized_label"]
        .apply(_dominant_label)
        .reset_index(name="dominant_label")
    )

    matrix_pivot_df = (
        aggregated_df.pivot(index=pressure_col, columns=speed_col, values="dominant_label")
        .sort_index()
        .sort_index(axis=1)
    )

    matrix_display_df = matrix_pivot_df.copy()
    matrix_display_df.index = [_format_number(value) for value in matrix_display_df.index]
    matrix_display_df.columns = [_format_number(value) for value in matrix_display_df.columns]
    matrix_display_df = matrix_display_df.map(lambda value: "" if pd.isna(value) else str(int(value)))
    matrix_display_df.index.name = pressure_col

    segments = _build_segments(matrix_pivot_df, lang)
    best_segments = _best_segment_for_pressure(segments)
    window_summary_df = _window_summary_df(best_segments, pressure_col, lang)
    analysis_lines, next_step_lines = _analysis_lines(best_segments, lang)

    return {
        "status": "ok",
        "message": _text(lang, "已生成标签矩阵并完成窗口识别。", "Label matrix and window analysis generated."),
        "matrix_pivot_df": matrix_pivot_df,
        "matrix_display_df": matrix_display_df,
        "window_summary_df": window_summary_df,
        "analysis_lines": analysis_lines,
        "next_step_lines": next_step_lines,
        "pressure_col": pressure_col,
        "speed_col": speed_col,
    }
