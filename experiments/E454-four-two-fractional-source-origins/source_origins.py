#!/usr/bin/env python3
"""Compare two fractional Mario positions with identical camera and source terrain."""

import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
E450 = HERE.parent / "E450-four-two-plant-free-source-camera-hold"
GRANTS = (1, 3)
MAX_ADVANCES = 8_000_000


def source_module():
    spec = importlib.util.spec_from_file_location("plant_free_contact", E450 / "contact.py")
    contact = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(contact)
    return contact


def comparison(result):
    return {
        "complete": result["complete"],
        "advances": result["advances"],
        "last_complete_frame": result["layers"][-1]["frame"],
        "first_pushes": result["first_pushes"],
        "closest_top_support": result["closest_top_support"],
        "qualifying_arrivals": len(result["qualifying"]),
        "first_qualifying": min(result["qualifying"], key=lambda sample: sample["frame"], default=None),
    }


def main():
    contact = source_module()
    recovery = contact.recovery
    pinned, _, pinned_sha = contact.controls()
    recorded = contact.carry.load(E450 / "evidence.json")
    assert recorded["pinned_trace_sha256"] == pinned_sha
    root = recovery.state(pinned[contact.DESCENT])
    x, camera, speed, direction, timer, vertical = root
    resolve = recovery.collision_model(recovery.terrain(pinned[contact.DESCENT]))
    recovery.FIRST = contact.DESCENT
    recovery.MAX_ADVANCES = MAX_ADVANCES
    recovery.future_reach = contact.foot_reach
    assert recovery.LAST == contact.GATE

    cases = {0: comparison(recorded["model"]["ordered_terminal"])}
    for ticks in GRANTS:
        assert (x + ticks) // contact.PIXEL == x // contact.PIXEL
        origin = (x + ticks, camera, speed, direction, timer, vertical)
        cases[ticks] = comparison(recovery.screen({origin: f"E447 plus {ticks}/16 X"}, resolve))

    summary = {
        "origin_frame": contact.DESCENT,
        "origin_state": root,
        "pinned_trace_sha256": pinned_sha,
        "limit_per_grant": MAX_ADVANCES,
        "x_ticks_granted": cases,
    }
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
