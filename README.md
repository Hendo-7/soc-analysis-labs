# SOC Analysis Labs

Two runnable exercises for practicing first-pass security operations triage. The examples and inputs are synthetic, not findings from a real incident. Both programs run offline with Python 3.9+ and the standard library.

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

The tests exercise mixed UTC offsets, tied timestamps, invalid input, decision branches, and a known VPN that does not override escalation. In a real SOC, replace this exercise’s decision table with the team’s documented policy and verify the underlying evidence first.
