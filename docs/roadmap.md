# Delivery plan

[Live tracker](https://github.com/telicoscience/devops-labs-docker-k8s/issues/1) · This file records the planned order. GitHub tracks progress.

Build a local reliability lab where a reviewer can reproduce a failure, challenge its diagnosis and verify recovery. All 15 scenarios use synthetic workloads. No AWS account or paid infrastructure is required.

## Execution order

See the [architecture and delivery gates](architecture.md). Only the offline checks in #16 block S01. Its Compose and kind jobs follow their respective implementations.

Start with [#15](https://github.com/telicoscience/devops-labs-docker-k8s/issues/15) and [#16](https://github.com/telicoscience/devops-labs-docker-k8s/issues/16). Sprints are delivery increments, not deadlines. Work in the order below, following each ticket’s dependencies. Keep one drill in progress per environment. Each sprint ends with a reproducible demo.

- **P0 · S00–S03** — unblock a safe, repeatable core and five distinct incidents.
- **P1 · S04–S10** — complete the other ten incidents, quantify impact and verify a release candidate.
- **P2 · S11** — optional host and namespace automation after the core is usable.

## Definition of done

Every lab covers environment, healthy baseline, bounded fault, symptoms, competing hypotheses, root cause, recovery, automated test, evidence and postmortem. Verify a healthy control first, match the intended fault, then verify recovery at both the client and resource levels. Test interruption and a second clean run. Missing prerequisites are not a pass.

Use explicit local ownership checks, limited resources, a rollback deadline and an independent observer. Store sanitized evidence per run with commit, versions, workload profile, UTC events, monotonic durations, raw measurements, assertions and cleanup status. Record real results only. Close each ticket after a reviewed PR and its required evidence.

## Sprint backlog

### S00 · P0 · Bootstrap the project

Install the CLI from a clean checkout, validate all 15 plans and exercise failure paths in CI.

- [#15](https://github.com/telicoscience/devops-labs-docker-k8s/issues/15) — Package k8s-lab and ship the scenario catalog
- [#16](https://github.com/telicoscience/devops-labs-docker-k8s/issues/16) — Gate changes on packaging, contracts and smoke tests (after [#15](https://github.com/telicoscience/devops-labs-docker-k8s/issues/15))

### S01 · P0 · Prove isolation and local recovery

Run the Compose drill twice and create and remove a dedicated kind cluster twice without touching the default context.

- [#8](https://github.com/telicoscience/devops-labs-docker-k8s/issues/8) — Create and destroy an isolated kind cluster (after [#16](https://github.com/telicoscience/devops-labs-docker-k8s/issues/16) offline checks)
- [#19](https://github.com/telicoscience/devops-labs-docker-k8s/issues/19) — L01 · HTTP outage in Docker Compose (after [#16](https://github.com/telicoscience/devops-labs-docker-k8s/issues/16) offline checks)

### S02 · P0 · Make the first Kubernetes incident reproducible

Deploy a minimal HTTP service. Detect and reverse a crash through the CLI, with a redacted timeline.

- [#9](https://github.com/telicoscience/devops-labs-docker-k8s/issues/9) — Deploy a minimal HTTP service and a separate observer (after [#8](https://github.com/telicoscience/devops-labs-docker-k8s/issues/8))
- [#17](https://github.com/telicoscience/devops-labs-docker-k8s/issues/17) — Implement reversible scenario execution and evidence capture (after [#9](https://github.com/telicoscience/devops-labs-docker-k8s/issues/9))
- [#20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20) — L02 · CrashLoopBackOff at startup (after [#17](https://github.com/telicoscience/devops-labs-docker-k8s/issues/17))

### S03 · P0 · Distinguish four outage signatures

Prove why a failed pull, a crash, an unready pod and a bad selector need different remedies.

- [#21](https://github.com/telicoscience/devops-labs-docker-k8s/issues/21) — L03 · ImagePullBackOff from a missing image (after [#20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20))
- [#22](https://github.com/telicoscience/devops-labs-docker-k8s/issues/22) — L05 · Running pod fails readiness (after [#20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20))
- [#23](https://github.com/telicoscience/devops-labs-docker-k8s/issues/23) — L07 · Service selector mismatch (after [#20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20))

### S04 · P1 · Measure symptoms and correlate requests

Reproduce one incident, fire and clear an alert, then find its synthetic request in logs.

- [#10](https://github.com/telicoscience/devops-labs-docker-k8s/issues/10) — Observe request health and validate alert delivery (after [#20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20), [#22](https://github.com/telicoscience/devops-labs-docker-k8s/issues/22), [#23](https://github.com/telicoscience/devops-labs-docker-k8s/issues/23), [#21](https://github.com/telicoscience/devops-labs-docker-k8s/issues/21))
- [#11](https://github.com/telicoscience/devops-labs-docker-k8s/issues/11) — Correlate synthetic HTTP failures with structured logs (after [#10](https://github.com/telicoscience/devops-labs-docker-k8s/issues/10))

### S05 · P1 · Diagnose resource pressure

Identify memory, scheduling and CPU faults using independent observations under bounded load.

- [#24](https://github.com/telicoscience/devops-labs-docker-k8s/issues/24) — Build a bounded load generator and measurement harness (after [#10](https://github.com/telicoscience/devops-labs-docker-k8s/issues/10))
- [#25](https://github.com/telicoscience/devops-labs-docker-k8s/issues/25) — L04 · OOMKilled under a memory limit (after [#10](https://github.com/telicoscience/devops-labs-docker-k8s/issues/10))
- [#26](https://github.com/telicoscience/devops-labs-docker-k8s/issues/26) — L08 · Pending pods from unschedulable requests (after [#10](https://github.com/telicoscience/devops-labs-docker-k8s/issues/10))
- [#28](https://github.com/telicoscience/devops-labs-docker-k8s/issues/28) — L09 · CPU throttling and tail latency (after [#24](https://github.com/telicoscience/devops-labs-docker-k8s/issues/24))

### S06 · P1 · Isolate name resolution and authorization failures

Prove the failure boundary for DNS, RBAC and network policy with independent positive controls.

- [#18](https://github.com/telicoscience/devops-labs-docker-k8s/issues/18) — Provision a local policy-capable network profile (after [#8](https://github.com/telicoscience/devops-labs-docker-k8s/issues/8), [#9](https://github.com/telicoscience/devops-labs-docker-k8s/issues/9))
- [#27](https://github.com/telicoscience/devops-labs-docker-k8s/issues/27) — L06 · DNS resolution failure isolated to one client (after [#11](https://github.com/telicoscience/devops-labs-docker-k8s/issues/11))
- [#29](https://github.com/telicoscience/devops-labs-docker-k8s/issues/29) — L12 · RBAC denial for a namespaced reader (after [#9](https://github.com/telicoscience/devops-labs-docker-k8s/issues/9))
- [#30](https://github.com/telicoscience/devops-labs-docker-k8s/issues/30) — L13 · NetworkPolicy blocks one authorized client (after [#18](https://github.com/telicoscience/devops-labs-docker-k8s/issues/18), [#27](https://github.com/telicoscience/devops-labs-docker-k8s/issues/27))

### S07 · P1 · Recover data and release paths

Verify synthetic data survives a database interruption and a failed rollout is reversed under traffic.

- [#31](https://github.com/telicoscience/devops-labs-docker-k8s/issues/31) — L10 · PostgreSQL interruption and data integrity (after [#22](https://github.com/telicoscience/devops-labs-docker-k8s/issues/22), [#11](https://github.com/telicoscience/devops-labs-docker-k8s/issues/11))
- [#32](https://github.com/telicoscience/devops-labs-docker-k8s/issues/32) — L11 · Broken rolling deployment under traffic (after [#22](https://github.com/telicoscience/devops-labs-docker-k8s/issues/22), [#24](https://github.com/telicoscience/devops-labs-docker-k8s/issues/24))

### S08 · P1 · Test capacity and node loss

Run bounded multi-worker and autoscaling drills with an explicit stop budget.

- [#33](https://github.com/telicoscience/devops-labs-docker-k8s/issues/33) — L14 · Single worker loss and pod rescheduling (after [#24](https://github.com/telicoscience/devops-labs-docker-k8s/issues/24), [#9](https://github.com/telicoscience/devops-labs-docker-k8s/issues/9))
- [#34](https://github.com/telicoscience/devops-labs-docker-k8s/issues/34) — L15 · Traffic spike and horizontal autoscaling (after [#24](https://github.com/telicoscience/devops-labs-docker-k8s/issues/24), [#28](https://github.com/telicoscience/devops-labs-docker-k8s/issues/28))

### S09 · P1 · Compare resilience strategies

Publish a reproducible experiment with raw samples, uncertainty and a decision record.

- [#35](https://github.com/telicoscience/devops-labs-docker-k8s/issues/35) — Compare replica count, readiness and autoscaling under load (after [#22](https://github.com/telicoscience/devops-labs-docker-k8s/issues/22), [#33](https://github.com/telicoscience/devops-labs-docker-k8s/issues/33), [#34](https://github.com/telicoscience/devops-labs-docker-k8s/issues/34))

### S10 · P1 · Release the incident portfolio

Publish a local demonstration, a release candidate, regression matrix and evidence index for 15 drills.

- [#14](https://github.com/telicoscience/devops-labs-docker-k8s/issues/14) — Publish a verified 15-lab release candidate and incident drill

### S11 · P2 · Rebuild the development environment

Optionally reproduce host and namespace setup with Ansible and Terraform. Keep the core local path independent.

- [#12](https://github.com/telicoscience/devops-labs-docker-k8s/issues/12) — Rebuild an optional sandbox namespace with Terraform (after [#8](https://github.com/telicoscience/devops-labs-docker-k8s/issues/8), [#14](https://github.com/telicoscience/devops-labs-docker-k8s/issues/14))
- [#13](https://github.com/telicoscience/devops-labs-docker-k8s/issues/13) — Prepare an optional disposable Linux host with Ansible (after [#8](https://github.com/telicoscience/devops-labs-docker-k8s/issues/8), [#14](https://github.com/telicoscience/devops-labs-docker-k8s/issues/14))

## Scope boundary

The former Flask course work ([#2](https://github.com/telicoscience/devops-labs-docker-k8s/issues/2)–[#7](https://github.com/telicoscience/devops-labs-docker-k8s/issues/7)) is outside this track. See the [Python project](https://github.com/telicoscience/devops-lab-python-flask/issues/1) and [course archive](https://github.com/telicoscience/devops-labs-docker-k8s/tree/archive/flask-course-labs). The local HTTP fixture and optional PostgreSQL profile are independent.
