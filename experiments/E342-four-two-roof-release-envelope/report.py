#!/usr/bin/env python3
"""Join the compact local receipts for the relaxed and exact release screens."""

from hashlib import file_digest
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments/E342"


def read(name):
    path = LOCAL / name
    with path.open("rb") as stream:
        digest = file_digest(stream, "sha256").hexdigest()
    return json.loads(path.read_text()), digest


def report():
    relaxed, relaxed_sha = read("envelope.json")
    exact, exact_sha = read("follow.json")
    cohorts = relaxed.pop("cohorts")
    relaxed["cohorts"] = {}
    for date, cohort in cohorts.items():
        broad = cohort["profiles"]
        tighter = cohort["ground_from_lock"]
        relaxed["cohorts"][date] = {
            "profiles": {key: dict(roots=value["roots"], best=value["best"],
                                    qualifiers=len(value["qualifiers"])) for key, value in broad.items()},
            "tighter_qualifiers": {key: len(value["qualifiers"]) for key, value in tighter.items()},
        }
    return dict(relaxed_report_sha256=relaxed_sha, exact_report_sha256=exact_sha,
                relaxed=relaxed, exact=exact)


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
