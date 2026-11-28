#!/usr/bin/env python3
"""Check movement from the verified later 4-2 brick contacts."""

import json
import sys

from catalog import OUT, ROOT, SELECTED, digest, rows

sys.path.insert(0, str(ROOT / "experiments/E214-four-two-held-camera-hop"))
import hold


LAST_CONTACTS = (6950, 6951)


def check():
    path = OUT / "fceux-later-contact-001/trace.csv"
    validation = json.loads(path.with_name("validation.json").read_text())
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(path)
    ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)}
    ground = hold.ground_after(LAST_CONTACTS[0])
    for frame in range(LAST_CONTACTS[0] + 1, 6966):
        before, after = ram[frame - 1], ram[frame]
        state = hold.contact.physics.extract(before), hold.camera(before), before[0x785]
        observed = hold.contact.physics.extract(after), hold.camera(after), after[0x785]
        assert hold.advance(state, after[0x6FC], frame == ground) == observed, (SELECTED, frame)
    return 15


def starting_poses(launch):
    folder = OUT / f"late-{launch}-001"
    path = folder / "trace.csv"
    manifest = json.loads(path.with_name("run.json").read_text())
    assert manifest["status"] == "complete" and manifest["counters"]["control_replays"] == 1
    assert manifest["outputs_sha256"][path.name] == digest(path)
    candidates, renewed = {}, set()
    for row in rows(path):
        frame, name = int(row["frame"]), row["episode_id"]
        if frame not in (6950, 6951, 6952) or name == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if ram[0x785] != 16:
            continue
        if name in candidates:
            renewed.add(name)
        if frame in LAST_CONTACTS and (ram[0xCE], ram[0x9F], ram[0x1D], ram[0x416], ram[0x433], ram[0x490]) == (
            134, 4, 1, 216, 0, 253
        ):
            assert (ram[0x0E], ram[0xB5], ram[0x704], ram[0x723]) == (8, 1, 0, 0)
            pose, camera = hold.contact.physics.extract(ram), hold.camera(ram)
            if pose.x16 + hold.optimistic(pose.speed, 15) >= 16 * (camera + 131):
                candidates[name] = frame, (pose, camera, 16)
    result = {}
    for name in sorted(candidates.keys() - renewed):
        movie = folder / "candidates" / f"{name}.fm2"
        assert digest(movie) == manifest["candidate_sha256"][movie.name]
        result.setdefault(candidates[name], movie)
    return result, len(candidates.keys() - renewed)


def main():
    matched = check()
    roots, counts = {}, {}
    for launch in (6926, 6927):
        poses, counts[launch] = starting_poses(launch)
        roots.update(poses)
    assert roots
    hold.END = max(frame for frame, _ in roots) + 16
    report = hold.screen(roots)
    print(json.dumps(dict(pinned_updates_matched=matched, archived_rows=counts,
                          distinct_poses=len(roots), result=report), indent=2))


if __name__ == "__main__":
    main()
