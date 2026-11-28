#!/usr/bin/env python3
"""Check flat-floor continuation until the second-strip camera hold ends."""

from hashlib import file_digest
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E154"
sys.path.insert(0, str(ROOT / "experiments/E147-four-two-held-camera-recovery"))
from recover import BUTTONS, advance, physics, rows, state  # noqa: E402


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def on_floor(ram):
    return (ram[0xE], ram[0x1D], ram[0xCE], ram[0x490], ram[0x723]) == (8, 0, 176, 255, 0)


def validate():
    checked = 0
    for name in ("inward", "early"):
        folder = OUT / f"fceux-{name}-001"
        path = folder / "trace.csv"
        report = json.loads((folder / "validation.json").read_text())
        assert report["status"] == "complete" and report["trace_sha256"] == digest(path)
        previous = bytes(2048)
        for row in rows(path):
            ram = bytes.fromhex(row["ram_hex"])
            if on_floor(previous) and on_floor(ram) and previous[0x785] > 0:
                arguments = physics.input_class(ram[0x6FC], True, True)
                assert advance(state(previous), arguments) == state(ram), row["frame"]
                checked += 1
            previous = ram
    return checked


def screen():
    checked = validate()
    starts = {}
    for label in ("entry", "early"):
        folder = OUT / f"{label}-001"
        path = folder / "milestones.csv"
        report = json.loads((folder / "run.json").read_text())
        assert report["status"] == "complete" and report["outputs_sha256"][path.name] == digest(path)
        for row in rows(path):
            if row["episode_id"] == "baseline" or row["milestone_id"] != "lower-ground":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if on_floor(ram) and ram[0x785] > 0:
                starts.setdefault((int(row["frame"]), state(ram)), (label, row["episode_id"]))

    held = {}
    transitions = 0
    for (start_frame, start), source in starts.items():
        frontier = {start: ()}
        for frame in range(start_frame + 1, start_frame + start[-1]):
            following = {}
            for old, pads in frontier.items():
                for raw, arguments in BUTTONS:
                    after = advance(old, arguments)
                    assert 835 * 16 <= after[0] < 910 * 16
                    following.setdefault(after, pads + (raw,))
                    transitions += 1
            frontier = following
        for final, pads in frontier.items():
            assert final[-1] == 1
            held.setdefault((start_frame + start[-1] - 1, final), (*source, pads))

    result = max(held, key=lambda item: (item[1][0] - 16 * item[1][2], item[1][0]))
    frame, (x, motion, camera, _) = result
    label, episode, pads = held[result]
    return dict(matching_pinned_updates=checked, distinct_floor_starts=len(starts), transitions=transitions,
                last_hold_states=len(held), qualifying=sum(pos // 16 - camera >= 132
                                                          for _, (pos, _, camera, _) in held),
                best=dict(batch=label, episode=episode, frame=frame, x=x / 16, camera=camera,
                          speed=motion[0], pads=[physics.mask(mask) for mask in pads]))


if __name__ == "__main__":
    print(json.dumps(screen(), indent=2))
