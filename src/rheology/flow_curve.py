from __future__ import annotations

from pathlib import Path
from typing import Dict

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


class FlowCurveAnalysisError(Exception):
    """Errors raised during rheology analysis."""


def _prepare_numeric_series(df: pd.DataFrame, column_name: str) -> pd.Series:
    if column_name not in df.columns:
        raise FlowCurveAnalysisError(f"Column not found: {column_name}")

    series = pd.to_numeric(df[column_name], errors="coerce")
    if series.isna().all():
        raise FlowCurveAnalysisError(f"Column '{column_name}' does not contain numeric values.")
    return series


def _calculate_r2(y_true: np.ndarray, y_pred: np.ndarray) -> float:
    ss_res = np.sum((y_true - y_pred) ** 2)
    ss_tot = np.sum((y_true - np.mean(y_true)) ** 2)
    if np.isclose(ss_tot, 0.0):
        return 1.0 if np.isclose(ss_res, 0.0) else 0.0
    return 1 - ss_res / ss_tot


def _fit_log_region(log_x: np.ndarray, log_y: np.ndarray, start: int, end: int) -> tuple[float, float, float]:
    region_x = log_x[start:end]
    region_y = log_y[start:end]
    slope, intercept = np.polyfit(region_x, region_y, deg=1)
    pred = slope * region_x + intercept
    r2 = _calculate_r2(region_y, pred)
    return float(slope), float(intercept), float(r2)


def _detect_power_law_region(log_x: np.ndarray, log_y: np.ndarray) -> tuple[int, int]:
    point_count = len(log_x)
    if point_count < 6:
        return 0, point_count

    slopes = np.diff(log_y) / np.diff(log_x)
    median_slope = float(np.median(slopes))
    mad = float(np.median(np.abs(slopes - median_slope)))
    tolerance = max(0.12, 3 * mad)
    stable = np.abs(slopes - median_slope) <= tolerance

    best_start = 0
    best_end = point_count
    best_span = -1
    run_start = None

    for index, is_stable in enumerate(stable):
        if is_stable and run_start is None:
            run_start = index
        if (not is_stable or index == len(stable) - 1) and run_start is not None:
            run_end = index + 1 if is_stable and index == len(stable) - 1 else index
            point_start = run_start
            point_end = run_end + 1
            if point_end - point_start >= 6:
                span = point_end - point_start
                if span > best_span:
                    best_start, best_end, best_span = point_start, point_end, span
            run_start = None

    candidates: list[tuple[float, int, int, float]] = []
    min_points = max(6, min(10, point_count // 2))
    for start in range(0, point_count - min_points + 1):
        for end in range(start + min_points, point_count + 1):
            slope, intercept, r2 = _fit_log_region(log_x, log_y, start, end)
            span_decades = log_x[end - 1] - log_x[start]
            score = r2 + 0.03 * span_decades + 0.002 * (end - start)
            if slope < 0:
                candidates.append((score, start, end, r2))

    if candidates:
        candidates.sort(reverse=True, key=lambda item: item[0])
        scored_start, scored_end = candidates[0][1], candidates[0][2]
        if best_span < 6:
            best_start, best_end = scored_start, scored_end
        else:
            stable_score = _fit_log_region(log_x, log_y, best_start, best_end)[2]
            scored_score = _fit_log_region(log_x, log_y, scored_start, scored_end)[2]
            if scored_score - stable_score > 0.02:
                best_start, best_end = scored_start, scored_end

    return best_start, best_end


def grade_shear_thinning(n_index: float) -> tuple[str, str]:
    if n_index >= 0.9:
        return "接近牛顿流体", "Near-Newtonian / very weak shear-thinning"
    if n_index >= 0.6:
        return "弱剪切变稀", "Weak shear-thinning"
    if n_index >= 0.3:
        return "中等剪切变稀", "Moderate shear-thinning"
    if n_index >= 0.1:
        return "强剪切变稀", "Strong shear-thinning"
    return "极强剪切变稀", "Extremely strong shear-thinning"


def grade_fit_quality(r2: float) -> tuple[str, str]:
    if r2 >= 0.95:
        return "Good fit", "拟合区间内幂律关系较稳定，可较放心解释 n 和 K。"
    if r2 >= 0.85:
        return "Usable with caution", "拟合可用，但说明数据可能不是单一幂律行为，应谨慎解读。"
    return "Weak fit", "幂律拟合较弱，不建议对 n 和 K 做过强结论。"


def analyze_flow_curve(
    df: pd.DataFrame,
    shear_rate_col: str,
    viscosity_col: str,
    output_dir: str = "outputs",
) -> Dict[str, object]:
    if not shear_rate_col or not viscosity_col:
        raise FlowCurveAnalysisError("Please select both shear-rate and viscosity columns.")

    if shear_rate_col == viscosity_col:
        raise FlowCurveAnalysisError("Shear-rate and viscosity columns must be different.")

    shear_rate = _prepare_numeric_series(df, shear_rate_col)
    viscosity = _prepare_numeric_series(df, viscosity_col)

    valid_mask = shear_rate.notna() & viscosity.notna()
    shear_rate = shear_rate[valid_mask]
    viscosity = viscosity[valid_mask]

    if shear_rate.empty or viscosity.empty:
        raise FlowCurveAnalysisError("No valid numeric rows were found for flow-curve fitting.")

    if (shear_rate <= 0).any() or (viscosity <= 0).any():
        raise FlowCurveAnalysisError("Flow-curve fitting requires positive shear-rate and viscosity values.")

    if len(shear_rate) < 6:
        raise FlowCurveAnalysisError("At least 6 valid rows are required for automatic power-law region detection.")

    sort_index = np.argsort(shear_rate.to_numpy(dtype=float))
    shear_rate = shear_rate.iloc[sort_index].reset_index(drop=True)
    viscosity = viscosity.iloc[sort_index].reset_index(drop=True)

    log_shear_rate = np.log10(shear_rate.to_numpy(dtype=float))
    log_viscosity = np.log10(viscosity.to_numpy(dtype=float))

    fit_start, fit_end = _detect_power_law_region(log_shear_rate, log_viscosity)
    slope, intercept, r2 = _fit_log_region(log_shear_rate, log_viscosity, fit_start, fit_end)

    n_index = slope + 1
    k_index = 10 ** intercept
    viscosity_1s = float(k_index)
    fit_factor = float(10 ** (n_index - 1))
    fit_min = float(shear_rate.iloc[fit_start])
    fit_max = float(shear_rate.iloc[fit_end - 1])

    region_pred_log = slope * log_shear_rate[fit_start:fit_end] + intercept
    region_pred = 10 ** region_pred_log
    full_curve_pred = 10 ** (slope * log_shear_rate + intercept)

    shear_grade_cn, shear_grade_en = grade_shear_thinning(float(n_index))
    fit_label, fit_comment = grade_fit_quality(float(r2))

    figure, ax = plt.subplots(figsize=(8.8, 7.2))
    ax.loglog(shear_rate, viscosity, "o", color="#2d6cdf", label="Measured", markersize=6, alpha=0.95)
    ax.loglog(shear_rate.iloc[fit_start:fit_end], region_pred, "-", color="#ff7a00", label="Power-law fit", linewidth=2.2)
    ax.axvspan(fit_min, fit_max, color="#7aa7ff", alpha=0.16)
    ax.annotate(
        "Auto-detected power-law region",
        xy=((fit_min * fit_max) ** 0.5, 10 ** np.mean(log_viscosity[fit_start:fit_end])),
        xytext=(0.63, 0.82),
        textcoords="axes fraction",
        arrowprops={"arrowstyle": "-", "color": "#2d6cdf", "lw": 1.2},
        fontsize=10,
        color="#2d6cdf",
        bbox={"boxstyle": "round,pad=0.2", "facecolor": "white", "alpha": 0.9, "edgecolor": "none"},
    )
    ax.set_xlabel("Shear rate (1/s)")
    ax.set_ylabel("Viscosity (Pa·s)")
    ax.set_title("Flow Curve")
    ax.grid(True, which="both", linestyle="--", alpha=0.3)
    ax.legend(loc="upper right")
    ax.text(
        0.05,
        0.06,
        f"Fit: η = K·γ̇^(n−1)\n"
        f"n = {n_index:.3f}\n"
        f"K = {k_index:.3g}\n"
        f"R² = {r2:.3f}",
        transform=ax.transAxes,
        fontsize=10,
        bbox={"boxstyle": "round", "facecolor": "white", "alpha": 0.92, "edgecolor": "#d6dbe7"},
    )

    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)
    figure_path = output_path / "flow_curve_analysis.png"
    figure.tight_layout()
    figure.savefig(figure_path, dpi=300, bbox_inches="tight")

    return {
        "K": float(k_index),
        "n": float(n_index),
        "r2": float(r2),
        "viscosity_1s_pa_s": viscosity_1s,
        "n_minus_1": float(n_index - 1),
        "factor_per_10x": fit_factor,
        "factor_percent": fit_factor * 100,
        "fit_min_shear_rate": fit_min,
        "fit_max_shear_rate": fit_max,
        "fit_region_indices": (fit_start, fit_end),
        "fit_region_point_count": int(fit_end - fit_start),
        "fit_quality_label": fit_label,
        "fit_quality_comment": fit_comment,
        "shear_thinning_grade_cn": shear_grade_cn,
        "shear_thinning_grade_en": shear_grade_en,
        "full_curve_prediction": full_curve_pred,
        "selected_region_prediction": region_pred,
        "selected_shear_rate": shear_rate.iloc[fit_start:fit_end].to_numpy(dtype=float),
        "selected_viscosity": viscosity.iloc[fit_start:fit_end].to_numpy(dtype=float),
        "shear_rate": shear_rate.to_numpy(dtype=float),
        "viscosity": viscosity.to_numpy(dtype=float),
        "figure": figure,
        "figure_path": str(figure_path),
    }
