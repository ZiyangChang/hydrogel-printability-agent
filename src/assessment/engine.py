from __future__ import annotations

from typing import Dict

import pandas as pd


def run_printability_assessment(
    material_profile: Dict[str, object],
    rheology_summary: Dict[str, object],
    literature_df: pd.DataFrame,
    case_df: pd.DataFrame,
) -> Dict[str, object]:
    score = 0
    evidence = []
    risks = []
    advice = []

    viscosity = float(rheology_summary.get("viscosity_1s_pa_s", 0) or 0)
    n_index = float(rheology_summary.get("n_index", 1) or 1)
    tan_delta = float(rheology_summary.get("tan_delta", 1) or 1)
    recovery = float(rheology_summary.get("recovery_percent", 0) or 0)

    if 250 <= viscosity <= 2500:
        score += 2
        evidence.append("Viscosity falls in a workable extrusion range.")
    else:
        risks.append("Viscosity is outside the typical MVP target window.")
        advice.append("Adjust solids content, temperature, or polymer ratio to retune viscosity.")

    if n_index < 0.6:
        score += 2
        evidence.append("Strong shear-thinning behavior supports extrusion.")
    else:
        risks.append("Weak shear-thinning may cause poor start-stop control.")
        advice.append("Increase structure-forming component or tune crosslinking density.")

    if tan_delta < 0.6:
        score += 2
        evidence.append("Elastic response is likely sufficient for post-deposition shape retention.")
    else:
        risks.append("Viscous-dominant response may cause spreading or collapse.")
        advice.append("Improve elastic network strength before printing.")

    if recovery >= 70:
        score += 2
        evidence.append("Recovery trend suggests good structural rebuild after shear.")
    else:
        risks.append("Low recovery may reduce grid fidelity.")
        advice.append("Explore reversible interactions or resting time before deposition.")

    if not literature_df.empty:
        score += 1
        evidence.append(f"{len(literature_df)} literature prior(s) matched the query.")
    if not case_df.empty:
        score += 1
        evidence.append(f"{len(case_df)} similar case(s) were found in the repository.")

    if score >= 8:
        grade = "High"
    elif score >= 5:
        grade = "Medium"
    else:
        grade = "Low"

    return {
        "material_name": material_profile.get("material_name", "Unknown"),
        "grade": grade,
        "score": score,
        "key_evidence": evidence or ["Limited evidence available in the MVP."],
        "risk_factors": risks or ["No critical risk flags from current heuristics."],
        "optimization_advice": advice or ["Proceed with an initial pressure-speed scan."],
    }
