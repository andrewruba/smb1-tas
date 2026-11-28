#!/usr/bin/env python3
"""Check delayed NES walljump support using archived inputs and movement arithmetic."""

from collections import defaultdict
import json
from pathlib import Path
import sys

from scout import LOCAL, ROOT, digest


MODEL = ROOT / "experiments/E155-eight-four-wall-contact-model"
sys.path.insert(0, str(MODEL))
import screen as movement  # noqa: E402


SOURCES = (
    "E081/elevated-forward-001", "E081/elevated-reverse-001",
    "E102/support-checked-001", "E109/scout-001",
)
WAIT = (0, 1, 2, 3, 64, 65, 66, 67)


def on_wall(pose):
    return 2418 * 16 <= pose.x < 2425 * 16 and pose.y == 96 and pose.state == 0


def archived_roots():
    roots = defaultdict(dict)
    hashes = {}
    compared = 0
    for relative in SOURCES:
        folder = LOCAL / relative
        manifest, trace = folder / "run.json", folder / "trace.csv"
        assert digest(manifest) == movement.ARCHIVES[relative]
        report = json.loads(manifest.read_text())
        assert report["status"] == "complete" and digest(trace) == report["outputs_sha256"][trace.name]
        hashes[relative] = report["outputs_sha256"][trace.name]
        previous = {}
        for row in movement.rows(trace):
            frame, episode = int(row["frame"]), row["episode_id"]
            if not 16163 <= frame <= 16169:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if (ram[0xE], ram[0x6D], ram[0xB5]) != (8, 9, 1):
                continue
            pose = movement.observed(ram)
            before = previous.get(episode)
            if before and before[0] == frame - 1 and on_wall(before[1]):
                assert movement.step(before[1], ram[0x6FC]) == pose
                compared += 1
            previous[episode] = frame, pose
            if frame < 16164 or pose.previous_a or not on_wall(pose):
                continue
            roots[frame].setdefault(pose, (relative, episode))
            if frame == 16164:
                for mask in WAIT:
                    delayed = movement.step(pose, mask)
                    if on_wall(delayed):
                        roots[frame + 1].setdefault(delayed, (relative, f"{episode}-wait-{mask}"))
    return roots, hashes, compared


def main():
    pinned = movement.validate()
    roots, hashes, compared = archived_roots()
    # Keep even modeled Down poses three pixels before the mouth.
    movement.NEAR = 2433 * 16
    by_frame = {}
    for frame, representatives in sorted(roots.items()):
        movement.START = frame
        result = movement.screen(list(representatives.items()), vary_air=True)
        by_frame[str(frame)] = {key: result[key] for key in
                                ("distinct_starts", "transitions", "qualifying", "best")}
    evidence = dict(model_sha256=digest(MODEL / "screen.py"), archive_sha256=hashes,
                    pinned_model_updates=pinned, archived_support_updates=compared,
                    starts=sum(result["distinct_starts"] for result in by_frame.values()),
                    transitions=sum(result["transitions"] for result in by_frame.values()),
                    by_frame=by_frame)
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
