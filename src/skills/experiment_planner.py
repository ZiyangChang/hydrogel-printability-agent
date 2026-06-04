from __future__ import annotations

import pandas as pd


def plan_next_experiments(
    gate_ready: bool,
    best_zone_df: pd.DataFrame | None,
    lang: str,
) -> dict:
    if not gate_ready:
        return {
            "current_judgment": [
                "材料尚未通过基础门槛，不建议直接加密打印参数。"
                if lang == "zh"
                else "The material has not passed the basic gates yet, so parameter densification is premature."
            ],
            "basis": [],
            "next_step": [
                (
                    "先完成单线连续性和堆高测试，再决定是否进入参数优化。"
                    if lang == "zh"
                    else "Finish single-line continuity and stackability tests before parameter optimization."
                )
            ],
            "required_data": [],
        }

    if best_zone_df is None or best_zone_df.empty:
        return {
            "current_judgment": [
                "还没有稳定较优区，因此下一轮应以重新定位起点为主。"
                if lang == "zh"
                else "There is no stable favorable zone yet, so the next round should focus on relocating the starting point."
            ],
            "basis": [],
            "next_step": [
                (
                    "固定一个喷嘴直径，只扫描 3 个气压和 2 个速度，快速重建起始矩阵。"
                    if lang == "zh"
                    else "Fix one nozzle diameter and scan only 3 pressures by 2 speeds to rebuild a compact starting matrix."
                )
            ],
            "required_data": [],
        }

    center_pressure = float(best_zone_df.iloc[:, 0].median())
    center_speed = float(best_zone_df.iloc[:, 1].median())
    experiments = [
        (center_pressure - 10, center_speed),
        (center_pressure + 10, center_speed),
        (center_pressure, center_speed - 1),
        (center_pressure, center_speed + 1),
        (center_pressure, center_speed),
    ]
    return {
        "current_judgment": [
            (
                "已有较优区，下一轮可以用最小实验集做局部放大验证。"
                if lang == "zh"
                else "A favorable zone already exists, so the next round can use a minimal set for local refinement."
            )
        ],
        "basis": [
            (
                f"局部中心约为 {center_pressure:.0f} kPa / {center_speed:.0f} mm/s。"
                if lang == "zh"
                else f"The local center is around {center_pressure:.0f} kPa / {center_speed:.0f} mm/s."
            )
        ],
        "next_step": [
            (
                f"建议测试点：{'; '.join([f'{p:.0f} kPa / {s:.0f} mm/s' for p, s in experiments])}。"
                if lang == "zh"
                else f"Suggested test points: {'; '.join([f'{p:.0f} kPa / {s:.0f} mm/s' for p, s in experiments])}."
            ),
            (
                "同一轮中保持喷嘴和环境条件不变，避免把材料波动误判为参数效应。"
                if lang == "zh"
                else "Keep nozzle and environment fixed within the same round so material drift is not mistaken for parameter effects."
            ),
        ],
        "required_data": [
            (
                "每个点的线宽、角点、层间塌陷和是否连续。"
                if lang == "zh"
                else "Line width, corner quality, interlayer collapse, and continuity at each point."
            )
        ],
    }
