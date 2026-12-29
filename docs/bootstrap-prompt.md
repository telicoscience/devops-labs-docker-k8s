# Bootstrap prompt for k8s-lab

Copy the following brief into a coding agent with access to the repository.

---

Act as a platform engineer and Python maintainer. Work in [telicoscience/devops-labs-docker-k8s](https://github.com/telicoscience/devops-labs-docker-k8s). Deliver the smallest working foundation for a local Kubernetes reliability portfolio. Use English for repository content. Report to the maintainer in Brazilian Portuguese.

## Inspect before editing

1. Read repository instructions, status, branches, current PRs, [roadmap #1](https://github.com/telicoscience/devops-labs-docker-k8s/issues/1), [#15](https://github.com/telicoscience/devops-labs-docker-k8s/issues/15), [architecture](architecture.md) and [#16](https://github.com/telicoscience/devops-labs-docker-k8s/issues/16). Read the 15 linked lab briefs. Check for a pending foundation PR before starting from main. Reuse existing work and preserve local changes, the Nginx runbook and the course archive.
2. Work in a dedicated branch. If this foundation already exists, audit it against the acceptance criteria, fix only demonstrated gaps and run the tests again. Do not duplicate issues, overwrite a working CLI, close tasks without evidence, merge or publish a release.
3. Scope this run to S00. Build a functional, offline planning CLI and the initial test gates. Do not operate a cluster, install system services, provision cloud infrastructure or simulate completed incidents. If the foundation passes, report the next unblocked S01 work.

## Deliverables

- A Python 3.11+ package with a src layout, pyproject.toml, a console entry point named `k8s-lab` and module invocation. Use argparse, importlib.resources and unittest. No runtime dependency or checkout path for offline commands.
- A single versioned catalog packaged in the wheel. Include the ID, slug, title, sprint, priority, GitHub issue, dependency numbers, implementation status and ten nonempty scenario-specific steps for every row below. Use the GitHub briefs for expected evidence. Reject duplicates, invalid metadata and malformed steps. Check dependency order.
- `scenarios list`, `plan <ID|number|slug>`, `doctor --profile compose|kind`, `topology <ID|number|slug>` and `verify L01 --input PATH`. Support --json on every leaf command, stable exit codes (0 pass, 1 failed check, 2 invalid input), actionable errors and no stack traces for expected errors. Doctor checks PATH only. Do not execute untrusted configuration or contact the cluster during discovery.
- Verify HTTP samples with three exact HTTP 200s and successful curl exits in each healthy phase, and at least one recorded transport failure (curl 7 or 28, HTTP 0) during the outage. Ensure 404, 500, missing fault and malformed input fail. Label fixtures synthetic. A client check alone cannot certify a drill.
- Include a concise README with copyable commands, current versus planned functionality, an ordered roadmap, contributor instructions, an evidence contract and a blameless postmortem template. Omit empty placeholder directories. Keep the existing Compose exercise accessible.
- Provide a read-only GitHub Actions workflow on pull requests and pushes to main. Pin action commits, bound execution time, build and install wheels on Python 3.11–3.13, run tests, then smoke-test from outside the checkout. Do not claim the later integration gates are shipped.

## Lab contracts

Each issue specifies a reproducible environment, healthy baseline, controlled fault, symptoms, alternative hypotheses, investigation and root cause, recovery, automated test, evidence and postmortem. Preserve those distinctions in the catalog.

| ID | Alias | Incident | Priority | Sprint | Issue |
| --- | --- | --- | --- | --- | --- |
| L01 | http-outage | HTTP outage in Docker Compose | P0 | S01 | [#19](https://github.com/telicoscience/devops-labs-docker-k8s/issues/19) |
| L02 | crashloop | CrashLoopBackOff at startup | P0 | S02 | [#20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20) |
| L03 | imagepull | ImagePullBackOff from a missing image | P0 | S03 | [#21](https://github.com/telicoscience/devops-labs-docker-k8s/issues/21) |
| L04 | oom | OOMKilled under a memory limit | P1 | S05 | [#25](https://github.com/telicoscience/devops-labs-docker-k8s/issues/25) |
| L05 | readiness | Running pod fails readiness | P0 | S03 | [#22](https://github.com/telicoscience/devops-labs-docker-k8s/issues/22) |
| L06 | dns | DNS resolution failure isolated to one client | P1 | S06 | [#27](https://github.com/telicoscience/devops-labs-docker-k8s/issues/27) |
| L07 | selector | Service selector mismatch | P0 | S03 | [#23](https://github.com/telicoscience/devops-labs-docker-k8s/issues/23) |
| L08 | pending | Pending pods from unschedulable requests | P1 | S05 | [#26](https://github.com/telicoscience/devops-labs-docker-k8s/issues/26) |
| L09 | cpu | CPU throttling and tail latency | P1 | S05 | [#28](https://github.com/telicoscience/devops-labs-docker-k8s/issues/28) |
| L10 | database | PostgreSQL interruption and data integrity | P1 | S07 | [#31](https://github.com/telicoscience/devops-labs-docker-k8s/issues/31) |
| L11 | rollout | Broken rolling deployment under traffic | P1 | S07 | [#32](https://github.com/telicoscience/devops-labs-docker-k8s/issues/32) |
| L12 | rbac | RBAC denial for a namespaced reader | P1 | S06 | [#29](https://github.com/telicoscience/devops-labs-docker-k8s/issues/29) |
| L13 | network | NetworkPolicy blocks one authorized client | P1 | S06 | [#30](https://github.com/telicoscience/devops-labs-docker-k8s/issues/30) |
| L14 | node | Single worker loss and pod rescheduling | P1 | S08 | [#33](https://github.com/telicoscience/devops-labs-docker-k8s/issues/33) |
| L15 | traffic | Traffic spike and horizontal autoscaling | P1 | S08 | [#34](https://github.com/telicoscience/devops-labs-docker-k8s/issues/34) |

## Future runner boundary

Reserve cluster create/status/destroy, deploy, inject, diagnose, recover, verify, report and run for the tickets that implement them. No placeholder command may claim success. Model a baseline, injection, diagnosis, rollback, health verification and cleanup with timeouts and a persisted journal. Require a dedicated local context, verified cluster identity, owned namespace, synthetic data, a resource budget and explicit execution. Default to planning. Never select a remote daemon or rely on the global current context.

Capture observations separately from hypotheses. Store sanitized JSON and Markdown by run ID. Measure durations with a monotonic clock and use UTC for correlation. Distinguish no user impact, missing data, timeout, failed assertions, incomplete recovery and a successful run. No invented numbers.

## Acceptance commands

Run from a clean checkout in a disposable virtual environment on Linux.

```bash
set -eu
python3 -m venv .venv
. .venv/bin/activate
work="$(mktemp -d)"
python -m pip wheel --no-deps --wheel-dir "$work" .
python -m pip install --no-deps "$work"/*.whl
python -m unittest discover -s tests -v
k8s-lab verify L01 --input tests/fixtures/http-synthetic.json --json
(
  cd "$work"
  k8s-lab scenarios list --json > scenarios.json
  python -c 'import json; assert len(json.load(open("scenarios.json"))) == 15'
  k8s-lab plan crashloop --json
  python -m k8s_lab plan L15
  k8s-lab topology node --json
  if k8s-lab plan L99; then exit 1; else test "$?" -eq 2; fi
)
```

Test negative cases for absent tools, duplicate identifiers, missing fields and a wrong HTTP response. Confirm no mutation occurs during planning. Check every internal link. Group focused commits, open one PR against main when changes are needed and report branch, changed files, actual tests, skipped checks, limitations and the next two issues. Do not modify unrelated repositories.
