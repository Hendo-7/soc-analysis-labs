# SOC Analysis Labs

A defensive-security portfolio with an Ubuntu/Kali build log and four reproducible SOC exercises. The workstation is a real home-lab build; all investigation inputs are synthetic. Nothing here is production telemetry or a tool for taking action on live systems.

## Start here

| Project | What to look for |
| --- | --- |
| [Ubuntu/Kali workstation](terminal-workstation.md) | How a two-window startup and placement issue was isolated and fixed |
| [Windows sign-in investigation](account-incident.md) | An evidence timeline, an escalation handoff, and what the logs cannot prove |
| [Vulnerability remediation queue](remediation-queue.md) | How exposure, confidence, and a clean retest change the decision |
| [UTC evidence timeline](#01--build-a-utc-evidence-timeline) | Mixed-offset events normalized with source line numbers |
| [Identity alert triage](#02--explain-a-sign-in-disposition) | When a familiar VPN does not justify closing an alert |
| [SSH triage field note](https://github.com/Hendo-7/Hendo-7/blob/main/ssh-triage-field-note.md) | A separate worked example of a failed versus expected SSH sign-in |

## Quickstart

Use Python 3.9+; no third-party packages, cloud account, credentials, or live targets are needed. Clone the repo or download and extract its ZIP, then run these from the repository root:

```sh
git clone https://github.com/Hendo-7/soc-analysis-labs.git
cd soc-analysis-labs
python3 analyst_workbench.py correlate incident-evidence.json
python3 analyst_workbench.py remediate vulnerability-fixture.json
python3 -m unittest discover -v
```

**Expected:** the correlation exercise returns evidence IDs W-101, E-203 and N-305, flagged for analyst review. The remediation exercise puts EDGE-01 first and keeps APP-04 open for a retest. On Windows, use `py -3` if `python3` is unavailable.

## 01 / Build a UTC evidence timeline

```sh
python3 timeline.py timeline.jsonl
```

Start with a small, deliberately out-of-order mix of SSH and identity events. The tool validates the timestamps and emits JSON Lines in UTC, sorted by instant, with source line numbers to make the result traceable. For the supplied fixture, the output line order is **2 → 3 → 4 → 1**. The first two events share a timestamp; preserving their input order for display does **not** establish causality.

Input fields: `timestamp` (ISO 8601 with seconds and an explicit offset or `Z`), `source`, `actor`, and `event` (nonempty strings). Blank lines are ignored. Malformed records fail with a line-specific error and no partial output.

**Analyst check:** Which event pairs can actually be correlated? Normalizing clocks makes them comparable; separate identity and host logs still need corroborating identifiers, and clock drift may affect ordering.

## 02 / Explain a sign-in disposition

```sh
python3 triage.py signins.jsonl
```

For each case, the tool returns a decision, reason codes, and one next check. It does not connect to an identity provider, block access, or close an incident.

| Synthetic situation | Suggested disposition |
| --- | --- |
| Verified VPN egress, expected device, no unexpected privileged activity | Document expected context |
| Unexpected device and unexpected privileged activity, even with a known VPN | Escalate for review |
| Other combinations, including unresolved network context | Investigate context |

Input fields: `case` (nonempty string) and `known_vpn`, `expected_device`, `unexpected_privileged_activity` (JSON booleans). These flags are facts an analyst has already assessed for the exercise. A false VPN flag means the expected VPN context is not verified; it does not label a source malicious. Unknown evidence should be investigated before case closure.

**Analyst check:** What independent log would change the second disposition? Start by linking the sign-in and privileged action to the same session. Don’t infer a compromised account from a new device alone.

## Verify

```sh
python3 -m unittest -v
```

The tests cover time offsets, tied timestamps, malformed input, wrong-user or wrong-host correlation, a five-minute correlation window, VPN context, and remediation retests. In a real SOC, replace this exercise’s decision table with the team’s documented policy and verify the underlying evidence first.
