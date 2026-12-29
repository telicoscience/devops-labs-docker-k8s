# Lab architecture

**Decision** · Keep planning offline and put each live drill inside a disposable local environment. One experiment changes one target while a separate observer checks the user-visible result. The first release of the CLI implements planning, topology inspection and L01 sample verification. The diagram below specifies the intended live system.

```mermaid
flowchart TD
    Operator["Operator"] --> CLI["k8s-lab"]
    CLI --> Catalog["Catalog and topology"]
    Catalog --> Plan["Offline plan"]
    Plan --> Gate{"Live execution approved?"}
    Gate -->|No| Preview["Print design"]
    Gate -->|Yes| Guard["Check local ownership and budgets"]
    Guard --> Journal["Lock and persist undo data"]
    Journal --> Runner["Scenario runner"]
    Runner --> Compose["Compose adapter"]
    Runner --> Kind["Kubernetes adapter"]
    Compose --> Nginx["Loopback Nginx"]
    Kind --> Service["Service and synthetic workload"]
    Observer["Independent client"] --> Nginx
    Observer --> Service
    Observer --> Evidence["Run evidence"]
    Runner --> Evidence
    Service --> Signals["Metrics and logs"]
    Signals --> Evidence
    Evidence --> Review["Assertions and postmortem"]
```

## Inspect the design

Run `k8s-lab topology L14` to see the worker-loss design or `k8s-lab topology network --json` to inspect policy prerequisites. The output describes a target configuration and never probes a host. Use `k8s-lab plan L14` for its ten-step experiment.

| Profile | Labs | Worker nodes | Isolation and trade-off |
| --- | --- | ---: | --- |
| compose | L01 | 0 | A loopback listener and a separate client isolate HTTP transport with minimal overhead. |
| kind | L02–L12, L15 | 1 | One control plane and one worker keep the base local. Only enable a registry, database, load generator or metrics stack when required. |
| kind-policy | L13 | 1 | Build with a policy-enforcing CNI from the start. Require an allow and deny control before fault injection. |
| kind-multi | L14 | 2 | Keep the observer on the surviving worker and the resume watchdog on the host. Budget for replacement pods before the drill. |

Worker counts exclude the control plane. The multi-worker profile shares one host and cannot demonstrate physical failure-domain independence. Capacity experiments must report host limits. No cloud account, public ingress, hosted database or image publication is required.

## Component boundaries

| Boundary | Responsibility | Delivery |
| --- | --- | --- |
| [Catalog](../src/k8s_lab/catalog.py) and [topology](../src/k8s_lab/topology.py) | Resolve a scenario, validate the ten fields, check lab dependencies and select the target, control and rollback. | Offline |
| [Evidence validator](../src/k8s_lab/evidence.py) | Reject missing phases, invalid samples and unsuccessful HTTP recovery even when curl exits zero. | L01 client samples |
| Local environment | Provision a unique Compose project or kind cluster with an explicit kubeconfig and recorded identity. | S01 |
| Workload and observer | Serve a known response on an internal Service. Measure the client path from an independent pod, outside the target selector. | S02 |
| Runner and adapters | Record every transition, enforce limits, restore owned resources and verify cleanup. | S02 |
| Signals | Use Prometheus for bounded metrics, Alloy and Loki for structured logs, Grafana for investigation and Alertmanager for local notification. | S04 |
| Load and analysis | Generate bounded traffic with k6. Export raw attempts and compare repeated trials offline. | S05–S09 |

The catalog holds the experiment questions and recovery steps. The topology module maps each stable slug to its runtime needs. Adding a scenario requires both entries and a test. GitHub issue dependencies describe delivery order, independent of the services required at runtime.

## Live execution contract

1. **Select and guard.** Planning is the default. A future runner requires explicit execution, a local Docker daemon, an exclusive lock, a run ID, a time limit and resource ceilings. Check ownership before every write. For kind verify the dedicated kubeconfig, recorded cluster identity and managed namespace. Do not alter the operator’s current context.
2. **Establish health.** Save a known-good revision and an independent client baseline. Verify the diagnostic control and available capacity. Stop on missing probes, permissions or metrics. Report a blocked run separately from a failed assertion.
3. **Persist and inject.** Before a mutation, record the exact resource identity, prior state and inverse operation under ignored `.lab/<run-id>/`. Keep credentials outside this journal. Bound the change to the named target.
4. **Observe and diagnose.** Sample the client and the platform separately. Confirm the expected fault signature and exclude the competing explanation in the plan. An unrelated outage fails the experiment even if the service later recovers.
5. **Recover and verify.** Stop load and reverse mutations in reverse order on success, timeout, interruption or failed assertion. Revalidate identity on resume. A second recovery must make no changes. Require both healthy client samples and a stable platform control for the declared window.
6. **Clean up and report.** Remove only owned resources, then check for leftovers. If cleanup fails, retain the journal and report incomplete recovery. Store shareable, sanitized results separately under `artifacts/<lab>/<run-id>/` using the [evidence contract](../CONTRIBUTING.md) and [review template](postmortem.md).

L14 is the sole worker-level exception. Record the local worker container ID and arm an independent host watchdog before pausing it. Abort if it is a control plane, hosts the observer or cannot be resumed independently. Operations on unrelated clusters, system DNS and shared hosts are outside the design.

## How an incident earns a pass

For **L05**, a running process can lose readiness. The client must lose the Service path while direct liveness succeeds and the pod UID stays fixed. For **L07**, the same client symptom occurs while the pod remains Ready and the selector no longer matches. In **L11**, a failed release can leave all client requests successful because the former revision still serves traffic. Each case needs a distinct platform assertion.

Record UTC events for correlation and monotonic durations for timing. Report detection from fault injection to the first qualifying alert. Measure user-visible recovery from first impact to the start of sustained health. If no client request failed, report no observed interruption. If the observer failed, mark the result inconclusive.

## Delivery gates

The offline wheel and CLI matrix in S00 unlocks S01. The follow-up Compose and kind checks in issue #16 depend on their respective implementations. They do not block creating those environments. Before release, require two clean executions of every drill, including cancellation recovery, and a reviewed evidence bundle. See the [sprint plan](roadmap.md).
