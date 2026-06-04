from __future__ import annotations

import argparse
import re
from collections import Counter
from pathlib import Path


DEFAULT_PATH = Path("data") / "savedrecs.txt"


def split_records(text: str) -> list[str]:
    chunks = re.split(r"\r?\nER\r?\n", text)
    return [chunk.strip() for chunk in chunks if re.search(r"(?m)^PT ", chunk)]


def parse_record(record_text: str) -> dict[str, list[str]]:
    data: dict[str, list[str]] = {}
    current_key: str | None = None

    for raw_line in record_text.splitlines():
        if re.match(r"^[A-Z0-9]{2} ", raw_line):
            current_key = raw_line[:2]
            value = raw_line[3:].strip()
            data.setdefault(current_key, []).append(value)
        elif raw_line.startswith("   ") and current_key:
            data[current_key][-1] += " " + raw_line.strip()

    return data


def joined(record: dict[str, list[str]], key: str) -> str:
    return " ".join(record.get(key, [])).strip()


def contains_any(text: str, keywords: list[str]) -> bool:
    lowered = text.lower()
    return any(keyword.lower() in lowered for keyword in keywords)


def build_report(records: list[dict[str, list[str]]]) -> list[str]:
    doc_types = Counter()
    with_abstract = 0
    with_doi = 0
    with_year = 0
    target_signal = 0
    rheology_signal = 0
    material_signal = 0

    target_keywords = [
        "scaffold",
        "bioink",
        "wound",
        "cartilage",
        "tissue engineering",
        "drug delivery",
        "vessel",
        "bone",
        "lattice",
        "filament",
    ]
    rheology_keywords = [
        "rheolog",
        "shear-thinning",
        "shear thinning",
        "viscoelastic",
        "recovery",
        "tan delta",
        "g'",
        'g"',
        "extrudability",
        "shape retention",
    ]
    material_keywords = [
        "alginate",
        "gelatin",
        "gelma",
        "chitosan",
        "hyaluronic",
        "cellulose",
        "pva",
        "collagen",
        "nanoclay",
        "pluronic",
        "silk fibroin",
    ]

    for record in records:
        doc_type = joined(record, "DT") or "<missing>"
        doc_types[doc_type] += 1
        if record.get("AB"):
            with_abstract += 1
        if record.get("DI"):
            with_doi += 1
        if record.get("PY"):
            with_year += 1

        haystack = " ".join(
            [
                joined(record, "TI"),
                joined(record, "AB"),
                joined(record, "DE"),
                joined(record, "ID"),
            ]
        )
        if contains_any(haystack, target_keywords):
            target_signal += 1
        if contains_any(haystack, rheology_keywords):
            rheology_signal += 1
        if contains_any(haystack, material_keywords):
            material_signal += 1

    lines = [
        "WOS export inspection",
        f"Input file: {DEFAULT_PATH}",
        f"Parsed records: {len(records)}",
        "",
        "Field coverage",
        f"- Abstract: {with_abstract}/{len(records)}",
        f"- DOI: {with_doi}/{len(records)}",
        f"- Publication year: {with_year}/{len(records)}",
        "",
        "Document type distribution",
    ]
    lines.extend(f"- {doc_type}: {count}" for doc_type, count in doc_types.most_common())
    lines.extend(
        [
            "",
            "Content signal coverage",
            f"- Target/application signal: {target_signal}/{len(records)}",
            f"- Rheology/printability signal: {rheology_signal}/{len(records)}",
            f"- Material-system signal: {material_signal}/{len(records)}",
            "",
            "First five records",
        ]
    )

    for index, record in enumerate(records[:5], start=1):
        title = joined(record, "TI") or "<missing title>"
        doc_type = joined(record, "DT") or "<missing doc type>"
        year = joined(record, "PY") or "<missing year>"
        doi = joined(record, "DI") or "<missing doi>"
        abstract_head = joined(record, "AB")[:220].replace("\n", " ")
        lines.extend(
            [
                f"{index}. {title}",
                f"   - Type: {doc_type}",
                f"   - Year: {year}",
                f"   - DOI: {doi}",
                f"   - Abstract head: {abstract_head}",
            ]
        )

    lines.extend(["", "Quick assessment"])
    if len(records) < 20:
        lines.append("- Too few records for a reliable first-pass literature case library.")
    else:
        lines.append("- Record count is sufficient for a first-pass pilot library.")

    if with_abstract < len(records) * 0.8:
        lines.append("- Abstract coverage is low; extraction quality may be limited.")
    else:
        lines.append("- Abstract coverage looks good enough for a first-pass extraction workflow.")

    if material_signal < len(records) * 0.5:
        lines.append("- Many records may be too broad; consider refining the search with material-specific terms.")
    else:
        lines.append("- Material-system signal is strong enough to support material-class evidence mining.")

    if rheology_signal < len(records) * 0.4:
        lines.append("- Rheology/printability signal is limited; a second search focused on rheology may be helpful.")
    else:
        lines.append("- Rheology/printability signal is adequate for building the first literature_cases draft.")

    return lines


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect a Web of Science plain-text export.")
    parser.add_argument(
        "--input",
        type=Path,
        default=DEFAULT_PATH,
        help="Path to the WoS plain-text export file.",
    )
    args = parser.parse_args()

    input_path = args.input
    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")

    text = input_path.read_text(encoding="utf-8", errors="ignore")
    record_texts = split_records(text)
    records = [parse_record(record_text) for record_text in record_texts]

    report_lines = build_report(records)
    report_text = "\n".join(report_lines).replace(str(DEFAULT_PATH), str(input_path))
    print(report_text)


if __name__ == "__main__":
    main()
