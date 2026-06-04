from __future__ import annotations

from typing import Dict

import pandas as pd


def recommend_window(
    rheology_summary: Dict[str, object],
    assessment_result: Dict[str, object],
    similar_cases: pd.DataFrame,
) -> Dict[str, object]:
    viscosity = float(rheology_summary.get("viscosity_1s_pa_s", 600) or 600)
    recovery = float(rheology_summary.get("recovery_percent", 65) or 65)

    nozzle = 0.41 if viscosity > 1000 else 0.33
    base_pressure = 85 if viscosity < 300 else 115 if viscosity < 1200 else 150
    base_speed = 12 if recovery >= 75 else 9 if recovery >= 60 else 6

    if not similar_cases.empty:
        nozzle = float(similar_cases["nozzle_diameter_mm"].median())
        base_pressure = float(similar_cases["pressure_kpa"].median())
        base_speed = float(similar_cases["speed_mm_s"].median())

    recommendation_strategy = "Baseline + rheology correction"
    if not similar_cases.empty:
        recommendation_strategy = "Baseline + rheology correction + case retrieval"

    pressure_range = [max(20, base_pressure - 25), base_pressure, base_pressure + 25]
    speed_range = [max(1, base_speed - 3), base_speed, base_speed + 3]

    priority_points = [
        {
            "nozzle_mm": nozzle,
            "pressure_kpa": pressure_range[1],
            "speed_mm_s": speed_range[1],
            "priority": "High",
        },
        {
            "nozzle_mm": nozzle,
            "pressure_kpa": pressure_range[0],
            "speed_mm_s": speed_range[2],
            "priority": "Medium",
        },
        {
            "nozzle_mm": nozzle,
            "pressure_kpa": pressure_range[2],
            "speed_mm_s": speed_range[0],
            "priority": "Medium",
        },
    ]

    return {
        "grade_context": assessment_result.get("grade", "Pending"),
        "recommendation_strategy": recommendation_strategy,
        "nozzle_diameter_mm": round(nozzle, 2),
        "pressure_range_kpa": pressure_range,
        "speed_range_mm_s": speed_range,
        "priority_points": priority_points,
    }
