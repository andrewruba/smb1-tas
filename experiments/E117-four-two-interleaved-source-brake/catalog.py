#!/usr/bin/env python3
"""Verify and summarize the 4-2 pipe observations and full NES replays."""

from collections import Counter
import csv
from hashlib import file_digest
import json

from continuation import full_bytes, parent_bytes
from scout import HERE, OUT, WITNESS


def read(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def batch(name, episodes, advances):
    folder = OUT / name
    path = folder / "run.json"
    run = read(path)
    assert run["status"] == "complete"
    assert (run["counters"]["episodes"], run["counters"]["control_replays"],
            run["counters"]["emulated_frames"]) == (episodes, 1, advances)
    for output in ("trace.csv", "milestones.csv"):
        assert digest(folder / output) == run["outputs_sha256"][output]
    counts, parents = Counter(), {}
    for row in rows(folder / "milestones.csv"):
        name, frame = row["milestone_id"], int(row["frame"])
        if row["episode_id"] == "baseline":
            ram = bytes.fromhex(row["ram_hex"])
            parents[name] = dict(frame=frame, frame_counter=ram[9])
        else:
            counts[f"{name}/{frame}"] += 1
    return dict(manifest_sha256=digest(path), source=run["source"], hashes=run["hashes_sha256"],
                counters=run["counters"], changed_milestones=dict(sorted(counts.items())),
                parent_milestones=parents, outputs=run["outputs_sha256"])


def source_replay():
    folder = OUT / "fceux-source-001"
    path = folder / "validation.json"
    report = read(path)
    assert report["status"] == "complete" and digest(folder / "trace.csv") == report["trace_sha256"]
    manifest = read(OUT / "scout-001/run.json")
    retained = HERE / "candidates/earlier-source-pipe.fm2"
    assert digest(retained) == report["hashes"]["movie"] == manifest["candidate_sha256"][f"{WITNESS}.fm2"]
    pinned = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(folder / "trace.csv")}
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
              for row in rows(OUT / "scout-001/trace.csv") if row["episode_id"] == WITNESS}
    assert len(native) == 48 and all(len(ram) == 2048 and pinned[frame] == ram for frame, ram in native.items())
    fields = (0x0E, 0x750, 0x751, 0x71A, 0x71C, 0x6FF)
    frames = range(7162, 7210)
    assert all(tuple(pinned[f][addr] for addr in fields) == (3, 47, 0, 4, 192, 0) for f in frames)
    assert (pinned[7236][0x0E], pinned[7237][0x0E]) == (7, 8)
    return dict(validation_sha256=digest(path), hashes=report["hashes"],
                trace_sha256=report["trace_sha256"], overlapping_ram_frames=len(native),
                unchanged_descent_frames=len(frames))


def timing(name, film, latch, first_death=None):
    folder = OUT / f"fceux-{name}-001"
    path = folder / "measurement.json"
    report = read(path)
    assert report["status"] == "complete" and digest(folder / "trace.csv") == report["trace_sha256"]
    assert digest(film) == report["hashes"]["movie"]
    trace = {int(row["frame"]): row for row in rows(folder / "trace.csv")}
    for frame, state in ((7162, (3, 1, 3, 47)), (7237, (3, 1, 8, 47)),
                         (latch, (7, 0, 3, 48)), (7933, (7, 0, 8, 48))):
        assert tuple(int(trace[frame][f]) for f in ("world", "level", "engine", "area_pointer")) == state
        assert trace[frame]["entrance_page"] == "0"
    assert trace[latch - 1]["world"] == "3" and trace[7932]["engine"] == "7"
    result = dict(measurement_sha256=digest(path), hashes=report["hashes"],
                  trace_sha256=report["trace_sha256"], final_pipe=latch, eight_one_ready=7933,
                  y_8027=int(trace[8027]["y"]), first_death=first_death,
                  internal_axe=report["events"].get("axe_handler"),
                  displayed_axe=report["published_convention_frame"],
                  ending=report["events"].get("late_ending"))
    assert first_death == next((f for f in range(7933, 17868) if trace[f]["engine"] == "11"), None)
    if first_death:
        assert not report["full_completion"] and result["displayed_axe"] is None
    else:
        assert report["full_completion"] and (result["internal_axe"], result["displayed_axe"],
                                               result["ending"]) == (17867, 17868, 18757)
        result["axe_screenshot_sha256"] = {str(f): digest(folder / f"frame-{f}.png")
                                            for f in (17867, 17868, 17869)}
    return result


def main():
    inherited = OUT / "retimed-drop.fm2"
    drop = HERE / "candidates/earlier-world-eight-pipe.fm2"
    standard = HERE / "candidates/verified-standard-return.fm2"
    assert inherited.read_bytes() == parent_bytes("drop")
    assert drop.read_bytes() == full_bytes("drop") and standard.read_bytes() == full_bytes("standard")
    return dict(scout=batch("scout-001", 577, 83405), source_replay=source_replay(),
                standard_batch=batch("return-standard-001", 181, 54276),
                drop_batch=batch("return-drop-001", 181, 54276),
                inherited_replay=timing("finish", inherited, 7712, 8172),
                restored_drop_replay=timing("repaired", drop, 7712, 9105),
                verified_standard_replay=timing("standard", standard, 7713))


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
