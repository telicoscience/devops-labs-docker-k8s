# L02 · Container exits on startup

[Issue #20](https://github.com/telicoscience/devops-labs-docker-k8s/issues/20) · [Roadmap](../docs/roadmap.md) · [All labs](../README.md)

**Planned for S02.** Inspect the design with `k8s-lab plan crashloop`. A live implementation depends on the cluster, service and reversible runner.

The test removes APP_MODE from a single-replica deployment. The local fixture must start and exit with code 42. A missing required ConfigMap could prevent the container from starting and would test a different failure.

Correlate previous logs with termination state and repeated restarts. Restore the saved pod template, wait for sustained readiness and verify client traffic. Compare restart counts only within the same pod UID. Capture the timeline and complete the [incident review](../docs/postmortem.md).
