#!/usr/bin/env python3
"""Check the opening and early raised-floor results for stock NES 4-2."""

from collections import Counter
import csv
import json

import scout
import terrain
from scout import HERE, MOVIE, OUT, ROOT, file_digest


WITNESS = "release7274-early2-through7326-neutral"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def batch(label, config):
    folder = OUT / f"{label}-001"
    manifest = folder / "run.json"
    run = read(manifest)
    assert run["status"] == "complete" and run["config"] == config
    assert run["counters"]["episodes"] == len(config["trials"]) + 1 and run["counters"]["control_replays"] == 1
    assert all(digest(folder / name) == run["outputs_sha256"][name] for name in ("trace.csv", "milestones.csv"))
    milestones = list(rows(folder / "milestones.csv"))
    changed = Counter(f'{row["milestone_id"]}/{row["frame"]}' for row in milestones if row["episode_id"] != "baseline")
    return dict(manifest_sha256=digest(manifest), changed_milestones=dict(sorted(changed.items())),
                counters=run["counters"], outputs=run["outputs_sha256"]), milestones


def sample(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    return dict(frame=frame, x=x, y=ram[0xCE], speed=ram[0x57], force=ram[0x705], player_state=ram[0x1D],
                world=ram[0x75F] + 1, engine=ram[0x0E], task=ram[0x772], area_pointer=ram[0x750],
                camera=256 * ram[0x71A] + ram[0x71C])


def main():
    opening, first = batch("scout", scout.config())
    assert opening["changed_milestones"] == {"settled-floor/7300": 100}
    changed_positions = [sample(int(r["frame"]), bytes.fromhex(r["ram_hex"]))["x"] for r in first
                         if r["episode_id"] != "baseline"]
    assert max(changed_positions) == 96.875
    pads = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    continuation, later = batch("terrain", terrain.config(pads))
    names = {"world-eight-latch", "eight-one-ready"}
    assert [(row["episode_id"], row["milestone_id"], int(row["frame"])) for row in later
            if row["episode_id"] != "baseline" and row["milestone_id"] in names] == [
        (WITNESS, "world-eight-latch", 7711), (WITNESS, "eight-one-ready", 7933)]

    movie = HERE / "candidates/earlier-high-floor.fm2"
    folder = OUT / "fceux-earlier-high-floor-001"
    verify = read(folder / "validation.json")
    toolchain = read(ROOT / "toolchain.json")
    assert verify["status"] == "complete" and digest(movie) == verify["hashes"]["movie"]
    assert verify["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert verify["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert digest(folder / "trace.csv") == verify["trace_sha256"]
    states = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(folder / "trace.csv")}
    overlap = [r for r in rows(OUT / "terrain-001/trace.csv") if r["episode_id"] == WITNESS]
    assert overlap and all(states[int(r["frame"])] == bytes.fromhex(r["ram_hex"]) for r in overlap)
    assert next(f for f in range(7312, 7327) if states[f][0x1D] == 0 and states[f][0xCE] == 112) == 7316
    assert next(f for f, ram in states.items() if ram[0x75F] == 7 and ram[0x0E] == 3) == 7711
    assert next(f for f, ram in states.items() if ram[0x75F] == 7 and ram[0x0E] == 8) == 7933
    return dict(opening=opening, earlier_terrain=continuation, replay=dict(hashes=verify["hashes"],
                trace_sha256=verify["trace_sha256"], native_overlap=len(overlap),
                checkpoints=[sample(f, states[f]) for f in (7298, 7316, 7596, 7711, 7933)]))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
