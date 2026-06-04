from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd

from src.rheology.flow_curve import FlowCurveAnalysisError


def analyze_thixotropy(
    stage1_df: pd.DataFrame,
    stage2_df: pd.DataFrame,
    stage3_df: pd.DataFrame,
    viscosity_col: str,
    time_col: str | None = None,
    recovery_target_s: float = 30.0,
) -> Dict[str, float]:
    if (
        viscosity_col not in stage1_df.columns
        or viscosity_col not in stage2_df.columns
        or viscosity_col not in stage3_df.columns
    ):
        raise FlowCurveAnalysisError("Selected viscosity column was not found in all thixotropy stages.")

    stage1_viscosity = pd.to_numeric(stage1_df[viscosity_col], errors="coerce").dropna()
    stage2_viscosity = pd.to_numeric(stage2_df[viscosity_col], errors="coerce").dropna()
    stage3_viscosity = pd.to_numeric(stage3_df[viscosity_col], errors="coerce").dropna()

    if stage1_viscosity.empty or stage2_viscosity.empty or stage3_viscosity.empty:
        raise FlowCurveAnalysisError("Thixotropy stages require numeric viscosity values in all three stages.")

    stable_window_points = min(10, len(stage1_viscosity), len(stage2_viscosity), len(stage3_viscosity))
    reference_mean = float(np.mean(stage1_viscosity.iloc[-stable_window_points:]))
    breakdown_mean = float(np.mean(stage2_viscosity.iloc[-stable_window_points:]))
    recovered_mean = float(np.mean(stage3_viscosity.iloc[-stable_window_points:]))
    minimum_recovery_viscosity = float(np.min(stage3_viscosity))
    shear_thinning_ratio = float(reference_mean / breakdown_mean) if breakdown_mean else np.nan

    target_recovery_viscosity = np.nan
    target_recovery_percent = np.nan
    time_to_50_percent_s = np.nan
    time_to_80_percent_s = np.nan
    if time_col and time_col in stage3_df.columns:
        recovery_time = pd.to_numeric(stage3_df[time_col], errors="coerce")
        valid = recovery_time.notna() & pd.to_numeric(stage3_df[viscosity_col], errors="coerce").notna()
        if valid.any():
            time_values = recovery_time[valid].reset_index(drop=True)
            viscosity_values = pd.to_numeric(stage3_df.loc[valid, viscosity_col], errors="coerce").reset_index(drop=True)
            nearest_index = (time_values - recovery_target_s).abs().idxmin()
            target_recovery_viscosity = float(viscosity_values.iloc[int(nearest_index)])
            target_recovery_percent = (
                float((target_recovery_viscosity / reference_mean) * 100) if reference_mean else np.nan
            )
            target_50 = 0.5 * reference_mean
            target_80 = 0.8 * reference_mean
            reached_50 = time_values[viscosity_values >= target_50]
            reached_80 = time_values[viscosity_values >= target_80]
            if not reached_50.empty:
                time_to_50_percent_s = float(reached_50.iloc[0])
            if not reached_80.empty:
                time_to_80_percent_s = float(reached_80.iloc[0])

    recovery_percent = float((recovered_mean / reference_mean) * 100) if reference_mean else np.nan

    return {
        "stable_window_points": float(stable_window_points),
        "reference_viscosity_pa_s": reference_mean,
        "breakdown_viscosity_pa_s": breakdown_mean,
        "recovered_viscosity_pa_s": recovered_mean,
        "minimum_recovery_viscosity_pa_s": minimum_recovery_viscosity,
        "shear_thinning_ratio": shear_thinning_ratio,
        "recovery_percent_end": recovery_percent,
        "recovery_target_s": float(recovery_target_s),
        "recovery_viscosity_at_target_pa_s": target_recovery_viscosity,
        "recovery_percent_at_target": target_recovery_percent,
        "time_to_50_percent_recovery_s": time_to_50_percent_s,
        "time_to_80_percent_recovery_s": time_to_80_percent_s,
        "recovery_percent": target_recovery_percent if not np.isnan(target_recovery_percent) else recovery_percent,
    }
