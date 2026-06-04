from __future__ import annotations


def recommend_gate_tests(risks: list[str], complexity: str, lang: str) -> dict:
    tests: list[str] = []
    if any("堵" in risk or "clog" in risk.lower() for risk in risks):
        tests.append(
            "先做 3 级气压单线连续性测试，记录起挤延迟和断丝点。"
            if lang == "zh"
            else "Run a 3-level pressure single-line continuity test and record start-up delay plus break points."
        )
    if any("塌" in risk or "retention" in risk.lower() or "collapse" in risk.lower() for risk in risks):
        tests.append(
            "做 2 层和 4 层堆高测试，比较线宽增厚和角点塌陷。"
            if lang == "zh"
            else "Run 2-layer and 4-layer stackability tests and compare line broadening plus corner collapse."
        )
    if not tests:
        tests.append(
            "先做单线连续性、90 度转角和 3x3 小网格三项基础门槛测试。"
            if lang == "zh"
            else "Start with three gate tests: single-line continuity, 90-degree corner turning, and a 3x3 mini-grid."
        )

    if complexity in {"high", "very_high"}:
        tests.append(
            "因为目标复杂度较高，再补一个悬跨或细柱稳定性测试。"
            if lang == "zh"
            else "Because the target complexity is high, add one span or thin-pillar stability test."
        )

    return {
        "current_judgment": [
            (
                "在没有充分流变数据前，不建议直接做大范围参数扫描，先用低成本门槛测试判断材料是否值得继续。"
                if lang == "zh"
                else "Without enough rheology evidence, avoid broad parameter scans first and use low-cost gate tests to decide whether the material is worth pushing forward."
            )
        ],
        "basis": [
            (
                f"当前风险主要来自：{', '.join(risks[:3])}。"
                if lang == "zh"
                else f"The current risks are mainly: {', '.join(risks[:3])}."
            )
        ],
        "next_step": tests,
        "required_data": [
            (
                "每个测试点的气压、速度、线宽和标签定义。"
                if lang == "zh"
                else "Pressure, speed, line width, and label definition for each test point."
            )
        ],
    }
