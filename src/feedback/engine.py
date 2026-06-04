from __future__ import annotations

from typing import Dict


def update_window_from_feedback(window: Dict[str, object], feedback: Dict[str, object]) -> Dict[str, object]:
    if not window:
        return {}

    updated = dict(window)
    failure_mode = str(feedback.get("failure_mode", "")).lower()

    pressure = list(updated.get("pressure_range_kpa", []))
    speed = list(updated.get("speed_range_mm_s", []))

    if failure_mode == "under-extrusion" and pressure:
        updated["pressure_range_kpa"] = [value + 10 for value in pressure]
    elif failure_mode == "spreading" and speed:
        updated["speed_range_mm_s"] = [max(1, value + 1) for value in speed]
    elif failure_mode == "clogging" and pressure:
        updated["pressure_range_kpa"] = [max(10, value - 10) for value in pressure]
    elif failure_mode == "collapse" and speed:
        updated["speed_range_mm_s"] = [max(1, value - 1) for value in speed]

    updated["last_feedback_action"] = failure_mode or "none"
    return updated
