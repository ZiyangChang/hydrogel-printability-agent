from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any


DEFAULT_INPUT = Path("data") / "savedrecs.txt"
DEFAULT_OUTPUT = Path("outputs") / "wos_records.jsonl"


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


def joined(record: dict[str, list[str]], key: str) -> str | None:
    values = record.get(key, [])
    if not values:
        return None
    merged = " ".join(values).strip()
    return merged or None


def as_list(record: dict[str, list[str]], key: str) -> list[str]:
    return [value.strip() for value in record.get(key, []) if value.strip()]


def normalize_doc_type(doc_type: str | None) -> str | None:
    if not doc_type:
        return None
    return "; ".join(part.strip() for part in doc_type.split(";") if part.strip())


def build_structured_record(record: dict[str, list[str]], index: int) -> dict[str, Any]:
    title = joined(record, "TI")
    abstract = joined(record, "AB")
    doc_type = normalize_doc_type(joined(record, "DT"))
    authors = as_list(record, "AU")
    source = joined(record, "SO")
    doi = joined(record, "DI")
    year = joined(record, "PY")
    accession = joined(record, "UT")
    author_keywords = as_list(record, "DE")
    keywords_plus = as_list(record, "ID")
    times_cited = joined(record, "TC")

    return {
        "record_id": f"WOS-{index:04d}",
        "doc_type": doc_type,
        "title": title,
        "abstract": abstract,
        "doi": doi,
        "year": int(year) if year and year.isdigit() else year,
        "source": source,
        "authors": authors,
        "author_keywords": author_keywords,
        "keywords_plus": keywords_plus,
        "times_cited_count": int(times_cited) if times_cited and times_cited.isdigit() else times_cited,
        "accession_number": accession,
        "raw_fields": record,
    }


def write_jsonl(records: list[dict[str, Any]], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8") as file:
        for record in records:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")


def summarize(records: list[dict[str, Any]]) -> str:
    total = len(records)
    article_like = sum(
        1
        for record in records
        if (record.get("doc_type") or "").lower() in {"article", "article; early access"}
    )
    review_like = sum(1 for record in records if (record.get("doc_type") or "").lower() == "review")
    correction_like = sum(1 for record in records if "correction" in (record.get("doc_type") or "").lower())
    with_abstract = sum(1 for record in records if record.get("abstract"))
    with_doi = sum(1 for record in records if record.get("doi"))
    return "\n".join(
        [
            "WOS parsing summary",
            f"- Structured records: {total}",
            f"- Article-like: {article_like}",
            f"- Review-like: {review_like}",
            f"- Correction-like: {correction_like}",
            f"- With abstract: {with_abstract}",
            f"- With DOI: {with_doi}",
        ]
    )


def main() -> None:
    parser = argparse.ArgumentParser(description="Parse a Web of Science plain-text export into JSONL.")
    parser.add_argument("--input", type=Path, default=DEFAULT_INPUT, help="Path to the WoS plain-text export file.")
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT, help="Output JSONL path.")
    args = parser.parse_args()

    if not args.input.exists():
        raise SystemExit(f"Input file not found: {args.input}")

    text = args.input.read_text(encoding="utf-8", errors="ignore")
    record_texts = split_records(text)
    raw_records = [parse_record(record_text) for record_text in record_texts]
    structured_records = [build_structured_record(record, index + 1) for index, record in enumerate(raw_records)]
    write_jsonl(structured_records, args.output)

    print(summarize(structured_records))
    print(f"- Output file: {args.output}")


if __name__ == "__main__":
    main()
