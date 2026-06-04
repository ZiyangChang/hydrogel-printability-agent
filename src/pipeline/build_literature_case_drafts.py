from __future__ import annotations

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from typing import Any


DEFAULT_INPUT = Path("outputs") / "wos_records.jsonl"
DEFAULT_CASE_OUTPUT = Path("outputs") / "literature_cases_draft.csv"
DEFAULT_REVIEW_OUTPUT = Path("outputs") / "review_evidence.csv"


TARGET_PATTERNS: dict[str, list[str]] = {
    "scaffold": ["scaffold", "lattice", "grid", "porous", "pore", "bone", "cartilage", "osteochondral"],
    "bioink": ["bioink", "cell-laden", "cell laden", "bioprint", "bioprinting"],
    "tissue engineering": ["tissue engineering", "regenerative", "tissue substitute"],
    "wound dressing": ["wound", "dressing", "skin repair"],
    "drug delivery": ["drug delivery", "controlled release", "release profile"],
    "fine filament": ["filament", "fiber", "fine strand", "corner fidelity"],
}

MATERIAL_PATTERNS: dict[str, list[str]] = {
    "alginate": ["alginate", "sodium alginate", "sa "],
    "gelatin": ["gelatin"],
    "gelma": ["gelma", "methacrylated gelatin"],
    "chitosan": ["chitosan"],
    "hyaluronic acid": ["hyaluronic acid", "hyaluronate", "ha "],
    "collagen": ["collagen"],
    "gelatin methacryloyl": ["gelatin methacryloyl"],
    "pva": ["poly(vinyl alcohol)", "polyvinyl alcohol", "pva"],
    "peg": ["polyethylene glycol", "peg"],
    "cellulose": ["cellulose", "carboxymethyl cellulose", "nanocellulose", "cnf", "cnc"],
    "nanoclay": ["nanoclay", "laponite", "clay"],
    "hydroxyapatite": ["hydroxyapatite", "ha nanoparticles"],
    "silk fibroin": ["silk fibroin", "silk"],
    "pluronic": ["pluronic", "f127"],
}

POSITIVE_PATTERNS: dict[str, list[str]] = {
    "good shape fidelity": ["shape fidelity", "well-defined", "high fidelity", "maintained shape"],
    "stable extrusion": ["stable extrusion", "continuous extrusion", "smooth extrusion", "extrudable"],
    "good pore fidelity": ["pore fidelity", "clear pores", "porous structure"],
    "shear-thinning support": ["shear thinning", "shear-thinning"],
    "good recovery": ["recovery", "self-supporting", "rapid recovery"],
}

RISK_PATTERNS: dict[str, list[str]] = {
    "clogging risk": ["clogging", "nozzle blockage", "blocked nozzle"],
    "collapse risk": ["collapse", "collapsed", "poor shape retention"],
    "spreading risk": ["spreading", "spread", "filament broadening", "broadening"],
    "weak mechanics": ["poor mechanical", "weak mechanical", "low mechanical stability"],
    "temperature sensitivity": ["temperature-sensitive", "temperature sensitive", "cooling"],
}

RHEOLOGY_PATTERNS: dict[str, list[str]] = {
    "shear-thinning": ["shear thinning", "shear-thinning"],
    "yield stress": ["yield stress"],
    "viscoelasticity": ["viscoelastic", "storage modulus", "loss modulus", "g'", "g''"],
    "recovery": ["recovery", "thixotropy", "thixotropic"],
}


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    records: list[dict[str, Any]] = []
    with path.open("r", encoding="utf-8") as file:
        for line in file:
            line = line.strip()
            if not line:
                continue
            records.append(json.loads(line))
    return records


def normalize_text(*parts: Any) -> str:
    return " ".join(str(part or "") for part in parts).lower()


def detect_terms(text: str, patterns: dict[str, list[str]]) -> list[str]:
    found: list[str] = []
    for label, terms in patterns.items():
        if any(term in text for term in terms):
            found.append(label)
    return found


def format_keywords(values: list[str]) -> str:
    return ",".join(values)


def classify_application(target_hits: list[str]) -> str:
    if not target_hits:
        return "unspecified extrusion hydrogel application"
    priority = [
        "tissue engineering",
        "scaffold",
        "bioink",
        "wound dressing",
        "drug delivery",
        "fine filament",
    ]
    for label in priority:
        if label in target_hits:
            return label
    return target_hits[0]


def summarize_strengths(positive_hits: list[str], rheology_hits: list[str]) -> str:
    items = positive_hits[:2]
    if "shear-thinning" in rheology_hits and "shear-thinning support" not in items:
        items.append("shear-thinning support")
    if not items:
        return "Relevant article for extrusion hydrogel design; requires manual review for specific strengths."
    return "; ".join(items)


def summarize_risks(risk_hits: list[str]) -> str:
    if not risk_hits:
        return "Needs manual review for specific failure modes or bottlenecks."
    return "; ".join(risk_hits[:3])


def source_note(record: dict[str, Any]) -> str:
    pieces = [
        str(record.get("year") or ""),
        str(record.get("title") or ""),
        str(record.get("doi") or ""),
        str(record.get("doc_type") or ""),
    ]
    return " | ".join(piece for piece in pieces if piece)


def build_case_row(record: dict[str, Any], index: int) -> dict[str, Any]:
    text = normalize_text(
        record.get("title"),
        record.get("abstract"),
        " ".join(record.get("author_keywords") or []),
        " ".join(record.get("keywords_plus") or []),
    )
    target_hits = detect_terms(text, TARGET_PATTERNS)
    material_hits = detect_terms(text, MATERIAL_PATTERNS)
    positive_hits = detect_terms(text, POSITIVE_PATTERNS)
    risk_hits = detect_terms(text, RISK_PATTERNS)
    rheology_hits = detect_terms(text, RHEOLOGY_PATTERNS)

    if not material_hits:
        material_hits = ["hydrogel-unspecified"]

    return {
        "case_id": f"LIT-WOS-{index:04d}",
        "target_keywords": format_keywords(target_hits),
        "material_keywords": format_keywords(material_hits),
        "material_system": " + ".join(material_hits),
        "application": classify_application(target_hits),
        "observed_advantage": summarize_strengths(positive_hits, rheology_hits),
        "observed_risk": summarize_risks(risk_hits),
        "recommended_window": "",
        "source_note": source_note(record),
        "title": record.get("title") or "",
        "doi": record.get("doi") or "",
        "year": record.get("year") or "",
        "doc_type": record.get("doc_type") or "",
        "source": record.get("source") or "",
        "author_keywords": format_keywords(record.get("author_keywords") or []),
        "keywords_plus": format_keywords(record.get("keywords_plus") or []),
        "rheology_signals": format_keywords(rheology_hits),
        "abstract": record.get("abstract") or "",
    }


def build_review_row(record: dict[str, Any]) -> dict[str, Any]:
    text = normalize_text(
        record.get("title"),
        record.get("abstract"),
        " ".join(record.get("author_keywords") or []),
        " ".join(record.get("keywords_plus") or []),
    )
    target_hits = detect_terms(text, TARGET_PATTERNS)
    material_hits = detect_terms(text, MATERIAL_PATTERNS)
    rheology_hits = detect_terms(text, RHEOLOGY_PATTERNS)
    return {
        "record_id": record.get("record_id") or "",
        "title": record.get("title") or "",
        "doi": record.get("doi") or "",
        "year": record.get("year") or "",
        "source": record.get("source") or "",
        "target_signals": format_keywords(target_hits),
        "material_signals": format_keywords(material_hits),
        "rheology_signals": format_keywords(rheology_hits),
        "abstract": record.get("abstract") or "",
    }


def is_article_like(doc_type: str | None) -> bool:
    normalized = (doc_type or "").lower()
    return normalized in {"article", "article; early access"}


def is_review_like(doc_type: str | None) -> bool:
    return (doc_type or "").lower() == "review"


def write_csv(rows: list[dict[str, Any]], path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(rows[0].keys()) if rows else []
    with path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def summarize(case_rows: list[dict[str, Any]], review_rows: list[dict[str, Any]]) -> str:
    material_counter = Counter()
    app_counter = Counter()
    for row in case_rows:
        for item in row["material_keywords"].split(","):
            if item:
                material_counter[item] += 1
        if row["application"]:
            app_counter[row["application"]] += 1

    top_materials = ", ".join(f"{name} ({count})" for name, count in material_counter.most_common(5)) or "none"
    top_apps = ", ".join(f"{name} ({count})" for name, count in app_counter.most_common(5)) or "none"

    return "\n".join(
        [
            "Literature draft build summary",
            f"- Article-like cases exported: {len(case_rows)}",
            f"- Review evidence exported: {len(review_rows)}",
            f"- Top material signals: {top_materials}",
            f"- Top application signals: {top_apps}",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Build first-pass literature case drafts from parsed WoS records.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to parsed WOS JSONL records.")
    parser.add_argument(
        "--case-output",
        type=Path,
        default=DEFAULT_CASE_OUTPUT,
        help="CSV output for article-like literature case drafts.",
    )
    parser.add_argument(
        "--review-output",
        type=Path,
        default=DEFAULT_REVIEW_OUTPUT,
        help="CSV output for review-based evidence rows.",
    )
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input file not found: {args.input}")

    records = load_jsonl(args.input)
    article_records = [record for record in records if is_article_like(record.get("doc_type")) and record.get("abstract")]
    review_records = [record for record in records if is_review_like(record.get("doc_type")) and record.get("abstract")]

    case_rows = [build_case_row(record, index + 1) for index, record in enumerate(article_records)]
    review_rows = [build_review_row(record) for record in review_records]

    if case_rows:
        write_csv(case_rows, args.case_output)
    if review_rows:
        write_csv(review_rows, args.review_output)

    print(summarize(case_rows, review_rows))
    print(f"- Case output file: {args.case_output}")
    print(f"- Review output file: {args.review_output}")


if __name__ == "__main__":
    main()
