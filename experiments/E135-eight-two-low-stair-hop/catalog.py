#!/usr/bin/env python3
"""Check the low-stair hop and its setup in the stock NES 8-2 replay."""

import csv
import json

import return_ledge
import scout
from scout import HERE, OUT, ROOT, digest


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def batch(label, expected):
    folder = OUT / f"{label}-001"
    manifest = folder / "run.json"
    report = read(manifest)
    assert report["status"] == "complete" and report["config"] == expected
    assert report["counters"]["episodes"] == len(expected["trials"]) + 1
    assert report["counters"]["control_replays"] == 1
    for name in ("trace.csv", "milestones.csv"):
        assert digest(folder / name) == report["outputs_sha256"][name]
    events = [(r["episode_id"], r["milestone_id"], int(r["frame"]), bytes.fromhex(r["ram_hex"]))
              for r in rows(folder / "milestones.csv")]
    compact = dict(manifest_sha256=digest(manifest), counters=report["counters"],
                   trace_sha256=report["outputs_sha256"]["trace.csv"])
    return folder, report, compact, events


def features(ram):
    speed = ram[0x57] if ram[0x57] < 128 else ram[0x57] - 256
    return dict(x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256, y=ram[0xCE], y_page=ram[0xB5],
                state=ram[0x1D], raw_speed=speed, cache=ram[0x700], force=ram[0x705],
                facing=ram[0x33], moving=ram[0x45], collision=ram[0x490])


def prep(label, facing=False):
    folder, _, compact, events = batch(label, return_ledge.config(facing))
    compact["landings"] = [dict(episode=e, name=m, frame=f, **features(b))
                           for e, m, f, b in events if e != "baseline"]
    if facing:
        checked = set()
        for line in rows(folder / "trace.csv"):
            if line["episode_id"] == "baseline" or int(line["frame"]) not in (12247, 12273, 12274):
                continue
            shot = bytes.fromhex(line["ram_hex"])
            expected = {12247: (3158.9375, 176, 0), 12273: (3223.9375, 100, 252),
                        12274: (3226.4375, 96, 252)}
            frame = int(line["frame"])
            sample = features(shot)
            assert (sample["x"], sample["y"], shot[0x9F]) == expected[frame]
            assert (sample["raw_speed"], sample["force"], sample["facing"]) == (40, 32, 2)
            checked.add((line["episode_id"], frame))
        assert len(checked) == 756 * 3
        compact["confirmed_rebound_histories"] = len(checked) // 3
    return compact


def main():
    folder, report, compact, events = batch("scout", scout.config())
    assert all(m == "first-ledge" and f == 12317 for _, m, f, _ in events)
    compact["changed_first_supports"] = len(events) - 1
    proofs = {}
    traces = {}
    for row in rows(folder / "trace.csv"):
        if row["episode_id"] in ("stock-RLN", "N12317-RLR"):
            traces.setdefault(row["episode_id"], {})[int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    blocked = features(traces["N12317-RLR"][12317])
    assert (blocked["x"], blocked["y"], blocked["state"], blocked["force"]) == (3262, 192, 2, 224)
    compact["foot_past_old_ledge"] = blocked
    witness = "stock-RLN"
    target = HERE / "candidates/shallow-first-hop.fm2"
    directory = OUT / "fceux-hop-001"
    verify = read(directory / "validation.json")
    runtime = read(ROOT / "toolchain.json")
    assert verify["status"] == "complete"
    assert digest(target) == verify["hashes"]["movie"] == report["candidate_sha256"][witness + ".fm2"]
    assert verify["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert verify["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert verify["trace_sha256"] == digest(directory / "trace.csv")
    pinned = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(directory / "trace.csv")}
    in_scope = traces[witness]
    assert len(in_scope) == 11 and all(pinned[f] == b for f, b in in_scope.items())
    for frame in (12317, 12318, 12339, 12341, 12344):
        proofs[frame] = features(pinned[frame])
    return dict(parent_movie_sha256=scout.MOVIE_SHA, scout=compact,
                braking=prep("early-brake"), earlier_facing=prep("early-facing", True),
                replay=dict(hashes=verify["hashes"], trace_sha256=verify["trace_sha256"],
                            matched_full_ram_observations=len(in_scope), checkpoints=proofs))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
