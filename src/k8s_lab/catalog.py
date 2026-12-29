"""The installed package owns the plans. No checkout or network is required."""

import json
import re
from graphlib import CycleError, TopologicalSorter
from importlib.resources import files

FIELDS = (
    "Environment", "Healthy baseline", "Controlled fault", "Observable symptoms",
    "Hypotheses", "Investigation and root cause", "Recovery", "Automated test",
    "Evidence", "Postmortem",
)


def validate(data: dict) -> list[dict]:
    if not isinstance(data, dict) or data.get("schema_version") != 1:
        raise ValueError("unsupported catalog version")
    rows = data.get("scenarios")
    if not isinstance(rows, list) or len(rows) != 15:
        raise ValueError("expected 15 scenarios")
    slugs, issues = set(), set()
    for index, row in enumerate(rows, 1):
        expected = f"L{index:02d}"
        if not isinstance(row, dict) or row.get("id") != expected:
            raise ValueError(f"expected {expected} in catalog order")
        slug, issue = row.get("slug"), row.get("issue")
        steps = row.get("steps")
        deps = row.get("depends_on")
        if not (
            isinstance(slug, str) and re.fullmatch("[a-z][a-z0-9-]*", slug)
            and slug not in slugs and not re.fullmatch("l[0-9]+", slug)
            and type(issue) is int and issue > 0 and issue not in issues
            and isinstance(row.get("name"), str) and row["name"].strip()
            and row.get("priority") in ("P0", "P1", "P2")
            and isinstance(row.get("sprint"), str)
            and re.fullmatch("S(0[0-9]|1[01])", row["sprint"])
            and row.get("status") in ("manual", "planned", "verified")
            and isinstance(deps, list) and issue not in deps
            and all(type(d) is int and d > 0 for d in deps)
        ):
            raise ValueError(f"invalid or duplicate metadata for {expected}")
        if not isinstance(steps, dict) or set(steps) != set(FIELDS) or not all(
            isinstance(value, str) and value.strip() for value in steps.values()
        ):
            raise ValueError(f"incomplete contract for {expected}")
        slugs.add(slug)
        issues.add(issue)

    # Non-lab issues are external milestones. Validate the edges between labs.
    schedule = {r["issue"]: r["sprint"] for r in rows}
    graph = {r["issue"]: set(r["depends_on"]) & issues for r in rows}
    try:
        TopologicalSorter(graph).prepare()
    except CycleError as exc:
        raise ValueError("dependency cycle between scenarios") from exc
    for issue, prerequisites in graph.items():
        if any(schedule[dep] > schedule[issue] for dep in prerequisites):
            raise ValueError(f"issue #{issue} depends on a later sprint")
    return rows


def load() -> list[dict]:
    raw = files("k8s_lab").joinpath("catalog.json").read_text(encoding="utf-8")
    return validate(json.loads(raw))


def lookup(key: str) -> dict:
    for row in load():
        if key.lower() in (row["id"].lower(), row["slug"], row["id"][1:]):
            return row
    raise ValueError(f"unknown scenario {key!r}. Run k8s-lab scenarios list")
