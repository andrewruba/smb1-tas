#!/usr/bin/env python3
"""Check native histories and the independent replay of the leading later hold."""

import csv
import json

from late import END, OUT, ROOT, digest


MOVIE = ROOT / "experiments/E217-four-two-later-strip-takeoff/candidates/later-side-contact.fm2"
SELECTED = "prep1-a11-l1-n6-c3-t17"


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def position(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    camera = 256 * ram[0x71A] + ram[0x71C]
    assert ram[0x400] % 16 == 0
    return dict(frame=frame, x=x, y=ram[0xCE], camera=camera, separation=int(x) - camera,
                speed=ram[0x57], force=ram[0x705], state=ram[0x1D], timer=ram[0x785])


def batch(launch):
    folder = OUT / f"late-{launch}-001"
    trace, manifest = folder / "trace.csv", folder / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete"
    assert report["counters"]["episodes"] == 865 and report["counters"]["control_replays"] == 1
    assert report["outputs_sha256"][trace.name] == digest(trace)
    end, held, first_contact, last_contact, selected = {}, {}, {}, {}, {}
    for row in rows(trace):
        frame, name = int(row["frame"]), row["episode_id"]
        ram = bytes.fromhex(row["ram_hex"])
        if name == "baseline" or (ram[0x75F], ram[0x75C], ram[0x0E], ram[0xB5]) != (3, 1, 8, 1):
            continue
        if launch == 6926 and name == SELECTED:
            selected[frame] = ram
        if ram[0x785] == 16 and 6937 <= frame <= 6952:
            point = position(frame, ram)
            first_contact.setdefault(name, point)
            last_contact[name] = point
        if ram[0x785] == 1 and 6960 <= frame <= 6968:
            held[name] = position(frame, ram)
        if frame == END:
            end[name] = position(frame, ram)
    assert len(end) == 864

    def summary(name):
        return dict(episode=name, first_contact=first_contact.get(name), last_contact=last_contact.get(name),
                    held=held.get(name), bridge=end[name])

    strongest = max(held, key=lambda name: (held[name]["x"] - held[name]["camera"], held[name]["x"]))
    furthest = max(end, key=lambda name: (end[name]["separation"], end[name]["x"]))
    if launch == 6926:
        assert strongest == furthest == SELECTED
        assert report["candidate_sha256"][f"{SELECTED}.fm2"] == digest(MOVIE)
    data = dict(launch=launch, trace_sha256=digest(trace), manifest_sha256=digest(manifest),
                counters=report["counters"], held_histories=len(held),
                bridge_lead=summary(furthest), held_lead=summary(strongest),
                qualified=sum(p["separation"] >= 132 and p["x"] >= 911.625 for p in end.values()))
    return data, selected


def main():
    first, native = batch(6926)
    second, _ = batch(6927)
    assert first["qualified"] == second["qualified"] == 0
    folder = OUT / "fceux-later-contact-001"
    trace = folder / "trace.csv"
    report = json.loads((folder / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(MOVIE)
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert all(saved[frame] == state for frame, state in native.items())
    frames = (6939, 6940, 6942, 6950, 6961, 6965, 6966, END)
    recovery_path = OUT / "recovery.json"
    recovery = json.loads(recovery_path.read_text())
    bound = recovery["result"]
    assert bound["passing"] == 0
    assert bound["best"]["offset"] == bound["best_jump"]["offset"] == 131.1875
    print(json.dumps(dict(batches=[first, second], replay_hashes=report["hashes"],
                          replay_trace_sha256=report["trace_sha256"], matched_frames=len(native),
                          observations=[position(frame, saved[frame]) for frame in frames],
                          recovery=dict(sha256=digest(recovery_path),
                                        roots=recovery["distinct_poses"],
                                        matched_frames=recovery["pinned_updates_matched"],
                                        processed=bound["updates"], terminal=bound["terminal"],
                                        passing=bound["passing"], best_hold=bound["best"]["offset"])), indent=2))


if __name__ == "__main__":
    main()
