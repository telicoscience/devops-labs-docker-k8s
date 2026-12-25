# Problem 01 · Container exits on startup

**Status** — Exercise design. The app and Docker directories are placeholders.

## Question

How can you tell whether a container failed to start, started and exited, or stayed alive but never became ready?

## Planned experiment

1. Run a small workload with a deliberately missing configuration value in a disposable local cluster.
2. Compare pod events, the previous container log and the last termination reason. Record the exit code and restart count.
3. Supply the missing configuration and wait for the rollout.
4. Verify readiness, a stable restart count and a successful request. Remove the lab resources.

## Evidence to add

Include a manifest, commands, sanitized before-and-after output and a short explanation of the root cause. Keep the failure reproducible without cloud credentials.

[Back to the lab index](../README.md)
