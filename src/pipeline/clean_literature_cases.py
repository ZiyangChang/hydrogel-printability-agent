from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import Any


DEFAULT_INPUT = Path("outputs") / "literature_cases_draft.csv"
DEFAULT_OUTPUT = Path("data") / "literature_cases.csv"
DEFAULT_REPORT = Path("outputs") / "literature_cases_cleaning_report.txt"

EXCLUDE_TITLE_HINTS = [
    "modification of commercial",
    "assessing roughness",
    "quality evaluation",
]

TARGET_LABEL_ORDER = [
    "tissue engineering",
    "scaffold",
    "bioink",
    "wound dressing",
    "drug delivery",
    "fine filament",
    "unspecified extrusion hydrogel application",
]

MATERIAL_DISPLAY = {
    "alginate": "alginate",
    "gelatin": "gelatin",
    "gelma": "GelMA",
    "chitosan": "chitosan",
    "hyaluronic acid": "hyaluronic acid",
    "collagen": "collagen",
    "gelatin methacryloyl": "GelMA",
    "pva": "PVA",
    "peg": "PEG",
    "cellulose": "cellulose",
    "nanoclay": "nanoclay",
    "hydroxyapatite": "hydroxyapatite",
    "silk fibroin": "silk fibroin",
    "pluronic": "Pluronic F127",
    "hydrogel-unspecified": "unspecified hydrogel",
}


def load_csv(path: Path) -> list[dict[str, Any]]:
    with path.open("r", encoding="utf-8-sig", newline="") as file:
        return list(csv.DictReader(file))


def split_tags(raw: str) -> list[str]:
    return [item.strip() for item in (raw or "").split(",") if item.strip()]


def normalize_materials(tags: list[str]) -> list[str]:
    seen: set[str] = set()
    normalized: list[str] = []
    for tag in tags:
        key = tag.lower()
        display = MATERIAL_DISPLAY.get(key, tag)
        if display.lower() not in seen:
            seen.add(display.lower())
            normalized.append(display)
    return normalized


def normalize_targets(tags: list[str]) -> list[str]:
    ordered: list[str] = []
    seen = set()
    for candidate in TARGET_LABEL_ORDER:
        if candidate in tags and candidate not in seen:
            ordered.append(candidate)
            seen.add(candidate)
    for tag in tags:
        if tag not in seen:
            ordered.append(tag)
            seen.add(tag)
    return ordered


def derive_application(target_tags: list[str], current_value: str) -> str:
    if target_tags:
        return target_tags[0]
    return current_value or "unspecified extrusion hydrogel application"


def infer_recommended_window(abstract: str, existing_window: str) -> str:
    if existing_window:
        return existing_window

    text = (abstract or "").lower()
    hints: list[str] = []
    if "0.33" in text or "330" in text:
        hints.append("start from 0.33 mm nozzle")
    if "15 degrees c" in text or "15 °c" in text:
        hints.append("consider cooled-stage printing near 15 C")
    if "shear thinning" in text or "shear-thinning" in text:
        hints.append("prioritize narrow pressure-speed scans after gate tests")
    if "coaxial nozzle" in text:
        hints.append("verify nozzle geometry before pressure scans")
    if "low-viscosity bioink" in text:
        hints.append("test support bath or pre-gel support before open-air scanning")
    return "; ".join(hints)


def build_evidence_span(abstract: str, char_limit: int = 220) -> str:
    text = " ".join((abstract or "").split())
    return text[:char_limit].strip()


def should_exclude(row: dict[str, Any]) -> tuple[bool, str]:
    title = (row.get("title") or "").lower()
    abstract = (row.get("abstract") or "").lower()
    for hint in EXCLUDE_TITLE_HINTS:
        if hint in title:
            return True, f"title matched exclusion hint: {hint}"
    if "education" in abstract and "printer" in abstract and "hydrogel" in abstract:
        return True, "education/printer-modification article"
    return False, ""


def clean_row(row: dict[str, Any]) -> dict[str, Any]:
    target_tags = normalize_targets(split_tags(row.get("target_keywords", "")))
    material_tags = normalize_materials(split_tags(row.get("material_keywords", "")))
    application = derive_application(target_tags, row.get("application", ""))
    recommended_window = infer_recommended_window(row.get("abstract", ""), row.get("recommended_window", ""))
    observed_advantage = row.get("observed_advantage", "").replace(
        "Relevant article for extrusion hydrogel design; requires manual review for specific strengths.",
        "Relevant extrusion-hydrogel case; use abstract and DOI for manual refinement.",
    )
    observed_risk = row.get("observed_risk", "").replace(
        "Needs manual review for specific failure modes or bottlenecks.",
        "Failure mode not explicit in abstract; review full text if this case becomes important.",
    )
    rheology_signals = ",".join(split_tags(row.get("rheology_signals", "")))

    return {
        "case_id": row.get("case_id", ""),
        "target_keywords": ",".join(target_tags),
        "material_keywords": ",".join(material_tags),
        "material_system": " + ".join(material_tags),
        "application": application,
        "observed_advantage": observed_advantage,
        "observed_risk": observed_risk,
        "recommended_window": recommended_window,
        "source_note": row.get("source_note", ""),
        "title": row.get("title", ""),
        "doi": row.get("doi", ""),
        "year": row.get("year", ""),
        "doc_type": row.get("doc_type", ""),
        "source": row.get("source", ""),
        "author_keywords": row.get("author_keywords", ""),
        "keywords_plus": row.get("keywords_plus", ""),
        "rheology_signals": rheology_signals,
        "evidence_span": build_evidence_span(row.get("abstract", "")),
        "abstract": row.get("abstract", ""),
    }


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def write_report(path: Path, total: int, kept: int, dropped: list[tuple[str, str]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "Literature cases cleaning report",
        f"- Input rows: {total}",
        f"- Kept rows: {kept}",
        f"- Dropped rows: {len(dropped)}",
    ]
    if dropped:
        lines.append("")
        lines.append("Dropped titles")
        for title, reason in dropped:
            lines.append(f"- {title} | {reason}")
    path.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Clean first-pass literature case drafts into a website-ready CSV.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Draft literature cases CSV.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Cleaned literature cases CSV.")
    parser.add_argument("--report", type=Path, default=DEFAULT_REPORT, help="Cleaning report text file.")
    args = parser.parse_args()

    rows = load_csv(args.input)
    cleaned: list[dict[str, Any]] = []
    dropped: list[tuple[str, str]] = []
    for row in rows:
        exclude, reason = should_exclude(row)
        if exclude:
            dropped.append((row.get("title", ""), reason))
            continue
        cleaned.append(clean_row(row))

    if not cleaned:
        raise SystemExit("No rows left after cleaning.")

    write_csv(cleaned, args.output)
    write_report(args.report, len(rows), len(cleaned), dropped)

    print("Literature cases cleaning summary")
    print(f"- Input rows: {len(rows)}")
    print(f"- Kept rows: {len(cleaned)}")
    print(f"- Dropped rows: {len(dropped)}")
    print(f"- Output file: {args.output}")
    print(f"- Report file: {args.report}")


if __name__ == "__main__":
    main()
