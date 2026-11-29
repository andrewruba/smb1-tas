#!/usr/bin/env python3
"""Check one wider camera column at the first stock NES 4-2 brick."""

import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E317-four-two-variable-corner-jump"))
import jump

phases, corner = jump.phases, jump.corner
CONTACT = 6789


def screen():
    archive, phase3, tiles, vertical, controls = phases.archived_controls()
    roots, measured = phases.observed_roots(archive, phases.root_config(archive))
    assert len(roots) == 64 and not measured["rejected"]
    assert corner.CONTACT == CONTACT
    ground_control = phases.check_ground_recurrence(phase3, tiles)
    terrain = jump.checked_terrain(archive, tiles)
    start = jump.prepare(roots, terrain)[6773]
    path = {f: pose for f, pose in jump.vertical_path(6773, 11).items() if f <= CONTACT}
    assert all((y, speed % 256) == vertical[f] for f, (y, speed, *_) in path.items())
    corner.MAX_CAMERA = 362
    jump.MIN_CONTACT = 474 * 16
    jump.ADVANCE_LIMIT = 16_000_000
    relaxed, allowed = jump.relaxed({p.x16 for p, _ in start}, path, terrain, tiles)
    assert relaxed[CONTACT] == 7591
    limits = dict(advances=0, peak_layer=0)
    layers, hits, best, passing, stop = jump.exact(start, 6773, 11, path, terrain, tiles, limits, allowed)
    ranked = sorted(passing.values(), key=lambda a: (
        -a["x"], not 200 <= a["force"] <= 247, -a["force"], -a["speed"],
    ))
    selected = {}
    for candidate in ranked:
        assert candidate["camera"] == 362 and candidate["frame"] == CONTACT
        selected.setdefault((candidate["x"], candidate["force"]), candidate)
    return dict(
        controls=controls, ground_control=ground_control, force_trace=measured["trace_sha256"],
        verified_force_phases=len(roots), prepared_states=len(start), relaxed_contact_x=relaxed[CONTACT] / 16,
        layers=layers, hits=hits, best={frame: entry[1] for frame, entry in best.items()}, limit=stop,
        distinct_contact_states=len(selected), selected=list(selected.values())[:6], **limits,
    )


if __name__ == "__main__":
    print(json.dumps(screen(), indent=2, sort_keys=True))
