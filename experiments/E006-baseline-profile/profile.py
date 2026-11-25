#!/usr/bin/env python3
"""Profile the measured R000 trace; no emulator, input edits, or search."""
import argparse
import csv
import hashlib
import json
import subprocess
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
END = 17868


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def x256(row):
    return (row["x_page"] * 256 + row["x"]) * 256 + row["x_sub"]


def camera(row):
    return row["camera_page"] * 256 + row["camera_x"]


def active(row):
    return (row["mode"], row["task"], row["engine"]) == (1, 3, 8)


def category(row):
    if active(row):
        return "normal_engine_after_frame"
    if row["mode"] == 0:
        return "title_or_startup"
    if row["mode"] == 1:
        return "area_setup" if row["task"] != 3 else "scripted_game_engine"
    if row["mode"] == 2:
        return "victory"
    return "other"


def write_csv(path, rows):
    if not rows:
        return
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def contiguous_runs(items, predicate):
    runs = []
    for item in items:
        if predicate(item):
            if not runs or runs[-1][-1]["frame"] + 1 != item["frame"]:
                runs.append([])
            runs[-1].append(item)
    return runs


def profile(trace_path, measurement_path, out):
    measurement = json.loads(measurement_path.read_text())
    if sha(trace_path) != measurement["trace_sha256"] or measurement["hashes"]["movie"] != BASELINE:
        raise ValueError("Trace must match a measured, unchanged R000 movie")
    if measurement.get("published_convention_frame") != END or not measurement.get("full_completion"):
        raise ValueError("Expected the calibrated, completing R000 baseline")
    with trace_path.open() as stream:
        rows = [{k: int(v) for k, v in row.items()} for row in csv.DictReader(stream)]
    rows = [r for r in rows if 1 <= r["frame"] <= END]
    assert [r["frame"] for r in rows] == list(range(1, END + 1))
    segments = []
    for row in rows:
        if active(row):
            if (not segments or segments[-1][-1]["frame"] + 1 != row["frame"]
                    or any(segments[-1][-1][k] != row[k] for k in ("world", "level", "area_type"))):
                segments.append([])
            segments[-1].append(row)
    summaries, pixels, windows, relocations, phases = [], [], [], [], []
    phase_keys = ("world", "level", "mode", "task", "engine", "area_type")
    for row in rows:
        key = tuple(row[k] for k in phase_keys)
        if not phases or key != tuple(phases[-1][k] for k in phase_keys):
            phases.append(dict(start_frame=row["frame"], end_frame=row["frame"],
                               samples=0, **{k: row[k] for k in phase_keys}))
        phases[-1]["end_frame"] = row["frame"]
        phases[-1]["samples"] += 1
    for number, segment in enumerate(segments, 1):
        name = f"S{number:02d}"
        level = f"{segment[0]['world'] + 1}-{segment[0]['level'] + 1}"
        cap = 384 if segment[0]["area_type"] == 0 else 640
        steps = []
        for a, b in zip(segment, segment[1:]):
            dx = x256(b) - x256(a)
            if abs(dx) > 8 * 256:
                relocations.append(dict(segment=name, level=level, frame=b["frame"],
                                        x_before_256px=x256(a), x_after_256px=x256(b),
                                        delta_256px=dx, camera_delta_px=camera(b)-camera(a)))
                continue
            steps.append(dict(frame=b["frame"], dx=dx, before=a, after=b))
        bins = defaultdict(list)
        for r in segment:
            bins[x256(r) // 256].append(r)
        for pixel, samples in bins.items():
            visits, longest, length, previous = 0, 0, 0, -2
            for r in samples:
                length = length + 1 if r["frame"] == previous + 1 else 1
                visits += r["frame"] != previous + 1
                longest = max(longest, length)
                previous = r["frame"]
            pixels.append(dict(segment=name, level=level, world_x_pixel=pixel,
                               samples=len(samples), visits=visits, longest_consecutive_samples=longest,
                               first_frame=samples[0]["frame"], last_frame=samples[-1]["frame"],
                               min_y=min(r["y"] for r in samples), max_y=max(r["y"] for r in samples),
                               zero_speed_samples=sum(r["x_speed"] == 0 for r in samples)))
        for kind, predicate in [("zero_stored_speed", lambda r: r["x_speed"] == 0)]:
            for run in contiguous_runs(segment, predicate):
                if len(run) >= 2:
                    windows.append(dict(segment=name, level=level, kind=kind,
                                        start_frame=run[0]["frame"], end_frame=run[-1]["frame"],
                                        samples=len(run), start_x_256px=x256(run[0]), end_x_256px=x256(run[-1]),
                                        camera_delta_px=camera(run[-1])-camera(run[0])))
        for kind, predicate, minimum in [("submax_position_step", lambda s: abs(s["dx"]) < cap, 4),
                                          ("reverse_position_step", lambda s: s["dx"] < 0, 2),
                                          ("unchanged_position_step", lambda s: s["dx"] == 0, 2)]:
            for run in contiguous_runs(steps, predicate):
                if len(run) >= minimum:
                    first, last = run[0]["before"], run[-1]["after"]
                    windows.append(dict(segment=name, level=level, kind=kind,
                                        start_frame=run[0]["frame"], end_frame=run[-1]["frame"],
                                        samples=len(run), start_x_256px=x256(first), end_x_256px=x256(last),
                                        camera_delta_px=camera(last)-camera(first)))
        speeds = [r["x_speed"] if r["x_speed"] < 128 else r["x_speed"]-256 for r in segment]
        summaries.append(dict(segment=name, level=level, area_type=segment[0]["area_type"],
                              start_frame=segment[0]["frame"], end_frame=segment[-1]["frame"],
                              after_frame_samples=len(segment), movement_steps=len(steps),
                              zero_speed_samples=sum(v == 0 for v in speeds),
                              unchanged_position_steps=sum(s["dx"] == 0 for s in steps),
                              reverse_steps=sum(s["dx"] < 0 for s in steps),
                              reverse_distance_256px=-sum(min(s["dx"], 0) for s in steps),
                              submax_position_steps=sum(abs(s["dx"]) < cap for s in steps),
                              forward_distance_256px=sum(max(s["dx"], 0) for s in steps),
                              relocations=sum(r["segment"] == name for r in relocations),
                              max_pixel_samples=max(len(v) for v in bins.values()),
                              start_x_256px=x256(segment[0]), end_x_256px=x256(segment[-1]),
                              start_camera_px=camera(segment[0]), end_camera_px=camera(segment[-1])))
    pixels.sort(key=lambda r: (-r["samples"], -r["longest_consecutive_samples"], r["first_frame"]))
    windows.sort(key=lambda r: (-r["samples"], r["start_frame"]))
    assert sum(s["after_frame_samples"] for s in summaries) == sum(p["samples"] for p in pixels)
    assert sum(p["samples"] for p in phases) == END
    assert sum(s["movement_steps"] for s in summaries) + len(segments) + len(relocations) == sum(active(r) for r in rows)
    out.mkdir(parents=True, exist_ok=False)
    for filename, data in [("segments.csv", summaries), ("pixels.csv", pixels), ("hotspots.csv", pixels[:100]),
                            ("windows.csv", windows), ("relocations.csv", relocations), ("phases.csv", phases)]:
        write_csv(out / filename, data)
    head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], text=True).strip()
    dirty = bool(subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain"], text=True))
    result = dict(status="complete", source={"commit": head, "dirty": dirty},
                  trace_sha256=sha(trace_path), measurement_sha256=sha(measurement_path),
                  profile_script_sha256=sha(Path(__file__)), end_frame=END,
                  categories=dict(Counter(category(r) for r in rows)),
                  control_segments=len(segments), pixel_bins=len(pixels),
                  coordinate_discontinuities=len(relocations),
                  full_run_frames_saved=None,
                  interpretation="Descriptive after-frame metrics, not recoverable frames or an optimality proof.")
    result["outputs_sha256"] = {f.name: sha(f) for f in out.glob("*.csv")}
    (out / "profile.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    base = ROOT / "local/experiments/E001/calibration-001/baseline-a"
    parser.add_argument("--trace", type=Path, default=base / "trace.csv")
    parser.add_argument("--measurement", type=Path, default=base / "measurement.json")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    profile(args.trace, args.measurement, args.out)
