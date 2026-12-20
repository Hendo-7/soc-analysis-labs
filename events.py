"""Shared, offline JSON Lines validation for the SOC exercises."""
import argparse
import json
import sys
from pathlib import Path


def require_text(record, name):
    value = record.get(name)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must be a nonempty string")
    return value


def load_jsonl(path, convert):
    rows = []
    with Path(path).open(encoding="utf-8") as source:
        for line_number, line in enumerate(source, 1):
            if not line.strip():
                continue
            try:
                record = json.loads(line)
                if not isinstance(record, dict):
                    raise ValueError("expected a JSON object")
                rows.append(convert(record, line_number))
            except ValueError as exc:
                raise ValueError(f"{Path(path).name}:{line_number}: {exc}") from exc
    return rows


def run(description, transform):
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("input", type=Path, help="UTF-8 JSON Lines fixture")
    args = parser.parse_args()
    try:
        # Validate the entire input before sending anything to stdout.
        records = transform(args.input)
    except (OSError, ValueError) as exc:
        parser.exit(2, f"error: {exc}\n")
    for record in records:
        print(json.dumps(record, ensure_ascii=True), file=sys.stdout)
