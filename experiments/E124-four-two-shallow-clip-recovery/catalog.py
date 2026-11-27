#!/usr/bin/env python3
"""Verify the shallow clip evidence and the intermediate contact screen."""

from collections import Counter
import csv
from hashlib import file_digest
import json

import contact
import recover
from recover import HERE, OUT, ROOT


WITNESS = "X-NRR-h1"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    camera = 256 * ram[0x71A] + ram[0x71C]
    raw = ram[0x57]
    return dict(frame=frame, x=x, y=ram[0xCE], state=ram[0x1D], camera=camera,
                integer_separation=int(x) - camera, raw_speed=raw if raw < 128 else raw - 256,
                cached_speed=ram[0x700], force=ram[0x705], facing=ram[0x33], moving=ram[0x45],
                side_timer=ram[0x785], collision=ram[0x490])


def batch(folder, configuration):
    path = folder / "run.json"
    run = read(path)
    assert run["status"] == "complete" and run["config"] == configuration
    assert run["counters"]["episodes"] == len(configuration["trials"]) + 1
    assert run["counters"]["control_replays"] == 1
    assert all(digest(folder / filename) == run["outputs_sha256"][filename]
               for filename in ("trace.csv", "milestones.csv"))
    return dict(run_sha256=digest(path), counters=run["counters"], distinct_movies=run["distinct_movie_count"],
                outputs=run["outputs_sha256"]), run


def witnessed(folder, episode):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder / "trace.csv")
            if row["episode_id"] == episode}


def main():
    native = OUT / "agent-early-clip"
    arms, furthest = {}, []
    for seed in ("24", "80"):
        folder = native / f"body-force{seed}-001"
        data, run = batch(folder, recover.config())
        assert data["distinct_movies"] == 384
        assert run["hashes_sha256"]["movie"] == recover.SEED_HASHES[seed]
        best = witnessed(folder, WITNESS)
        points = [point(f, best[f]) for f in (6790, 6791, 6792, 6793, 6808, 6809, 6819)]
        assert points[-1]["integer_separation"] == 123
        arms[seed] = dict(**data, checkpoints=points, movie_sha256=run["candidate_sha256"][f"{WITNESS}.fm2"])
        furthest.extend(point(6819, bytes.fromhex(row["ram_hex"]))["x"] for row in rows(folder / "trace.csv")
                        if row["episode_id"] != "baseline" and int(row["frame"]) == 6819)
    maximum = max(furthest)
    assert maximum == 501.875

    selected = HERE / "candidates/shallow-exit.fm2"
    folder = OUT / "fceux-shallow-exit-001"
    validation = read(folder / "validation.json")
    toolchain = read(ROOT / "toolchain.json")
    assert validation["status"] == "complete" and digest(selected) == validation["hashes"]["movie"] == arms["24"]["movie_sha256"]
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert digest(folder / "trace.csv") == validation["trace_sha256"]
    replay = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder / "trace.csv")}
    overlap = witnessed(native / "body-force24-001", WITNESS)
    assert overlap and all(len(ram) == 2048 and replay[f] == ram for f, ram in overlap.items())

    folder = OUT / "contacts-001"
    contacts, _ = batch(folder, contact.config())
    landed = [dict(episode=r["episode_id"], **point(int(r["frame"]), bytes.fromhex(r["ram_hex"])))
              for r in rows(folder / "milestones.csv") if r["episode_id"] != "baseline"]
    by_hold = {hold: [r for r in landed if f"-h{hold}-" in r["episode"]] for hold in (8, 9, 10, 11)}
    assert [len(entries) for entries in by_hold.values()] == [6, 5, 3, 22]
    assert {r["collision"] for h in (8, 9, 10) for r in by_hold[h]} == {254}
    compact_contacts = {str(hold): dict(first_frame=min(r["frame"] for r in states),
                                       collision_counts=dict(Counter(r["collision"] for r in states)),
                                       rightmost=max(states, key=lambda r: r["x"]))
                        for hold, states in by_hold.items()}
    return dict(recovery=arms, verified_replay=dict(hashes=validation["hashes"], trace_sha256=validation["trace_sha256"],
                                                  native_overlap=len(overlap)),
                contacts=dict(**contacts, by_hold=compact_contacts), best_tested_x_6819=maximum,
                optimistic_x_6843=maximum + (6843 - 6819) * 2.5, need_x_6843=1336.625 - (7152 - 6843) * 2.5)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
