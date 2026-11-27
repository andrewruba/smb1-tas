#!/usr/bin/env python3
"""Verify the 1-1 opening and first bonus-pipe evidence."""
import csv
import json

from beam import HERE, OUT, ROOT, digest


FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772,
    "engine": 0x0e, "area_type": 0x74e, "area_pointer": 0x750,
    "entrance_page": 0x751, "x_page": 0x6d, "x": 0x86, "x_sub": 0x400,
    "y": 0xce, "y_speed": 0x9f, "x_speed": 0x57, "x_force": 0x705,
    "x_absolute": 0x700, "facing": 0x33, "moving": 0x45,
    "state": 0x1d, "saved_pad": 0x6fc, "lr": 0x0c, "ud": 0x0b,
}


def rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def trace(name):
    path = OUT / name
    report = json.loads((path / "validation.json").read_text())
    assert report["status"] == "complete"
    assert digest(path / "trace.csv") == report["trace_sha256"]
    return {int(r["frame"]): {k: int(v) for k, v in r.items()}
            for r in rows(path / "trace.csv")}, report


def pose(row):
    x = row["x_page"] * 256 + row["x"] + row["x_sub"] / 256
    return dict(x=x, y=row["y"], speed=row["x_speed"], force=row["x_force"],
                state=row["state"], down=row["ud"], engine=row["engine"])


def opening():
    path = OUT / "beam-001"
    run = json.loads((path / "run.json").read_text())
    assert run["status"] == "complete" and run["expansions"] == 340928
    for name, expected in run["csv_sha256"].items():
        assert digest(path / name) == expected
    layers = rows(path / "layers.csv")
    assert [int(row["frame"]) for row in layers] == list(range(197, 241))
    assert all(row["baseline_protected"] == "1" for row in layers)
    positives = {int(row["frame"]): float(row["best_generated_delta"])
                 for row in layers if float(row["best_generated_delta"]) > 0}
    assert positives == {220: 0.0625, 221: 0.125, 222: 0.125, 223: 0.0625}
    assert run["baseline_x"] == run["best_x"] == 108.0625

    played, report = trace("fceux-peak-001")
    name = "layer_x-221-1.fm2"
    assert report["hashes"]["movie"] == run["movie_sha256"][name]
    peak = next(row for row in rows(path / "paths.csv") if row["kind"] == "layer_x" and row["frame"] == "221")
    assert pose(played[221])["x"] == float(peak["x"]) == 63.0625
    assert played[221]["x_speed"] == int(peak["signed_speed"]) == 28
    return dict(source_commit=run["source"]["commit"], searches=run["expansions"],
                advance_ceiling=360448, hashes=run["hashes"], csv_sha256=run["csv_sha256"],
                positive_x_leads=positives, final_x=run["best_x"],
                replay=dict(trial=name, masks_hex=peak["masks_hex"], hashes=report["hashes"],
                            trace_sha256=report["trace_sha256"],
                            checkpoints={f: pose(played[f]) for f in (221, 228, 240)}))


def pipe():
    path = OUT / "pipe-001"
    run = json.loads((path / "run.json").read_text())
    assert run["status"] == "complete" and run["distinct_movie_count"] == 12
    assert run["counters"]["control_replays"] == 1
    for name in ("milestones.csv", "trace.csv"):
        assert digest(path / name) == run["outputs_sha256"][name]
    events = rows(path / "milestones.csv")
    assert len(events) == 24
    ready = [r for r in events if r["milestone_id"] == "bonus_ready"]
    assert {r["frame"] for r in ready} == {"655"} and len(ready) == 12
    assert len({r["ram_sha256"] for r in ready}) == 1
    assert {r["frame"] for r in events if r["milestone_id"] == "pipe_entry"} == {"564"}

    native = rows(path / "trace.csv")
    selections = {"force": "force-both", "air": "air-h19-right-down"}
    reports = {}
    for replay, trial in selections.items():
        played, report = trace(f"fceux-{replay}-001")
        assert report["hashes"]["movie"] == run["candidate_sha256"][f"{trial}.fm2"]
        compared = 0
        for row in native:
            if row["episode_id"] != trial:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            frame = int(row["frame"])
            assert all(played[frame][name] == ram[address] for name, address in FIELDS.items()), frame
            compared += len(FIELDS)
        assert compared == 13 * len(FIELDS)
        assert pose(played[563]) == dict(x=915.5625, y=112, speed=40,
                                        force=16 if replay == "force" else 164,
                                        state=0, down=4, engine=8)
        assert played[562]["state"] == (0 if replay == "force" else 1)
        assert played[564]["engine"] == 3
        assert played[655]["engine"] == 8 and played[655]["area_pointer"] == 165
        reports[replay] = dict(hashes=report["hashes"], trace_sha256=report["trace_sha256"],
                               compared_fields=compared,
                               checkpoints={f: pose(played[f]) for f in (558, 562, 563, 564, 655)})
    return dict(source_commit=run["source"]["commit"], hashes=run["hashes_sha256"],
                counters=run["counters"], bonus_ready_ram_sha256=ready[0]["ram_sha256"],
                replays=reports)


def finish():
    path = OUT / "fceux-air-finish-002"
    report = json.loads((path / "measurement.json").read_text())
    movie = HERE / "candidates/airborne-down.fm2"
    assert report["status"] == "complete"
    assert digest(movie) == report["hashes"]["movie"]
    assert digest(path / "trace.csv") == report["trace_sha256"]
    one_two = next(int(row["frame"]) for row in rows(path / "trace.csv")
                   if all(row[key] == value for key, value in {
                       "world": "0", "level": "1", "mode": "1", "task": "3",
                       "engine": "8", "area_type": "2", "x_page": "0",
                   }.items()))
    assert one_two == 2486
    captions = ("frame-17867.png", "frame-17868.png", "frame-17869.png")
    proofs = {}
    for name in captions:
        current = digest(path / name)
        assert current == digest(ROOT / "experiments/E001-timing-calibration/evidence" / name)
        proofs[name] = current
    assert report["events"]["axe_handler"] == report["events"]["victory_transition"] == 17867
    assert report["published_convention_frame"] == 17868 and report["full_completion"]
    assert report["events"]["late_ending"] == 18757
    return dict(hashes=report["hashes"], events=report["events"], playable_one_two=one_two,
                displayed_finish=report["published_convention_frame"], image_hashes=proofs)


if __name__ == "__main__":
    print(json.dumps(dict(opening=opening(), pipe=pipe(), full_replay=finish()), indent=2))
