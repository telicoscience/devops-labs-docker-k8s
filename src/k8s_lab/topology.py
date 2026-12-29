"""Resolve local lab designs. No infrastructure clients belong in this module."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Layout:
    target: str
    control: str
    extras: tuple[str, ...] = ()
    profile: str = "kind"


# A control must remain observable while the target fails.
LAYOUTS = {
    "http-outage": Layout("Nginx container", "local Docker state and port mapping",
                          profile="compose"),
    "crashloop": Layout("app environment", "known image and exit reason"),
    "imagepull": Layout("image reference", "known digest in the same registry",
                        ("local registry",)),
    "oom": Layout("memory-limited replica", "node memory pressure",
                  ("Prometheus", "bounded allocator")),
    "readiness": Layout("readiness response", "direct liveness and unchanged pod UID"),
    "dns": Layout("one client resolver", "peer DNS and direct ClusterIP access",
                  ("isolated client", "healthy peer")),
    "selector": Layout("Service selector", "direct pod HTTP and DNS lookup"),
    "pending": Layout("canary CPU request", "schedulable control replica",
                      ("scheduler events", "Prometheus")),
    "cpu": Layout("container CPU limit", "offered load and node headroom",
                  ("k6", "Prometheus", "cgroup counters")),
    "database": Layout("database replicas", "API liveness and dataset checksum",
                       ("PostgreSQL", "retained volume", "restore sandbox", "Alertmanager")),
    "rollout": Layout("new revision readiness", "old revision response body",
                      ("k6", "surge capacity")),
    "rbac": Layout("reader RoleBinding", "controller read and denied Secret access",
                   ("scoped reader", "synthetic ConfigMap")),
    "network": Layout("server ingress policy", "allowed peer and forbidden peer",
                      ("policy-enforcing CNI", "three clients"), "kind-policy"),
    "node": Layout("one worker", "observer on a different worker",
                   ("k6", "host resume watchdog"), "kind-multi"),
    "traffic": Layout("request rate", "generator headroom and valid CPU samples",
                      ("k6", "Metrics Server", "HPA", "Prometheus")),
}


def describe(row: dict) -> dict:
    layout = LAYOUTS.get(row["slug"])
    if layout is None:
        raise ValueError("scenario has no topology")
    compose = layout.profile == "compose"
    return {
        "schema_version": 1,
        "scenario": row["id"],
        "status": row["status"],
        "mode": "design-only",
        "profile": layout.profile,
        "workers": {"compose": 0, "kind-multi": 2}.get(layout.profile, 1),
        "scope": "isolated Compose project" if compose else "dedicated local kind cluster",
        "observer": "loopback HTTP client" if compose else "independent in-cluster client",
        "target": layout.target,
        "control": layout.control,
        "extras": list(layout.extras),
        "rollback": row["steps"]["Recovery"],
    }


def render(spec: dict) -> list[str]:
    return [
        "{scenario} · {profile} · {status} · design only".format(**spec),
        "Scope        {scope}".format(**spec),
        "Workers      {workers}".format(**spec),
        "Observer     {observer}".format(**spec),
        "Target       {target}".format(**spec),
        "Control      {control}".format(**spec),
        "Extras       " + (", ".join(spec["extras"]) or "none"),
        "Rollback     {rollback}".format(**spec),
    ]
