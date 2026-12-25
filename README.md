# Kubernetes Troubleshooting Lab

**What happens between a container exiting and a service becoming unavailable?** This lab starts with an HTTP outage in Docker Compose and prepares a second exercise about a container that exits on startup in Kubernetes.

[Run the Nginx exercise](labs/01-http-outage/) · [Review the first Kubernetes scenario](problem-01-crash-on-start/) · [Roadmap](https://github.com/telicoscience/devops-labs-docker-k8s/issues/1)

## Available today · HTTP outage

The [Nginx runbook](labs/01-http-outage/README.md) walks through stopping a container, reading its status and logs, and verifying recovery with curl. Use the [Compose file](labs/01-http-outage/compose.yaml) on a local machine with Docker Compose v2 and port 18080 free.

## Kubernetes lab layout · Planned work

The directories below are scaffolding. The cluster, manifests and dashboards are not implemented yet.

| Path | Intended exercise |
| --- | --- |
| [problem-01-crash-on-start](problem-01-crash-on-start/) | Reproduce an early exit and identify the cause using events and previous logs. |
| [k8s/base](k8s/base/) and [overlays](k8s/overlays/) | Compare a shared workload with dev and prod configuration in a local cluster. |
| [k8s/charts/myapp](k8s/charts/myapp/) | Package the workload with Helm. |
| [security](security/) | Practice RBAC, Pod Security Standards, Kyverno and network policies. |
| [observability](observability/) | Visualize restart counts and availability. |
| [jobs](jobs/), [scripts](scripts/) and [docs/day1](docs/day1/) | Add repeatable checks, cluster setup and recovery notes. |

## Related project

The [Python DevOps Lab](https://github.com/telicoscience/devops-lab-python-flask) covers Flask, MongoDB and the AWS delivery path. The earlier course files and their original license remain in the [archive branch](https://github.com/telicoscience/devops-labs-docker-k8s/tree/archive/flask-course-labs/curso-devops).
