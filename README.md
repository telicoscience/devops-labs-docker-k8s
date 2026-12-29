# Kubernetes Reliability Engineering Lab

Can a service stay available while a rollout fails? This project designs 15 local incidents that compare what a client sees with what Docker or Kubernetes reports.

[Architecture](docs/architecture.md) · [Roadmap](https://github.com/telicoscience/devops-labs-docker-k8s/issues/1) · [Sprint order](docs/roadmap.md) · [Manual Nginx lab](labs/01-http-outage/) · [Bootstrap prompt](docs/bootstrap-prompt.md)

## Available now

The Python CLI lists all 15 designs, shows their topology and investigation plans, checks local tool discovery and validates HTTP samples offline. L01 has a [manual Docker Compose runbook](labs/01-http-outage/README.md). L02–L15 are plans. Cluster operations, live fault injection and automatic recovery are tracked in [#8](https://github.com/telicoscience/devops-labs-docker-k8s/issues/8) and [#17](https://github.com/telicoscience/devops-labs-docker-k8s/issues/17).

### Try it without a cluster

From the repository root with Python 3.11 or later on Linux or macOS:

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install .
k8s-lab scenarios list
k8s-lab topology node
k8s-lab plan crashloop
k8s-lab plan L05 --json
k8s-lab verify L01 --input tests/fixtures/http-synthetic.json
python -m unittest discover -s tests -v
```

Installation may download build tools. The installed commands run offline. Use `k8s-lab doctor --profile compose` or `k8s-lab doctor --profile kind` to check executables on PATH. This does not check the daemon, Compose plugin or cluster health.

Exit codes are 0 for success, 1 for a failed check and 2 for invalid input. Use `--json` after a subcommand for machine-readable results.

## Read the evidence

The [synthetic L01 fixture](tests/fixtures/http-synthetic.json) demonstrates the input format. Each sample stores the numeric curl exit code and HTTP status, using 0 for no HTTP response. The validator requires at least three successful HTTP 200 samples during both baseline and recovery. Every fault sample must show a connection failure or timeout (exit 7 or 28) without an HTTP response. A 404 or 500 fails verification even when curl exits zero.

This verifies the supplied client observations only. Diagnosing a stopped server still requires the container state and logs. No live measurements are bundled with this example.

## First five drills

| Scenario | Diagnostic question | Issue |
| --- | --- | --- |
| L01 · HTTP outage | Did a server answer at all? | [#19](https://github.com/telicoscience/devops-labs-docker-k8s/issues/19) |
| L02 · [Crash loop](problem-01-crash-on-start/) | Did the process start and exit? | [#20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20) |
| L03 · Image pull | Was there a process to inspect? | [#21](https://github.com/telicoscience/devops-labs-docker-k8s/issues/21) |
| L05 · Readiness | Can a running pod receive traffic? | [#22](https://github.com/telicoscience/devops-labs-docker-k8s/issues/22) |
| L07 · Selector mismatch | Why do healthy pods receive no Service traffic? | [#23](https://github.com/telicoscience/devops-labs-docker-k8s/issues/23) |

The remaining ten cover memory, DNS, scheduling, CPU, PostgreSQL, deployments, access control, network policy, worker loss and autoscaling. See the [contribution guide](CONTRIBUTING.md) and [incident review template](docs/postmortem.md).

## Related work

The [Python DevOps Lab](https://github.com/telicoscience/devops-lab-python-flask) has its own delivery roadmap. The earlier course material and license remain on the [archive branch](https://github.com/telicoscience/devops-labs-docker-k8s/tree/archive/flask-course-labs/curso-devops).
