# Case 01 | The sign-in that looked routine

**Type: Original, synthetic SOC case.** This extends CIAT training in Windows event review, SIEM triage and incident response. It is not a claim of a real incident, a deployed detection or paid SOC experience.

## Analyst handoff

**Escalate to incident response.** A Windows Security success on the affected host precedes a suspicious endpoint process and an outbound connection from the same host. A legitimate VPN check-in from a different account is a distractor. The data do not establish what was transferred or prove how the account was accessed.

| Time (UTC) | Evidence ID | Source | Finding |
| --- | --- | --- | --- |
| 14:02:10 | W-101 | Windows Security | Successful remote interactive logon, Event 4624, on WS-14 |
| 14:03:01 | E-203 | Endpoint telemetry | A suspicious process was observed on WS-14 in the same account context |
| 14:04:11 | N-305 | Network flow | Outbound session from WS-14 to a previously unseen destination in this fixture |
| 14:04:35 | V-090 | Identity/VPN | Expected employee VPN login, different account; does not corroborate W-101 |

**Decision:** Preserve the native exports and raw timestamps; validate the identity, access path and intended use with the system owner. Refer containment to the incident lead for coordinated endpoint isolation and account protection if activity is ongoing. Don't infer exfiltration from flows alone, or bulk-disable accounts based on a single alert.

**If the process event is missing:** Check whether the endpoint emitted it and whether the collector received it. Treat those as different failure points. Local absence and central absence are not interchangeable.

## Reproduce the readout

```sh
python3 analyst_workbench.py correlate incident-evidence.json
python3 -m unittest -v test_analyst_workbench.py
```

The helper requires an explicit time zone. It matches account and host for the login-to-process step, then looks for outbound flow from the same host within five minutes of the login. Correlation is a triage lead; network attribution still needs verification.
