# Incident review · <lab ID and run ID>

## Impact and scope

Record the local profile, workload revision, expected behavior, test window, attempted requests, failed requests, latency distribution and unaffected controls. Separate an internal failure from confirmed client impact. Mark missing observations explicitly.

## Timeline

| UTC | Elapsed (ms) | Event | Evidence path |
| --- | ---: | --- | --- |
| | | Healthy baseline | |
| | | Fault applied | |
| | | First signal and detection | |
| | | Mitigation started | |
| | | Stable recovery | |
| | | Cleanup verified | |

## Diagnosis

| Hypothesis | Predicted signal | Observed signal | Decision |
| --- | --- | --- | --- |
| | | | |
| | | | |

Explain the causal chain, contributing conditions and why competing explanations were rejected. Include the independent client observation and the platform signal.

## Recovery and prevention

Describe the change, rollback trigger, data integrity check and verification window. Record failed attempts and what remains unknown. Explain how to reproduce the finding using the recorded versions and command.

| Action | Owner | Tracking issue | Regression test | Review date |
| --- | --- | --- | --- | --- |
| | | | | |

Link the evidence bundle and rerun. Review all artifacts for credentials or personal data before sharing.
