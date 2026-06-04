from __future__ import annotations

from typing import Dict

import numpy as np
import pandas as pd

from src.rheology.flow_curve import FlowCurveAnalysisError


def analyze_amplitude_sweep(
    df: pd.DataFrame,
    strain_col: str,
    g_prime_col: str,
    g_double_prime_col: str,
) -> Dict[str, float]:
    if not {strain_col, g_prime_col, g_double_prime_col}.issubset(df.columns):
        raise FlowCurveAnalysisError("Selected amplitude sweep columns were not found.")

    strain = pd.to_numeric(df[strain_col], errors="coerce")
    g_prime = pd.to_numeric(df[g_prime_col], errors="coerce")
    g_double_prime = pd.to_numeric(df[g_double_prime_col], errors="coerce")

    valid = strain.notna() & g_prime.notna() & g_double_prime.notna()
    strain = strain[valid]
    g_prime = g_prime[valid]
    g_double_prime = g_double_prime[valid]

    if len(strain) < 3:
        raise FlowCurveAnalysisError("Amplitude sweep data needs at least 3 valid rows.")

    baseline_g_prime = float(np.mean(g_prime.iloc[: min(5, len(g_prime))]))
    linear_limit = float(strain.iloc[min(4, len(strain) - 1)])
    mean_g_prime = float(np.mean(g_prime.iloc[: min(5, len(g_prime))]))
    mean_g_double_prime = float(np.mean(g_double_prime.iloc[: min(5, len(g_double_prime))]))
    tan_delta = float(mean_g_double_prime / mean_g_prime) if mean_g_prime else np.nan
    g_prime_threshold = baseline_g_prime * 0.90
    below_threshold = np.where(g_prime.to_numpy() < g_prime_threshold)[0]
    if len(below_threshold) > 0:
        linear_limit = float(strain.iloc[int(below_threshold[0])])

    crossover_percent = np.nan
    crossover_candidates = np.where(g_double_prime.to_numpy() >= g_prime.to_numpy())[0]
    if len(crossover_candidates) > 0:
        crossover_percent = float(strain.iloc[int(crossover_candidates[0])])

    return {
        "lver_limit_percent": linear_limit,
        "g_prime_pa": mean_g_prime,
        "g_double_prime_pa": mean_g_double_prime,
        "tan_delta": tan_delta,
        "crossover_strain_percent": crossover_percent,
    }
