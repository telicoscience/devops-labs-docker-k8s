# Contributing a reliability drill

Start with the [delivery plan](docs/roadmap.md) and the [live backlog](https://github.com/telicoscience/devops-labs-docker-k8s/issues/1). Work from an unblocked ticket on a topic branch. Use one pull request per independently verifiable change. Keep ownership checks and rollback in the same change as any mutation.

## Contract

Use [the catalog](src/k8s_lab/catalog.json) as the source for CLI plans. Keep issue links, aliases, dependencies and sprint order consistent. Preserve the ten fields and test both the intended fault and a competing explanation. Use only local synthetic workloads. Never change a global context, a shared cluster or the course archive.

## Evidence for a future live drill

Store raw runs under ignored `artifacts/<lab>/<run-id>/`. Keep an allowlisted summary for review. Never export tokens, kubeconfigs, environment dumps or raw Secret objects.

- **run.json** records schema version, lab ID, run ID, commit, tool and image versions, host budget, profile, seed, status, explicit limits and cleanup outcome.
- **events.jsonl** records phase, UTC time, monotonic elapsed milliseconds, source, observation and assertion outcome. Include client and resource controls before, during and after.
- **samples.csv** records request times, result, latency and transport failures. Separate invalid samples and load-generator drops. Count a successful request only if the expected body and status arrive within the declared deadline.
- **review.md** uses the [postmortem](docs/postmortem.md). State fault-to-detection and first-impact-to-sustained-recovery intervals separately. If the user saw no interruption, record no observed impact. Leave unknown durations unavailable.

Declare a recovery window before injecting a fault. Stop when the budget expires, a control fails unexpectedly or the operator interrupts. Restore only owned resources and check cleanup independently. Repeat from a clean environment. Mark missing prerequisites as blocked. A successful synthetic fixture demonstrates validator behavior only.

## Before opening a PR

Build the wheel, install it outside the source tree and run the [acceptance commands](docs/bootstrap-prompt.md#acceptance-commands). Include the issue, commands, sample output, failure cases, cleanup result and remaining limitations. Keep an implementation ticket open until its acceptance checks pass.
