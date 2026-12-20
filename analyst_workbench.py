"""Offline triage helpers for normalized synthetic evidence."""
import argparse
import json
from datetime import datetime, timedelta, timezone
from pathlib import Path


def utc(value):
    t = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if t.utcoffset() is None:
        raise ValueError("event time must include a time zone")
    return t.astimezone(timezone.utc)


def correlate(events):
    rows = sorted(((utc(e["time"]), e["id"], e) for e in events), key=lambda x: x[:2])
    matches = []
    for start, login_id, login in rows:
        if login["kind"] != "login_success":
            continue
        end = start + timedelta(minutes=5)
        for middle, process_id, process in rows:
            if not start < middle <= end or process["kind"] != "suspicious_process":
                continue
            if (process["host"], process["account"]) != (login["host"], login["account"]):
                continue
            for finish, flow_id, flow in rows:
                if middle < finish <= end and flow["kind"] == "flow" and flow["host"] == login["host"]:
                    matches.append({
                        "host": login["host"],
                        "evidence": [login_id, process_id, flow_id],
                        "disposition": "escalate_for_review",
                    })
    return {"matches": matches, "note": "Correlation is not proof of process-level flow attribution."}


def classify(row):
    if row["fix"] == "verified":
        return "close_after_retest"
    if row["fix"] == "reported":
        return "retest_required"
    if row["evidence"] != "confirmed":
        return "validate_evidence"
    if row["internet"] and row["known_exploited"]:
        return "p1_remediate_first"
    if row["critical"] and row["cvss"] >= 7:
        return "p2_schedule_promptly"
    return "routine_queue"


def remediate(rows):
    order = {state: n for n, state in enumerate((
        "p1_remediate_first", "p2_schedule_promptly", "validate_evidence",
        "retest_required", "routine_queue", "close_after_retest",
    ))}
    output = [{"finding": r["id"], "disposition": classify(r)} for r in rows]
    return sorted(output, key=lambda r: (order[r["disposition"]], r["finding"]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("correlate", "remediate"))
    parser.add_argument("fixture", type=Path)
    args = parser.parse_args()
    try:
        rows = json.loads(args.fixture.read_text(encoding="utf-8"))
        if not isinstance(rows, list):
            raise ValueError("expected a JSON array")
        result = (correlate if args.mode == "correlate" else remediate)(rows)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
