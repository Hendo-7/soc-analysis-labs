"""Normalize deliberately small, synthetic event files for UTC review."""
from datetime import datetime, timezone
import re

from events import load_jsonl, require_text, run

TIMESTAMP = re.compile(
    r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}"
    r"(?:\.[0-9]{1,6})?(?:Z|[+-][0-9]{2}:[0-9]{2})\Z"
)


def parse_event(record, line):
    raw = require_text(record, "timestamp")
    if (not TIMESTAMP.fullmatch(raw)
            or raw.endswith("-00:00")
            or (not raw.endswith("Z") and
                (int(raw[-5:-3]) > 23 or int(raw[-2:]) > 59))):
        raise ValueError("timestamp must use an explicit known offset or Z")
    try:
        when = datetime.fromisoformat(raw.removesuffix("Z") + ("+00:00" if raw.endswith("Z") else ""))
        utc = when.astimezone(timezone.utc)
    except (ValueError, OverflowError) as exc:
        raise ValueError("invalid calendar date, time, or offset") from exc
    event = {
        "timestamp_utc": utc.isoformat().replace("+00:00", "Z"),
        "input_line": line,
        **{key: require_text(record, key) for key in ("source", "actor", "event")},
    }
    return utc, event


def timeline(path):
    rows = load_jsonl(path, parse_event)
    rows.sort(key=lambda row: row[0])  # Stable: equal instants preserve input order.
    return [event for _, event in rows]


if __name__ == "__main__":
    run(__doc__, timeline)
