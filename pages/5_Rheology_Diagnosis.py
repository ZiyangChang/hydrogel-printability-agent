from io import BytesIO
from pathlib import Path
import zipfile

import matplotlib.pyplot as plt
import pandas as pd
import streamlit as st

from src.i18n import t
from src.rheology.amplitude_sweep import analyze_amplitude_sweep
from src.rheology.flow_curve import FlowCurveAnalysisError, analyze_flow_curve
from src.rheology.parser import find_best_column
from src.rheology.thixotropy import analyze_thixotropy
from src.shared.case_draft import open_case_draft, save_case_draft_to_library
from src.shared.io import read_csv_with_fallback
from src.shared.ui import apply_page_config, initialize_app_state, inject_base_styles, render_sidebar, render_top_nav


apply_page_config("Rheology Diagnosis")
initialize_app_state()
inject_base_styles()
render_sidebar("rheology")
render_top_nav()

lang = st.session_state.lang
sample_root = Path("sample_data") / "white_silicone_2026-04-20" / "rheology"

st.markdown(
    """
    <style>
    .rheo-banner {
        border: 1px solid rgba(127, 127, 127, 0.18);
        border-radius: 18px;
        padding: 14px 16px;
        background: color-mix(in srgb, var(--secondary-background-color) 92%, var(--background-color) 8%);
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.05);
        margin-bottom: 14px;
    }
    .rheo-score-card {
        border: 1px solid rgba(127, 127, 127, 0.18);
        border-radius: 18px;
        padding: 16px 18px;
        background: color-mix(in srgb, var(--secondary-background-color) 94%, var(--background-color) 6%);
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.05);
        min-height: 116px;
    }
    .rheo-score-label {
        font-size: 0.95rem;
        color: color-mix(in srgb, var(--text-color) 78%, transparent);
        margin-bottom: 0.35rem;
    }
    .rheo-score-value {
        font-size: 2rem;
        font-weight: 800;
        line-height: 1.05;
    }
    .rheo-card {
        border: 1px solid rgba(127, 127, 127, 0.18);
        border-radius: 22px;
        padding: 18px 18px 14px 18px;
        background: color-mix(in srgb, var(--secondary-background-color) 94%, var(--background-color) 6%);
        box-shadow: 0 8px 22px rgba(0, 0, 0, 0.05);
        margin-bottom: 16px;
    }
    .rheo-card h3 {
        margin-bottom: 0.35rem;
    }
    .rheo-card p {
        color: color-mix(in srgb, var(--text-color) 80%, transparent);
        line-height: 1.7;
    }
    .rheo-metric-tile {
        border: 1px solid rgba(127, 127, 127, 0.16);
        border-radius: 16px;
        padding: 12px 14px;
        background: color-mix(in srgb, var(--secondary-background-color) 96%, var(--background-color) 4%);
        min-height: 96px;
        margin-bottom: 10px;
    }
    .rheo-metric-label {
        font-size: 0.82rem;
        color: color-mix(in srgb, var(--text-color) 74%, transparent);
        margin-bottom: 0.4rem;
    }
    .rheo-metric-value {
        font-size: 1.8rem;
        font-weight: 800;
        line-height: 1.08;
        color: #2d6cdf;
    }
    .rheo-metric-sub {
        font-size: 0.84rem;
        color: color-mix(in srgb, var(--text-color) 78%, transparent);
        margin-top: 0.35rem;
    }
    .rheo-note-box {
        border: 1px solid rgba(127, 127, 127, 0.16);
        border-radius: 16px;
        padding: 14px 15px;
        background: color-mix(in srgb, var(--secondary-background-color) 96%, var(--background-color) 4%);
        margin-bottom: 10px;
    }
    .rheo-note-box h4 {
        margin: 0 0 0.55rem 0;
        font-size: 1rem;
    }
    .rheo-note-box p,
    .rheo-note-box li {
        font-size: 0.92rem;
        line-height: 1.7;
        color: color-mix(in srgb, var(--text-color) 82%, transparent);
    }
    .rheo-note-box ul {
        margin: 0;
        padding-left: 1.1rem;
    }
    .rheo-gauge-wrap {
        margin-top: 0.35rem;
        margin-bottom: 0.55rem;
    }
    .rheo-gauge-track {
        position: relative;
        height: 12px;
        border-radius: 999px;
        background: linear-gradient(90deg, #57b67a 0%, #9fd59d 24%, #f3d77a 50%, #f49b68 74%, #dc5a5a 100%);
    }
    .rheo-gauge-marker {
        position: absolute;
        top: -10px;
        width: 2px;
        height: 32px;
        background: #2d6cdf;
    }
    .rheo-gauge-badge {
        position: absolute;
        top: -30px;
        transform: translateX(-50%);
        background: #2d6cdf;
        color: white;
        font-size: 0.75rem;
        padding: 2px 8px;
        border-radius: 999px;
        white-space: nowrap;
    }
    .rheo-gauge-labels {
        display: grid;
        grid-template-columns: repeat(5, 1fr);
        gap: 6px;
        margin-top: 8px;
        font-size: 0.72rem;
        color: color-mix(in srgb, var(--text-color) 72%, transparent);
        text-align: center;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def load_dataframe(uploaded_file, fallback_path: Path | None = None) -> pd.DataFrame | None:
    if uploaded_file is not None:
        return read_csv_with_fallback(uploaded_file)
    if fallback_path is not None and fallback_path.exists():
        return read_csv_with_fallback(fallback_path)
    return None


def build_folder_zip(folder: Path) -> bytes:
    buffer = BytesIO()
    with zipfile.ZipFile(buffer, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for file_path in folder.rglob("*"):
            if file_path.is_file():
                archive.write(file_path, arcname=file_path.relative_to(folder))
    return buffer.getvalue()


def pick_uploaded_file(uploaded_files, filename: str):
    if not uploaded_files:
        return None
    for uploaded in uploaded_files:
        if Path(uploaded.name).name.lower() == filename.lower():
            return uploaded
    return None


def plot_amplitude(df: pd.DataFrame, strain_col: str, g_prime_col: str, g_double_prime_col: str):
    figure, ax = plt.subplots(figsize=(7.2, 4.8))
    strain = pd.to_numeric(df[strain_col], errors="coerce")
    g_prime = pd.to_numeric(df[g_prime_col], errors="coerce")
    g_double_prime = pd.to_numeric(df[g_double_prime_col], errors="coerce")
    valid = strain.notna() & g_prime.notna() & g_double_prime.notna()
    ax.loglog(strain[valid], g_prime[valid], label="G'")
    ax.loglog(strain[valid], g_double_prime[valid], label='G"')
    ax.set_xlabel("Strain (%)")
    ax.set_ylabel("Modulus (Pa)")
    ax.set_title("Amplitude Sweep")
    ax.grid(True, which="both", linestyle="--", alpha=0.35)
    ax.legend()
    figure.tight_layout()
    return figure


def plot_thix(stage1_df: pd.DataFrame, stage2_df: pd.DataFrame, stage3_df: pd.DataFrame, viscosity_col: str):
    figure, ax = plt.subplots(figsize=(7.2, 4.8))
    for label, stage_df in [("Stage 1", stage1_df), ("Stage 2", stage2_df), ("Stage 3", stage3_df)]:
        series = pd.to_numeric(stage_df[viscosity_col], errors="coerce").dropna().reset_index(drop=True)
        ax.plot(series.index, series, label=label)
    ax.set_xlabel("Sequence")
    ax.set_ylabel("Viscosity (Pa·s)")
    ax.set_yscale("log")
    ax.set_title("Three-Stage Thixotropy / Recovery")
    ax.grid(True, linestyle="--", alpha=0.35)
    ax.legend()
    figure.tight_layout()
    return figure


def plot_thix_summary(thix_result: dict):
    figure, axes = plt.subplots(1, 2, figsize=(9.2, 4.0))
    axes[0].bar(
        ["Initial", "High shear", "Recovered"],
        [
            thix_result.get("reference_viscosity_pa_s", 0),
            thix_result.get("breakdown_viscosity_pa_s", 0),
            thix_result.get("recovered_viscosity_pa_s", 0),
        ],
        color=["#3366cc", "#ff8c42", "#2ca25f"],
    )
    axes[0].set_ylabel("Viscosity (Pa·s)")
    axes[0].set_title("Stable-Segment Viscosities")
    axes[1].bar(
        ["Initial / high-shear", "Recovery ratio (%)"],
        [thix_result.get("shear_thinning_ratio", 0), thix_result.get("recovery_percent_end", 0)],
        color=["#6a5acd", "#20b2aa"],
    )
    axes[1].set_title("Derived Recovery Metrics")
    axes[1].tick_params(axis="x", rotation=8)
    figure.tight_layout()
    return figure


def safe_options(columns: list[str]) -> list[str]:
    return columns if columns else ["_"]


def classify_extrusion(summary: dict) -> str:
    viscosity = float(summary.get("viscosity_1s_pa_s", 0) or 0)
    n_index = float(summary.get("n_index", 1) or 1)
    if 250 <= viscosity <= 2500 and n_index < 0.6:
        return "Favorable"
    if 100 <= viscosity <= 4000 and n_index < 0.8:
        return "Moderate"
    return "Risky"


def classify_shape_retention(summary: dict) -> str:
    g_prime = float(summary.get("g_prime_pa", 0) or 0)
    g_double_prime = float(summary.get("g_double_prime_pa", 0) or 0)
    tan_delta = float(summary.get("tan_delta", 1) or 1)
    lver_limit = float(summary.get("lver_limit_percent", 0) or 0)
    if g_prime > g_double_prime and tan_delta < 0.6 and lver_limit >= 1.0:
        return "Favorable"
    if g_prime > g_double_prime and tan_delta < 1.0:
        return "Moderate"
    return "Risky"


def classify_recovery(summary: dict) -> str:
    recovery_ratio = float(summary.get("recovery_percent_end", 0) or 0)
    if recovery_ratio >= 70:
        return "Good"
    if recovery_ratio >= 40:
        return "Moderate"
    return "Poor"


def score_color(label: str) -> str:
    mapping = {
        "Favorable": "#2ca25f",
        "Good": "#2ca25f",
        "Moderate": "#f39c12",
        "Risky": "#d9534f",
        "Poor": "#d9534f",
    }
    return mapping.get(label, "var(--text-color)")


def rheo_note_box(title: str, body: str) -> None:
    st.markdown(
        f"""
        <div class="rheo-note-box">
            <h4>{title}</h4>
            <p>{body}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )


def rheo_metric_tile(label: str, value: str, sublabel: str = "") -> None:
    st.markdown(
        f"""
        <div class="rheo-metric-tile">
            <div class="rheo-metric-label">{label}</div>
            <div class="rheo-metric-value">{value}</div>
            <div class="rheo-metric-sub">{sublabel}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_n_gauge(n_value: float) -> None:
    clamped = min(max(n_value, 0.0), 1.0)
    left_percent = (1.0 - clamped) * 100
    labels = (
        ["接近牛顿流体", "弱", "中等", "强", "极强"]
        if lang == "zh"
        else ["Near-Newtonian", "Weak", "Moderate", "Strong", "Extreme"]
    )
    st.markdown(
        f"""
        <div class="rheo-gauge-wrap">
            <div class="rheo-gauge-track">
                <div class="rheo-gauge-marker" style="left:{left_percent}%;"></div>
                <div class="rheo-gauge-badge" style="left:{left_percent}%;">{n_value:.3f}</div>
            </div>
            <div class="rheo-gauge-labels">
                <div>{labels[0]}</div>
                <div>{labels[1]}</div>
                <div>{labels[2]}</div>
                <div>{labels[3]}</div>
                <div>{labels[4]}</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_summary_cards(summary: dict) -> tuple[str, str, str]:
    extrusion = classify_extrusion(summary)
    retention = classify_shape_retention(summary)
    recovery = classify_recovery(summary)
    cols = st.columns(3)
    cards = [
        ("Extrusion", "挤出性能" if lang == "zh" else "Extrusion", extrusion),
        ("Shape retention", "形状保持" if lang == "zh" else "Shape retention", retention),
        ("Recovery", "恢复能力" if lang == "zh" else "Recovery", recovery),
    ]
    for idx, (_, local_label, value) in enumerate(cards):
        cols[idx].markdown(
            f"""
            <div class="rheo-score-card">
                <div class="rheo-score-label">{local_label}</div>
                <div class="rheo-score-value" style="color:{score_color(value)};">{value}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    return extrusion, retention, recovery


def render_conclusion_summary(summary: dict) -> None:
    extrusion, retention, recovery = render_summary_cards(summary)
    recovery_percent = float(summary.get("recovery_percent_end", summary.get("recovery_percent", 0)) or 0)
    g_prime = float(summary.get("g_prime_pa", 0) or 0)
    g_double_prime = float(summary.get("g_double_prime_pa", 0) or 0)

    if lang == "zh":
        title = "### 流变分析结论"
        overview = f"当前样品表现出 {extrusion} 的挤出潜力、{retention} 的形状保持，以及 {recovery} 的剪切后恢复能力。"
        focus = (
            f"整体上已经可以继续围绕打印窗口做验证，但恢复率约 {recovery_percent:.1f}%，后续仍建议重点关注沉积后的结构重建。"
            if recovery_percent >= 50
            else f"当前最需要关注的是剪切后恢复偏弱，恢复率约 {recovery_percent:.1f}%，这会直接影响沉积后的稳定性。"
        )
        modulus = (
            f"G' 约 {g_prime:.1f} Pa，G\" 约 {g_double_prime:.1f} Pa，可作为后续比较不同配方或工艺条件时的基线。"
            if g_prime and g_double_prime
            else "建议把三项结果结合理解，不要只依据单一指标判断是否可打印。"
        )
    else:
        title = "### Rheology conclusion"
        overview = (
            f"The sample shows {extrusion} extrusion potential, {retention} shape retention, "
            f"and {recovery} post-shear recovery."
        )
        focus = (
            f"It is reasonable to continue printing validation, although recovery is about {recovery_percent:.1f}% and should still be watched closely."
            if recovery_percent >= 50
            else f"The main concern is weak post-shear rebuilding, with recovery around {recovery_percent:.1f}%."
        )
        modulus = (
            f"G' is about {g_prime:.1f} Pa and G\" is about {g_double_prime:.1f} Pa, which can serve as a baseline for later comparisons."
            if g_prime and g_double_prime
            else "Interpret the three rheology views together instead of relying on a single metric."
        )

    st.markdown(title)
    st.markdown(
        f'<div class="rheo-banner"><p>{overview}</p><p>{focus}</p><p>{modulus}</p></div>',
        unsafe_allow_html=True,
    )


def render_flow_panel(flow_result: dict) -> None:
    st.markdown('<div class="rheo-card">', unsafe_allow_html=True)
    st.markdown("### Flow Curve | 流动曲线" if lang == "zh" else "### Flow Curve")
    st.markdown(
        "判断墨水在喷嘴剪切下是否容易挤出，并结合幂律拟合理解低剪切稠度与剪切变稀程度。"
        if lang == "zh"
        else "Judge whether the ink can be extruded easily under nozzle shear, then interpret low-shear consistency and shear-thinning from the power-law fit."
    )
    left, right = st.columns([1.35, 1.0], gap="large")
    with left:
        st.pyplot(flow_result["figure"], width="stretch")
    with right:
        metric_cols = st.columns(2)
        with metric_cols[0]:
            rheo_metric_tile("η(1 s^-1)", f"{flow_result['viscosity_1s_pa_s']:.0f} Pa·s")
            rheo_metric_tile("K", f"{flow_result['K']:.0f}")
        with metric_cols[1]:
            grade = flow_result.get("shear_thinning_grade_en", "")
            if lang == "zh":
                grade = flow_result.get("shear_thinning_grade_cn", grade)
            rheo_metric_tile("n", f"{flow_result['n']:.3f}", grade)
            rheo_metric_tile("R²", f"{flow_result['r2']:.3f}")

        rheo_note_box(
            "模型说明" if lang == "zh" else "Model note",
            (
                "系统会自动识别 log-log 曲线上近似线性的幂律区间，并代入幂律模型 η = K·γ^(n-1) 进行拟合。n 描述剪切速率升高时黏度下降的程度，K 反映整体稠度水平。"
                if lang == "zh"
                else "The system auto-detects a near-linear power-law region on the log-log curve and fits η = K·γ^(n-1). Here n describes the degree of shear thinning, while K reflects overall consistency."
            ),
        )
        st.markdown(
            f"""
            <div class="rheo-note-box">
                <h4>{"如何理解 n 值？" if lang == "zh" else "How to read n"}</h4>
            """,
            unsafe_allow_html=True,
        )
        render_n_gauge(float(flow_result["n"]))
        st.markdown(
            (
                f"当前样品的 n = {flow_result['n']:.3f}，属于明显剪切变稀。剪切速率每提高 10 倍，黏度约下降到原来的 {flow_result['factor_percent']:.0f}%。"
                if lang == "zh"
                else f"The current sample has n = {flow_result['n']:.3f}, indicating clear shear thinning. Every 10x increase in shear rate reduces viscosity to about {flow_result['factor_percent']:.0f}% of its previous value."
            )
        )
        st.markdown("</div>", unsafe_allow_html=True)
        rheo_note_box(
            "低剪切黏度意味着什么？" if lang == "zh" else "What low-shear viscosity means",
            (
                f"η(1 s^-1) = {flow_result['viscosity_1s_pa_s']:.0f} Pa·s，可作为静置、上样或刚沉积时的黏度参考。较高数值有利于减少铺展，但也可能提高挤出阻力和堵头风险。"
                if lang == "zh"
                else f"η(1 s^-1) = {flow_result['viscosity_1s_pa_s']:.0f} Pa·s can be used as a low-shear reference for resting and deposition. Higher values often reduce spreading, but they can also increase extrusion resistance and clogging risk."
            ),
        )
    with st.expander("Advanced details", expanded=False):
        advanced_df = pd.DataFrame(
            [
                ["Fit region", f"{flow_result['fit_min_shear_rate']:.3g}-{flow_result['fit_max_shear_rate']:.3g} s^-1"],
                ["log-log slope", f"{flow_result['n_minus_1']:.3f}"],
                ["10x shear-rate factor", f"{flow_result['factor_per_10x']:.3f}"],
                ["Fit quality", flow_result["fit_quality_label"]],
            ],
            columns=["Detail", "Value"],
        )
        st.dataframe(advanced_df, width="stretch", hide_index=True)
    st.markdown("</div>", unsafe_allow_html=True)


def render_amplitude_panel(amp_result: dict, amp_figure) -> None:
    st.markdown('<div class="rheo-card">', unsafe_allow_html=True)
    st.markdown("### Amplitude Sweep | 振幅扫描" if lang == "zh" else "### Amplitude Sweep")
    st.markdown(
        "判断沉积后形状保持潜力，重点看 G'、G\"、tan delta 和线性黏弹区范围。"
        if lang == "zh"
        else "Judge post-deposition shape retention by examining G', G\", tan delta, and the linear viscoelastic range."
    )
    left, right = st.columns([1.15, 1.0], gap="large")
    with left:
        st.pyplot(amp_figure, width="stretch")
    with right:
        top_metrics = st.columns(2)
        with top_metrics[0]:
            rheo_metric_tile("G' plateau", f"{amp_result['g_prime_pa']:.1f} Pa")
            rheo_metric_tile("tan delta", f"{amp_result['tan_delta']:.3f}")
        with top_metrics[1]:
            rheo_metric_tile('G" plateau', f"{amp_result['g_double_prime_pa']:.1f} Pa")
            rheo_metric_tile("LVER limit", f"{amp_result['lver_limit_percent']:.3f}%")

        rheo_note_box(
            "读图要点" if lang == "zh" else "How to read this",
            (
                "若 G' > G\" 且 tan delta < 1，通常说明弹性主导，更利于沉积后保持形状。LVER limit 越小，说明材料能承受的稳定形变范围越窄。"
                if lang == "zh"
                else "If G' > G\" and tan delta < 1, the material is usually elastic-dominant and better for post-deposition shape retention. A smaller LVER limit means the stable deformation window is narrow."
            ),
        )
        crossover = amp_result.get("crossover_strain_percent")
        crossover_text = (
            "测量范围内未观察到 G' / G\" crossover。"
            if pd.isna(crossover)
            else f"G' / G\" crossover 出现在约 {crossover:.3f}% 应变。"
        )
        if lang != "zh":
            crossover_text = (
                "No G' / G\" crossover was observed in the measured range."
                if pd.isna(crossover)
                else f"G' / G\" crossover appears at about {crossover:.3f}% strain."
            )
        rheo_note_box("补充说明" if lang == "zh" else "Additional note", crossover_text)
    st.markdown("</div>", unsafe_allow_html=True)


def render_thixotropy_panel(thix_result: dict, curve_figure, summary_figure) -> None:
    st.markdown('<div class="rheo-card">', unsafe_allow_html=True)
    st.markdown("### Thixotropy / Recovery | 触变恢复" if lang == "zh" else "### Thixotropy / Recovery")
    st.markdown(
        "判断材料经历喷嘴高剪切后，能否快速重建结构并恢复沉积稳定性。"
        if lang == "zh"
        else "Judge whether the material can rebuild structure quickly after nozzle-like high shear."
    )
    top_left, top_right = st.columns(2, gap="large")
    top_left.pyplot(curve_figure, width="stretch")
    top_right.pyplot(summary_figure, width="stretch")
    metrics = st.columns(4)
    with metrics[0]:
        rheo_metric_tile("Initial", f"{thix_result['reference_viscosity_pa_s']:.1f} Pa·s")
    with metrics[1]:
        rheo_metric_tile("High shear", f"{thix_result['breakdown_viscosity_pa_s']:.3f} Pa·s")
    with metrics[2]:
        rheo_metric_tile("Recovered", f"{thix_result['recovered_viscosity_pa_s']:.1f} Pa·s")
    with metrics[3]:
        rheo_metric_tile("Recovery", f"{thix_result['recovery_percent_end']:.1f}%")
    note_cols = st.columns([1.1, 0.9], gap="large")
    with note_cols[0]:
        rheo_note_box(
            "恢复率意味着什么？" if lang == "zh" else "What recovery means",
            (
                "恢复率越高，通常越有利于沉积后快速重建结构。如果恢复率偏低，建议优先优化体系状态，而不是直接扩大打印参数扫描。"
                if lang == "zh"
                else "A higher recovery ratio usually supports faster structural rebuilding after deposition. If recovery is limited, optimize the material state before expanding print-parameter scans."
            ),
        )
    with note_cols[1]:
        t50 = thix_result.get("time_to_50_percent_recovery_s")
        t80 = thix_result.get("time_to_80_percent_recovery_s")
        detail_lines = [
            (
                f"达到 50% 恢复所需时间：{'未达到' if pd.isna(t50) else f'{t50:.1f} s'}"
                if lang == "zh"
                else f"Time to 50% recovery: {'not reached' if pd.isna(t50) else f'{t50:.1f} s'}"
            ),
            (
                f"达到 80% 恢复所需时间：{'未达到' if pd.isna(t80) else f'{t80:.1f} s'}"
                if lang == "zh"
                else f"Time to 80% recovery: {'not reached' if pd.isna(t80) else f'{t80:.1f} s'}"
            ),
        ]
        st.markdown(
            f"""
            <div class="rheo-note-box">
                <h4>{"恢复速度" if lang == "zh" else "Recovery speed"}</h4>
                <ul><li>{detail_lines[0]}</li><li>{detail_lines[1]}</li></ul>
            </div>
            """,
            unsafe_allow_html=True,
        )
    st.markdown("</div>", unsafe_allow_html=True)


st.title(t(lang, "rheology_page.title"))
st.caption(t(lang, "rheology_page.caption"))

use_example = st.toggle(t(lang, "rheology_page.load_example_setup"), value=True)
with st.expander("示例测试设置 / Sample data test setup", expanded=use_example):
    st.markdown(
        """
        **Bundled sample configuration**

        - Instrument: rotational rheometer
        - Geometry: 40 mm parallel plate
        - Flow curve: shear-rate sweep, 0.1 to 1000 s^-1, about 5 min
        - Amplitude sweep: strain sweep, 0.1% to 100%
        - Thixotropy: three-stage protocol, 0.1 -> 100 -> 0.1 s^-1
        - Stage durations: 60 s, 60 s, then extended recovery tracking in stage 3
        """
        if lang != "zh"
        else """
        **示例测试设置**

        - 仪器：旋转流变仪
        - 几何结构：40 mm 平行板
        - 流动曲线：剪切速率扫描，0.1 到 1000 s^-1，总时长约 5 min
        - 振幅扫描：应变扫描，0.1% 到 100%
        - 触变恢复：三段式协议，0.1 -> 100 -> 0.1 s^-1
        - 各阶段时长：60 s、60 s，随后在第三阶段延长恢复跟踪
        """,
    )
flow_upload = st.file_uploader(t(lang, "rheology_page.flow_curve"), type=["csv"])
amp_upload = st.file_uploader(t(lang, "rheology_page.amplitude"), type=["csv"])
thix1_upload = st.file_uploader(t(lang, "rheology_page.thix_stage1"), type=["csv"])
thix2_upload = st.file_uploader(t(lang, "rheology_page.thix_stage2"), type=["csv"])
thix3_upload = st.file_uploader(t(lang, "rheology_page.thix_stage3"), type=["csv"])

st.download_button(
    "下载测试硅胶流变示例文件夹（zip）" if lang == "zh" else "Download white silicone rheology sample folder (zip)",
    data=build_folder_zip(sample_root),
    file_name="white_silicone_rheology_sample.zip",
    mime="application/zip",
    key="download_rheology_sample_zip",
)

folder_uploads = st.file_uploader(
    "直接上传流变文件夹（可一次选择整个文件夹）" if lang == "zh" else "Upload rheology folder directly",
    type=["csv", "xlsx"],
    accept_multiple_files="directory",
    key="rheology_folder_upload",
)

flow_folder_file = pick_uploaded_file(folder_uploads, "flow_curve.csv")
amp_folder_file = pick_uploaded_file(folder_uploads, "amplitude_sweep.csv")
thix1_folder_file = pick_uploaded_file(folder_uploads, "thixotropy_stage1.csv")
thix2_folder_file = pick_uploaded_file(folder_uploads, "thixotropy_stage2.csv")
thix3_folder_file = pick_uploaded_file(folder_uploads, "thixotropy_stage3.csv")

flow_df = load_dataframe(flow_folder_file or flow_upload, sample_root / "flow_curve" / "flow_curve.csv" if use_example else None)
amp_df = load_dataframe(amp_folder_file or amp_upload, sample_root / "amplitude_sweep" / "amplitude_sweep.csv" if use_example else None)
stage1_df = load_dataframe(thix1_folder_file or thix1_upload, sample_root / "thixotropy" / "thixotropy_stage1.csv" if use_example else None)
stage2_df = load_dataframe(thix2_folder_file or thix2_upload, sample_root / "thixotropy" / "thixotropy_stage2.csv" if use_example else None)
stage3_df = load_dataframe(thix3_folder_file or thix3_upload, sample_root / "thixotropy" / "thixotropy_stage3.csv" if use_example else None)

flow_cols = list(flow_df.columns) if flow_df is not None else []
amp_cols = list(amp_df.columns) if amp_df is not None else []
thix_cols = list(stage1_df.columns) if stage1_df is not None else []

with st.expander(t(lang, "rheology_page.adjust_columns"), expanded=False):
    flow_shear_default = find_best_column(flow_cols, [["shear", "rate"], ["rate"], ["剪切", "速率"]]) if flow_cols else None
    flow_viscosity_default = find_best_column(flow_cols, [["viscos"], ["黏度"], ["粘度"]]) if flow_cols else None
    amp_strain_default = find_best_column(amp_cols, [["strain"], ["应变"]]) if amp_cols else None
    amp_g_prime_default = find_best_column(amp_cols, [["g'"], ["elastic"]]) if amp_cols else None
    amp_g_double_prime_default = find_best_column(amp_cols, [['g"'], ["viscous"]]) if amp_cols else None
    thix_viscosity_default = find_best_column(thix_cols, [["viscos"], ["黏度"], ["粘度"]]) if thix_cols else None

    flow_shear_col = st.selectbox("flow shear", safe_options(flow_cols), index=flow_cols.index(flow_shear_default) if flow_cols and flow_shear_default in flow_cols else 0, disabled=not flow_cols, label_visibility="collapsed")
    flow_viscosity_col = st.selectbox("flow viscosity", safe_options(flow_cols), index=flow_cols.index(flow_viscosity_default) if flow_cols and flow_viscosity_default in flow_cols else 0, disabled=not flow_cols, label_visibility="collapsed")
    amp_strain_col = st.selectbox("amp strain", safe_options(amp_cols), index=amp_cols.index(amp_strain_default) if amp_cols and amp_strain_default in amp_cols else 0, disabled=not amp_cols, label_visibility="collapsed")
    amp_g_prime_col = st.selectbox("amp g prime", safe_options(amp_cols), index=amp_cols.index(amp_g_prime_default) if amp_cols and amp_g_prime_default in amp_cols else 0, disabled=not amp_cols, label_visibility="collapsed")
    amp_g_double_prime_col = st.selectbox("amp g double prime", safe_options(amp_cols), index=amp_cols.index(amp_g_double_prime_default) if amp_cols and amp_g_double_prime_default in amp_cols else 0, disabled=not amp_cols, label_visibility="collapsed")
    thix_viscosity_col = st.selectbox("thix viscosity", safe_options(thix_cols), index=thix_cols.index(thix_viscosity_default) if thix_cols and thix_viscosity_default in thix_cols else 0, disabled=not thix_cols, label_visibility="collapsed")

if st.button(t(lang, "rheology_page.extract"), type="primary"):
    try:
        summary: dict = {}
        details: dict = {}
        figures: dict = {}
        if flow_df is not None and flow_cols:
            flow_result = analyze_flow_curve(flow_df, flow_shear_col, flow_viscosity_col)
            summary.update(
                {
                    "viscosity_1s_pa_s": flow_result["viscosity_1s_pa_s"],
                    "n_index": flow_result["n"],
                    "k_index": flow_result["K"],
                    "flow_fit_r2": flow_result["r2"],
                }
            )
            details["flow"] = flow_result
            figures["flow"] = flow_result["figure"]
        if amp_df is not None and amp_cols:
            amp_result = analyze_amplitude_sweep(amp_df, amp_strain_col, amp_g_prime_col, amp_g_double_prime_col)
            summary.update(amp_result)
            details["amplitude"] = amp_result
            figures["amplitude"] = plot_amplitude(amp_df, amp_strain_col, amp_g_prime_col, amp_g_double_prime_col)
        if stage1_df is not None and stage2_df is not None and stage3_df is not None and thix_cols:
            thix_result = analyze_thixotropy(stage1_df, stage2_df, stage3_df, thix_viscosity_col)
            summary.update(thix_result)
            details["thixotropy"] = thix_result
            figures["thix_curve"] = plot_thix(stage1_df, stage2_df, stage3_df, thix_viscosity_col)
            figures["thix_summary"] = plot_thix_summary(thix_result)
        if not summary:
            raise FlowCurveAnalysisError("No compatible rheology inputs were loaded.")
        st.session_state.rheology_summary = summary
        st.session_state.rheology_details = details
        st.session_state.rheology_figures = figures
    except Exception as exc:
        st.error(str(exc))

if st.session_state.rheology_summary:
    flow_result = st.session_state.get("rheology_details", {}).get("flow")
    if flow_result:
        render_flow_panel(flow_result)

    amp_result = st.session_state.get("rheology_details", {}).get("amplitude")
    amp_figure = st.session_state.get("rheology_figures", {}).get("amplitude")
    if amp_result and amp_figure:
        render_amplitude_panel(amp_result, amp_figure)

    thix_result = st.session_state.get("rheology_details", {}).get("thixotropy")
    thix_curve = st.session_state.get("rheology_figures", {}).get("thix_curve")
    thix_summary = st.session_state.get("rheology_figures", {}).get("thix_summary")
    if thix_result and thix_curve and thix_summary:
        render_thixotropy_panel(thix_result, thix_curve, thix_summary)
    render_conclusion_summary(st.session_state.rheology_summary)

    draft_col1, draft_col2 = st.columns([0.42, 0.58])
    case_name_value = draft_col1.text_input(
        "案例命名（可选）" if lang == "zh" else "Case name (optional)",
        value=st.session_state.material_profile.get("case_name", "") or st.session_state.material_profile.get("material_name", ""),
        key="rheology_case_name",
    )
    if draft_col2.button(
        "保存本轮为案例草稿" if lang == "zh" else "Save this round as a case draft",
        type="secondary",
        width="stretch",
        key="rheology_save_case_draft",
    ):
        st.session_state.material_profile["case_name"] = case_name_value
        save_case_draft_to_library(lang, case_name=case_name_value)
        open_case_draft(lang, case_name=case_name_value)
        st.switch_page("pages/6_Case_Library.py")
