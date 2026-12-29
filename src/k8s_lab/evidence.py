"""Check client-side L01 observations without claiming a complete drill."""

import json
from pathlib import Path


def verify_http(path: Path) -> dict:
    payload = json.loads(path.read_text(encoding="utf-8"))
    phases = ("baseline", "fault", "recovery")
    if not isinstance(payload, dict) or set(payload) != set(phases):
        raise ValueError("expected baseline, fault and recovery arrays")
    failed = []
    for phase in phases:
        samples = payload[phase]
        if not isinstance(samples, list) or len(samples) < (1 if phase == "fault" else 3):
            raise ValueError(f"insufficient samples in {phase}")
        for index, sample in enumerate(samples, 1):
            if not isinstance(sample, dict) or set(sample) != {"curl_exit", "http"}:
                raise ValueError(f"invalid {phase} sample {index}")
            pair = sample["curl_exit"], sample["http"]
            if any(type(value) is not int for value in pair):
                raise ValueError("curl_exit and http must be integers")
            valid = pair in ((7, 0), (28, 0)) if phase == "fault" else pair == (0, 200)
            if not valid:
                failed.append(f"{phase}[{index}]")
    return {"scenario": "L01", "scope": "client samples only", "passed": not failed,
            "failed_samples": failed}
