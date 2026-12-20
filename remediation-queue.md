# Case 02 | Decide what to patch first

**Type: Original, synthetic vulnerability management case.** Inspired by the CIAT Nessus topic and followed by CySA+ risk-prioritization practice. The inputs are normalized fixture rows, not genuine scanner exports. No scanner, target, exploit or payload is included.

| Case | Initial disposition | Rationale |
| --- | --- | --- |
| EDGE-01 | P1 · remediate first | Confirmed, internet reachable and marked as known exploited in the fixture, despite a lower base score |
| PAY-02 | P2 · schedule promptly | High-impact asset and high severity; current segmentation narrows exposure but does not eliminate risk |
| SANDBOX-03 | Validate evidence | Highest reported CVSS; weak evidence of applicability, so verify the installed version and configuration |
| APP-04 | Retest | Owner reports a fix; don't close until the approved recheck verifies it |
| APP-05 | Close | Fix and a clean retest are both present in the fixture |

## Remediation handoff

Get the service owner's attention first for EDGE-01. Confirm the affected service and the approved change window, document any temporary exposure reduction, and keep the ticket open until a clean follow-up confirms the fix. For PAY-02, record the compensating control and its owner. Unknown evidence should produce validation work, not a fabricated score adjustment.

```sh
python3 analyst_workbench.py remediate vulnerability-fixture.json
python3 -m unittest -v test_analyst_workbench.py
```

This is a transparent training rubric, not a substitute for organizational SLAs, current advisories, asset-owner input or a validated scan.
