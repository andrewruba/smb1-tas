#!/usr/bin/env python3
"""Check the local stock NES 4-1 flag comparison and full timing replay."""

import json

from compare import END, LOCAL, OUT, ROOT, contact


HERE = ROOT / "experiments/E211-four-one-stock-flag-contact"
MOVIE = HERE / "candidates/farther-direct-grab.fm2"
DEFINITION = "9997242380c709dfb0e49805f3e1146ce15d85b0"
FIELDS = {"world": 0x075F, "level": 0x075C, "mode": 0x0770, "task": 0x0772,
          "engine": 0x000E, "area_type": 0x074E, "area_pointer": 0x0750,
          "entrance_page": 0x0751, "x_page": 0x006D, "x": 0x0086, "x_sub": 0x0400,
          "x_speed": 0x0057, "x_force": 0x0705, "y": 0x00CE,
          "camera_page": 0x071A, "camera_x": 0x071C}
digest = contact.physics.digest
rows = contact.physics.rows


def native(name):
    directory = OUT / f"{name}-001"
    report_path = directory / "run.json"
    report = json.loads(report_path.read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["source"] == {"commit": DEFINITION, "dirty": False}
    assert report["config"]["end_frame"] == END
    for item in ("trace.csv", "milestones.csv"):
        assert report["outputs_sha256"][item] == digest(directory / item)
    timings = {}
    for row in rows(directory / "milestones.csv"):
        timings.setdefault(row["episode_id"], {})[row["milestone_id"]] = int(row["frame"])
    result = dict(run_sha256=digest(report_path), counters=report["counters"], timings=timings)
    if name == "stock":
        assert report["candidate_sha256"]["model-01.fm2"] == digest(MOVIE)
        assert timings["model-01"] == {"first-flag": 5424, "castle": 5550, "timer": 5923, "next": 6584}
        assert all(values["next"] == 6584 for values in timings.values())
    return result


def fceux():
    directory = OUT / "fceux-farther-grab-001"
    measurement = directory / "measurement.json"
    report = json.loads(measurement.read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["hashes"]["movie"] == digest(MOVIE)
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["status"] == "complete" and report["full_completion"]
    assert report["events"]["axe_handler"] == 17867 and report["events"]["late_ending"] == 18757
    assert report["published_convention_frame"] == 17868 and report["underwater_ready_frame"] == 16719
    timing_trace = directory / "trace.csv"
    assert report["trace_sha256"] == digest(timing_trace)
    reference = ROOT / "experiments/E001-timing-calibration/evidence"
    images = {}
    for frame in (17867, 17868, 17869):
        name = f"frame-{frame}.png"
        images[name] = digest(directory / name)
        assert images[name] == digest(reference / name)
    frames = {int(row["frame"]): row for row in rows(timing_trace)}
    overlaps = 0
    for filename in ("trace.csv", "milestones.csv"):
        for row in rows(OUT / "stock-001" / filename):
            if row["episode_id"] != "model-01":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            pinned = frames[int(row["frame"])]
            for field, address in FIELDS.items():
                assert int(pinned[field]) == ram[address], (row["frame"], field)
            overlaps += 1
    assert (int(frames[5424]["x"]), int(frames[5424]["x_sub"])) == (9, 80)
    return dict(measurement_sha256=digest(measurement), trace_sha256=digest(timing_trace),
                movie_sha256=digest(MOVIE), compared_values=overlaps * len(FIELDS),
                calibrated_images=images, displayed_axe=17868, later_ending=18757)


def main():
    model_path = OUT / "model.json"
    model = json.loads(model_path.read_text())
    assert model["checked"] == {"stock": 7, "brick": 10}
    arms = {}
    for name, arm in model["arms"].items():
        assert arm["complete"]
        arms[name] = dict(advances=arm["layers"][-1]["advances"],
                          distinct_contacts=len(arm["direct_contacts"]))
    result = dict(definition=DEFINITION, model_sha256=digest(model_path), arms=arms,
                  native={name: native(name) for name in arms}, fceux=fceux())
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
