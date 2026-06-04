from __future__ import annotations


def diagnose_rheology(summary: dict, lang: str) -> dict:
    viscosity = float(summary.get("viscosity_1s_pa_s", 0) or 0)
    n_index = float(summary.get("n_index", 1) or 1)
    tan_delta = float(summary.get("tan_delta", 1) or 1)
    recovery = float(summary.get("recovery_percent", 0) or 0)
    g_prime = float(summary.get("g_prime_pa", 0) or 0)
    g_double_prime = float(summary.get("g_double_prime_pa", 0) or 0)

    risks: list[str] = []
    basis: list[str] = []
    next_step: list[str] = []

    if viscosity < 150 or tan_delta > 0.9:
        risks.append("支撑不足" if lang == "zh" else "insufficient support")
        basis.append(
            f"低剪切黏度约 {viscosity:.1f} Pa·s，tan delta 约 {tan_delta:.2f}，沉积后更容易铺展。"
            if lang == "zh"
            else f"Low-shear viscosity is about {viscosity:.1f} Pa·s and tan delta is about {tan_delta:.2f}, so spreading after deposition is likely."
        )
        next_step.append(
            "先补强形状保持，再做打印参数优化，例如提高固含、降低测试温度或增加弱交联支撑。"
            if lang == "zh"
            else "Strengthen shape retention before parameter tuning, for example by increasing solids, lowering test temperature, or adding mild crosslink support."
        )
    elif viscosity > 3000 and n_index < 0.25:
        risks.append("堵头风险" if lang == "zh" else "clogging risk")
        basis.append(
            f"1 s^-1 黏度约 {viscosity:.1f} Pa·s，n 约 {n_index:.2f}，说明低剪切阻力较高。"
            if lang == "zh"
            else f"The viscosity at 1 s^-1 is about {viscosity:.1f} Pa·s and n is about {n_index:.2f}, indicating high low-shear resistance."
        )
        next_step.append(
            "不要继续加大压力粗扫，先缩小固含或检查喷嘴兼容性，再做窄范围参数扫描。"
            if lang == "zh"
            else "Do not keep broadening pressure scans; first reduce solids or verify nozzle compatibility, then run a narrow parameter scan."
        )
    else:
        risks.append("可继续参数优化" if lang == "zh" else "ready for parameter refinement")
        basis.append(
            "黏度、剪切变稀和形状保持处于可继续探索的区间。"
            if lang == "zh"
            else "Viscosity, shear-thinning, and retention are within a range that supports continued parameter exploration."
        )
        next_step.append(
            "优先沿当前可打印区做局部参数加密，而不是重新做大范围摸底。"
            if lang == "zh"
            else "Prioritize local densification around the current printable region rather than restarting a broad exploratory sweep."
        )

    if recovery < 50:
        risks.append("恢复不足" if lang == "zh" else "insufficient recovery")
        basis.append(
            f"恢复率约 {recovery:.1f}%，说明高剪切后结构重建偏慢。"
            if lang == "zh"
            else f"The recovery ratio is about {recovery:.1f}%, which indicates slow structural rebuilding after high shear."
        )
        next_step.append(
            "建议补做触变恢复优化，或延长沉积后驻留时间再比较线条稳定性。"
            if lang == "zh"
            else "Consider optimizing thixotropic recovery or allowing a longer post-deposition rest time before comparing line stability."
        )

    if g_prime and g_double_prime:
        basis.append(
            f"G' = {g_prime:.1f} Pa, G\" = {g_double_prime:.1f} Pa。"
            if lang == "zh"
            else f"G' = {g_prime:.1f} Pa and G\" = {g_double_prime:.1f} Pa."
        )

    return {
        "current_judgment": [
            (
                "流变数据已经足够支持打印导向的材料状态判断。"
                if lang == "zh"
                else "The rheology data is sufficient for a printability-oriented material-state diagnosis."
            ),
            (
                f"当前重点风险：{', '.join(risks)}。"
                if lang == "zh"
                else f"Current priority risks: {', '.join(risks)}."
            ),
        ],
        "basis": basis,
        "next_step": next_step,
        "required_data": [
            (
                "对应打印点的线宽、层高保持和失败标签，用于把流变指标和打印现象对齐。"
                if lang == "zh"
                else "Line width, layer-height retention, and failure labels from matching print points to align rheology with print behavior."
            )
        ],
    }
