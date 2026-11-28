#!/usr/bin/env python3
"""Compare three-update NES water-turn hops on the measured 8-4 corridor."""

import argparse
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E223"
E221 = ROOT / "experiments/E221-eight-four-outbound-turn-recross/turn.py"
spec = importlib.util.spec_from_file_location("e221_outbound_turn", E221)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
hop, scout = earlier.hop, earlier.scout

FLOOR_AGES = (23, 26, 23)
PHYSICS = ((-4, 32, 112), (-4, 30, 96), (-5, 40, 144))
WEST, EAST = 3422 * 16, 3506 * 16 + 15
MAX_STEPS, MAX_STATES = 30_000_000, 1_000_000


def first_floor(speed, rising, falling):
    """Follow the fixed three-update A hold using the dry game's gravity order."""
    force = fraction = 0
    y = high = 128
    for age in range(32):
        gravity = rising if age < 3 and speed < 0 else falling
        carry, fraction = divmod(fraction + force, 256)
        y += speed + carry
        carry, force = divmod(force + gravity, 256)
        speed += carry
        if speed >= 4 and force >= 128:
            speed = 4
            force = 0
        high = min(high, y)
        if y >= 128:
            assert y <= 132 and speed >= 0
            return age, high
    raise ValueError("Three-update hop failed to reach the floor")


def check_geometry():
    source = ROOT / "local/experiments/E025/fresh-r000-001"
    data = json.loads((source / "validation.json").read_text())
    columns = source / "columns.csv"
    assert data["status"] == "complete"
    assert data["hashes"]["movie"] == scout.PARENT_HASH
    assert data["output_sha256"][columns.name] == scout.digest(columns)
    terrain = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
               for row in scout.read_rows(columns)
               if (row["visit"], row["world"], row["level"]) == ("16", "7", "3")}
    for column in range(214, 220):
        assert terrain[column] == bytes.fromhex("62000000000000006262626262")
    arcs = tuple(first_floor(*parameters) for parameters in PHYSICS)
    assert tuple(age for age, _ in arcs) == FLOOR_AGES
    assert all(48 <= high + 18 and 128 + 24 < 160 for _, high in arcs)
    hop.control()
    return arcs


def screen_group(jump, floor, band, active):
    start_count = len(active)
    transitions = terrain_rejections = 0
    peak = start_count
    for frame in range(jump, earlier.FLOOR_CHECK + 1):
        options = hop.AIR if frame <= floor else hop.GROUND
        relax = {speed: hop.remaining_motion(speed, frame) for speed in range(-40, 41)}
        following = {}
        for (x, movement), (camera, root, pads) in active.items():
            assert x // 16 - camera >= 80
            for raw, arguments in options:
                if transitions == MAX_STEPS:
                    raise ValueError(f"Transition limit in cache band {band} on update {frame}")
                moved = hop.advance(movement, arguments)
                pos = x + moved[0]
                transitions += 1
                if not WEST <= pos <= EAST:
                    terrain_rejections += 1
                    continue
                if pos + relax[moved[0]] > hop.MOUTH + hop.MARGIN:
                    continue
                new_camera = min(earlier.CAP, hop.scroll(camera, x, pos))
                key = pos, moved
                old = following.get(key)
                if old is None or old[0] < new_camera:
                    pressed = raw | (128 if frame < jump + 3 else 0)
                    following[key] = (new_camera, root, pads + bytes((pressed,)))
                    if len(following) > MAX_STATES:
                        raise ValueError(f"State limit in cache band {band} on update {frame}")
        active = following
        peak = max(peak, len(active))

    ranked = sorted((x + hop.remaining_motion(moved[0], earlier.FLOOR_CHECK), x, moved, root, pads)
                    for (x, moved), (camera, root, pads) in active.items() if camera == earlier.CAP)
    leaders = {}
    for projected, x, moved, root, pads in ranked:
        key = x, moved[0], moved[1], moved[3]
        leaders.setdefault(key, dict(bound_ticks=projected, x_ticks=x, raw_speed=moved[0],
                                     force=moved[1], facing=moved[3], root=root, pads=list(pads)))
        if len(leaders) == 8:
            break
    return dict(jump=jump, floor=floor, band=band, preparations=start_count,
                transitions=transitions, peak=peak, terrain_rejections=terrain_rejections,
                loaded=len(ranked), qualifying=sum(projected <= hop.MOUTH for projected, *_ in ranked),
                leaders=list(leaders.values()))


def screen(rows):
    staged = earlier.old.launch_poses(rows.items(), earlier.old.PREPARATIONS, FLOOR_AGES)
    groups = []
    for jump in (16503, 16504):
        for band, age in enumerate(FLOOR_AGES):
            ground_states = staged.get((jump, jump + age), {})
            active = {(x, moved): witness for (x, moved), witness in ground_states.items()
                      if int(moved[2] >= 16) + int(moved[2] >= 25) == band}
            assert all(WEST <= x <= EAST for x, _ in active)
            result = screen_group(jump, jump + age, band, active)
            groups.append(result)
            print({key: value for key, value in result.items() if key != "leaders"}, flush=True)
    return groups


def native_job(prefixes, groups):
    ranked = [(leader["bound_ticks"], arm["jump"], arm["band"], leader)
              for arm in groups for leader in arm["leaders"]]
    ranked.sort(key=lambda row: (*row[:3], row[3]["x_ticks"], row[3]["force"]))
    near = [row for row in ranked if row[0] <= hop.MOUTH + 32]
    if near:
        choices = near[:8]
    else:
        chosen_by_group = {}
        for row in ranked:
            chosen_by_group.setdefault(row[1:3], row)
        choices = list(chosen_by_group.values())

    trials, picks = [], []
    for index, (_, jump, band, leader) in enumerate(choices, 1):
        config, selected = earlier.replay_job(prefixes, {3: [{"jump": jump, "leaders": [leader]}]})
        assert len(config["trials"]) == 48 and len(selected) == 1
        for trial in config["trials"]:
            trials.append(dict(trial, id=f"p{index}-" + trial["id"].split("-", 1)[1]))
        picks.append(dict(selected[0], band=band, floor=jump + FLOOR_AGES[band]))
    job = scout.configuration({}, earlier.END, earlier.return_signals(),
                              ((earlier.START, earlier.START), (16512, 16520),
                               (16525, 16534), (16541, 16551)))
    job["trials"] = trials
    job["limits"]["max_episodes"] += len(trials)
    job["limits"]["max_emulated_frames"] += len(trials) * (earlier.END - scout.BRANCH)
    assert len(trials) <= 384 and job["limits"]["max_emulated_frames"] <= 149_163
    return job, picks


def write_json(path, data):
    with path.open("x") as stream:
        json.dump(data, stream, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "play"))
    stage = parser.parse_args().stage
    assert scout.digest(scout.PARENT) == scout.PARENT_HASH
    rows, witness = earlier.archived_roots()
    earlier.prerequisite(witness)
    arcs = check_geometry()
    prefixes = earlier.checked_prefixes(rows)
    if stage == "check":
        print(f"{len(prefixes)} original starts checked; source floor ages and minimum Y: {arcs}.")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    report = OUT / "screen.json"
    if stage == "screen":
        write_json(report, screen(rows))
        return
    job, picks = native_job(prefixes, json.loads(report.read_text()))
    if not picks:
        print("No camera-eligible return was selected.")
        return
    scout.validate_config(job, scout.h.read_movie(scout.PARENT)[3])
    job_path = OUT / "return.json"
    write_json(job_path, job)
    write_json(OUT / "selected.json", picks)
    subprocess.run([sys.executable, str(scout.HARNESS), "--movie", str(scout.PARENT),
                    "--config", str(job_path), "--out", str(OUT / "return-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
