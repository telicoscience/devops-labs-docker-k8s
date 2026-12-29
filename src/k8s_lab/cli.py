"""Read-only entry point. The runner in #17 will own all mutations."""

import argparse
import json
import shutil
import sys
from pathlib import Path

from . import catalog, topology
from .evidence import verify_http


def parser() -> argparse.ArgumentParser:
    root = argparse.ArgumentParser(prog="k8s-lab", description=__doc__)
    commands = root.add_subparsers(dest="command", required=True)
    scenarios = commands.add_parser("scenarios", help="inspect the packaged catalog")
    listing = scenarios.add_subparsers(required=True).add_parser("list")
    plan = commands.add_parser("plan", help="show a drill without executing it")
    plan.add_argument("scenario", help="ID, number or slug, e.g. L02, 02 or crashloop")
    layout = commands.add_parser("topology", help="inspect the proposed runtime and controls")
    layout.add_argument("scenario", help="ID, two-digit number or slug")
    doctor = commands.add_parser("doctor", help="check executable discovery on PATH only")
    doctor.add_argument("--profile", choices=("compose", "kind"), default="kind")
    verify = commands.add_parser("verify", help="validate L01 client observations offline")
    verify.add_argument("scenario", choices=("L01",))
    verify.add_argument("--input", type=Path, required=True)
    for command in (listing, plan, layout, doctor, verify):
        command.add_argument("--json", action="store_true", help="emit JSON")
    return root


def dispatch(args):
    if args.command == "scenarios":
        rows = [{k: v for k, v in row.items() if k != "steps"} for row in catalog.load()]
        lines = [
            "{id}  {priority}  {sprint}  {status:8}  {slug:13}  {name} (#{issue})".format(**r)
            for r in rows
        ]
        return rows, lines, 0
    if args.command == "topology":
        spec = topology.describe(catalog.lookup(args.scenario))
        return spec, topology.render(spec), 0
    if args.command == "plan":
        row = catalog.lookup(args.scenario)
        lines = ["{id} · {name} · {status} · {priority} · {sprint} · #{issue}".format(**row),
                 "Plan only. No resources changed."]
        for n, field in enumerate(catalog.FIELDS, 1):
            lines.append(f"{n}. {field}\n   {row['steps'][field]}")
        return row, lines, 0
    if args.command == "doctor":
        tools = ("docker", "curl") if args.profile == "compose" else ("docker", "kind", "kubectl")
        found = {tool: bool(shutil.which(tool)) for tool in tools}
        lines = ["PATH only. Daemon, Compose plugin and cluster health are unchecked."]
        lines.extend(f"{tool} {'found' if ok else 'missing'}" for tool, ok in found.items())
        return {"scope": "PATH only", "tools": found}, lines, 0 if all(found.values()) else 1
    result = verify_http(args.input)
    reason = ", ".join(result["failed_samples"])
    return result, ["L01 client samples only", f"FAIL {reason}" if reason else "PASS"], int(bool(reason))


def main(argv=None) -> int:
    args = parser().parse_args(argv)
    try:
        data, lines, code = dispatch(args)
    except (OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}) if args.json else str(exc), file=sys.stderr)
        return 2
    print(json.dumps(data, ensure_ascii=False) if args.json else "\n".join(lines))
    return code
