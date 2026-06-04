from __future__ import annotations

from typing import Dict


def build_material_profile(payload: Dict[str, str]) -> Dict[str, str]:
    return {
        "material_name": payload.get("material_name", "").strip(),
        "hydrogel_category": payload.get("hydrogel_category", "").strip(),
        "formulation": payload.get("formulation", "").strip(),
        "composition": payload.get("composition", "").strip(),
        "concentration": payload.get("concentration", "").strip(),
        "crosslinking": payload.get("crosslinking", "").strip(),
        "storage_condition": payload.get("storage_condition", "").strip(),
    }
