from __future__ import annotations

from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

from src.skills.label_matrix_analyzer import analyze_label_matrix


WORKDIR = Path.cwd()
ASSETS_DIR = WORKDIR / "outputs" / "demo_assets"
CSV_PATH = (
    WORKDIR
    / "sample_data"
    / "white_silicone_2026-04-20"
    / "printing_experiment"
    / "single_line"
    / "white_silicone_026mm_nozzle_single_line.csv"
)
FONT_PATH = Path(r"C:\Windows\Fonts\msyh.ttc")

W = 1480
H = 900
BG = "white"
TEXT = "#222833"
MUTED = "#5e6673"
BORDER = "#d9dee7"
PANEL = "#f8fafc"
PRIMARY = "#6f36a8"
LABEL_COLORS = {
    "0": "#f7d8d8",
    "1": "#f6c8a3",
    "2": "#fff1cc",
    "3": "#e6dcff",
    "": "#ffffff",
}


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int = 20, fill: str = "white", outline: str = BORDER, width: int = 2) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill, outline=outline, width=width)


def text_width(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont) -> int:
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    lines: list[str] = []
    current = ""
    for ch in text:
        trial = current + ch
        if text_width(draw, trial, font) > max_width and current:
            lines.append(current)
            current = ch
        else:
            current = trial
    if current:
        lines.append(current)
    return lines


def draw_header(draw: ImageDraw.ImageDraw, title: str, font_title: ImageFont.FreeTypeFont) -> None:
    draw.rounded_rectangle((0, 0, W, 82), radius=0, fill=PRIMARY)
    draw.text((28, 22), title, font=font_title, fill="white")


def draw_legend(draw: ImageDraw.ImageDraw, x: int, y: int, font_badge: ImageFont.FreeTypeFont, font_text: ImageFont.FreeTypeFont) -> None:
    items = [
        ("0", "不连续"),
        ("1", "连续且较优"),
        ("2", "偏粗/局部堆积"),
        ("3", "锯齿/波折明显"),
    ]
    for idx, (label_value, label_text) in enumerate(items):
        left = x + idx * 340
        rounded(draw, (left, y, left + 310, y + 88), radius=18, fill="white", outline=BORDER, width=1)
        draw.rounded_rectangle((left + 16, y + 16, left + 58, y + 58), radius=14, fill=LABEL_COLORS[label_value])
        badge_w = text_width(draw, label_value, font_badge)
        draw.text((left + 37 - badge_w / 2, y + 22), label_value, font=font_badge, fill=TEXT)
        draw.text((left + 74, y + 28), label_text, font=font_text, fill=TEXT)


def draw_matrix_table(draw: ImageDraw.ImageDraw, x: int, y: int, table_df: pd.DataFrame, font_h2: ImageFont.FreeTypeFont, font_text: ImageFont.FreeTypeFont, font_num: ImageFont.FreeTypeFont, font_small: ImageFont.FreeTypeFont) -> None:
    index_values = list(table_df.index)
    column_values = list(table_df.columns)
    rows = len(index_values)
    cols = len(column_values)
    cell_w = min(66, max(44, int((W - x - 48) / (cols + 1))))
    cell_h = 42

    draw.text((x, y - 36), "标签矩阵", font=font_h2, fill=TEXT)
    draw.text((x + 180, y - 33), "P2 验证数据", font=font_small, fill=MUTED)
    draw.text((x + 14, y + 10), "气压\\速度", font=font_text, fill=TEXT)

    for c, col in enumerate(column_values):
        draw.text((x + cell_w * (c + 1) + 20, y + 10), str(col), font=font_text, fill=TEXT)

    for r, idx in enumerate(index_values):
        draw.text((x + 30, y + cell_h * (r + 1) + 10), str(idx), font=font_text, fill=TEXT)
        for c, col in enumerate(column_values):
            value = str(table_df.loc[idx, col])
            fill = LABEL_COLORS.get(value, "white")
            left = x + cell_w * (c + 1)
            top = y + cell_h * (r + 1)
            draw.rectangle((left, top, left + cell_w, top + cell_h), fill=fill, outline="#eceff4")
            if value:
                value_w = text_width(draw, value, font_num)
                draw.text((left + cell_w / 2 - value_w / 2, top + 9), value, font=font_num, fill=TEXT)

    total_w = cell_w * (cols + 1)
    total_h = cell_h * (rows + 1)
    draw.rectangle((x, y, x + total_w, y + total_h), outline=BORDER, width=2)


def draw_bullets(draw: ImageDraw.ImageDraw, x: int, y: int, title: str, items: list[str], font_h2: ImageFont.FreeTypeFont, font_text: ImageFont.FreeTypeFont, width: int = 1320) -> None:
    draw.text((x, y), title, font=font_h2, fill=TEXT)
    yy = y + 42
    for item in items:
        draw.text((x + 8, yy), "•", font=font_h2, fill=TEXT)
        lines = wrap_text(draw, item, font_text, width - 40)
        for i, line in enumerate(lines):
            draw.text((x + 28, yy + i * 26), line, font=font_text, fill=TEXT)
        yy += max(38, 26 * len(lines) + 12)


def build_demo() -> Path:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    df = pd.read_csv(CSV_PATH)
    result = analyze_label_matrix(df, "zh")
    matrix_df = result["matrix_display_df"]
    window_df = result["window_summary_df"]
    analysis_lines = result["analysis_lines"]
    next_lines = result["next_step_lines"]

    font_title = ImageFont.truetype(str(FONT_PATH), 34)
    font_h2 = ImageFont.truetype(str(FONT_PATH), 24)
    font_text = ImageFont.truetype(str(FONT_PATH), 18)
    font_small = ImageFont.truetype(str(FONT_PATH), 15)
    font_num = ImageFont.truetype(str(FONT_PATH), 18)
    font_badge = ImageFont.truetype(str(FONT_PATH), 20)

    frames: list[Image.Image] = []

    img1 = Image.new("RGB", (W, H), BG)
    d1 = ImageDraw.Draw(img1)
    draw_header(d1, "标签矩阵生成与可打印窗口识别", font_title)
    d1.text((32, 110), "输入离散单道实验记录，自动生成标签矩阵与可打印窗口分析。", font=font_text, fill=MUTED)
    d1.text((32, 160), "标签建议", font=font_h2, fill=TEXT)
    draw_legend(d1, 32, 205, font_badge, font_text)
    rounded(d1, (32, 330, 1448, 842), radius=24, fill=PANEL, outline=BORDER, width=1)
    d1.text((56, 354), "示例验证数据（P2 反推 CSV）", font=font_h2, fill=TEXT)

    preview = df.head(12).copy()
    columns = list(preview.columns)
    col_widths = [160, 160, 120, 320]
    start_x = 56
    start_y = 404
    for i, col in enumerate(columns):
        d1.text((start_x + sum(col_widths[:i]), start_y), col, font=font_text, fill=TEXT)
    for r in range(min(len(preview), 12)):
        yy = start_y + 34 + r * 28
        row = preview.iloc[r]
        values = [str(row[c]) for c in columns]
        for i, value in enumerate(values):
            d1.text((start_x + sum(col_widths[:i]), yy), value, font=font_small, fill=MUTED if i == 3 else TEXT)
    d1.rounded_rectangle((1210, 760, 1410, 818), radius=18, fill=PRIMARY)
    d1.text((1266, 777), "开始分析", font=font_text, fill="white")
    frames.extend([img1.copy() for _ in range(7)])

    img2 = Image.new("RGB", (W, H), BG)
    d2 = ImageDraw.Draw(img2)
    draw_header(d2, "标签矩阵生成与可打印窗口识别", font_title)
    d2.text((32, 110), "示例数据已整理为 pressure × speed 标签矩阵。", font=font_text, fill=MUTED)
    draw_matrix_table(d2, 40, 170, matrix_df, font_h2, font_text, font_num, font_small)
    frames.extend([Image.blend(img1, img2, i / 7) for i in range(1, 8)])
    frames.extend([img2.copy() for _ in range(6)])

    img3 = Image.new("RGB", (W, H), BG)
    d3 = ImageDraw.Draw(img3)
    draw_header(d3, "标签矩阵生成与可打印窗口识别", font_title)
    d3.text((32, 110), "Agent 自动给出窗口边界、宽容度与下一步建议。", font=font_text, fill=MUTED)
    rounded(d3, (32, 156, 1448, 388), radius=24, fill=PANEL, outline=BORDER, width=1)
    d3.text((56, 180), "各气压下的可打印窗口", font=font_h2, fill=TEXT)

    wx = 56
    wy = 226
    headers = list(window_df.columns)
    column_widths = [130, 120, 120, 120, 110, 110, 160, 180, 180]
    for i, header in enumerate(headers):
        d3.text((wx + sum(column_widths[:i]), wy), str(header), font=font_small, fill=TEXT)
    for r in range(len(window_df)):
        yy = wy + 32 + r * 26
        values = [str(window_df.iloc[r, c]) for c in range(window_df.shape[1])]
        for i, value in enumerate(values):
            d3.text((wx + sum(column_widths[:i]), yy), value, font=font_small, fill=MUTED if i >= 6 else TEXT)

    rounded(d3, (32, 420, 1448, 842), radius=24, fill="white", outline=BORDER, width=1)
    draw_bullets(d3, 56, 448, "识别结果", analysis_lines, font_h2, font_text)
    draw_bullets(d3, 56, 676, "建议实验方案", next_lines, font_h2, font_text)
    frames.extend([Image.blend(img2, img3, i / 8) for i in range(1, 9)])
    frames.extend([img3.copy() for _ in range(14)])

    out_gif = ASSETS_DIR / "label_matrix_demo.gif"
    frames[0].save(
        out_gif,
        save_all=True,
        append_images=frames[1:],
        duration=[260] * 7 + [120] * 7 + [240] * 6 + [120] * 8 + [320] * 14,
        loop=0,
    )
    img1.save(ASSETS_DIR / "label_matrix_demo_frame1.png")
    img2.save(ASSETS_DIR / "label_matrix_demo_frame2.png")
    img3.save(ASSETS_DIR / "label_matrix_demo_frame3.png")
    return out_gif


if __name__ == "__main__":
    print(build_demo())
