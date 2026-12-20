"""Apply an illustrative analyst decision table to synthetic sign-in cases."""
from events import load_jsonl, require_text, run

FLAGS = ("known_vpn", "expected_device", "unexpected_privileged_activity")


def triage_case(record, _line):
    name = require_text(record, "case")
    for key in FLAGS:
        if type(record.get(key)) is not bool:
            raise ValueError(f"{key} must be a JSON boolean")
    vpn, expected, privileged = (record[key] for key in FLAGS)

    reasons = [
        "KNOWN_VPN" if vpn else "UNVERIFIED_NETWORK_CONTEXT",
        "EXPECTED_DEVICE" if expected else "UNEXPECTED_DEVICE",
    ]
    if privileged:
        reasons.append("UNEXPECTED_PRIVILEGED_ACTIVITY")

    if not expected and privileged:
        decision = "ESCALATE_FOR_REVIEW"
        next_check = "Correlate identity and privileged audit events to the same session."
    elif expected and vpn and not privileged:
        decision = "DOCUMENT_EXPECTED_CONTEXT"
        next_check = "Record the evidence for VPN egress and expected device; apply team closure policy."
    else:
        decision = "INVESTIGATE_CONTEXT"
        next_check = "Verify device history, network egress, and whether later activity was expected."

    return {"case": name, "decision": decision, "reasons": reasons, "next_check": next_check}


def triage(path):
    return load_jsonl(path, triage_case)


if __name__ == "__main__":
    run(__doc__, triage)
