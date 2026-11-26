#!/usr/bin/env python3
"""Audit E023 recovery beams and unchanged native reobservations.

No emulator is run. Default mode verifies the retained compact evidence.
--write creates absent evidence once; --inspect audits without saving evidence.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / "local/experiments/E023"
ACTIONS = ["........", "R.......", "R.....B.", "R......A", "R.....BA",
           ".L......", ".L....B.", ".L.....A", ".L....BA", ".......A",
           "......B.", "RL......", "RL....B.", "RL.....A", "RL....BA", "...U...."]
SEEDS = {
    "fast": (7629, "1d7674a4eb0302401b74f553d31e7cab3a1178fd08717a56a757e1fd9d44e07a", 1054.5, 965),
    "slow": (7642, "5a19c27cc8c4e3ae669dcc70337a75dcecd88f01662a7c1afc9fca54775dd96d", 1044.5625, 960),
}
RAM_FIELDS = {"world": 0x75f, "level": 0x75c, "area_type": 0x74e,
              "mode": 0x770, "task": 0x772, "engine": 0xe, "state": 0x1d,
              "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "y": 0xce,
              "y_high": 0xb5, "speed": 0x57, "y_speed": 0x9f,
              "facing": 0x33, "camera_page": 0x71a, "camera_x": 0x71c,
              "player_scroll": 0x6ff, "pos_for_scroll": 0x755,
              "enemy_id3": 0x19, "enemy_flag3": 0x12, "enemy_y3": 0xd2,
              "platform_collision3": 0x3a5}


def sha(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def read_csv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def csv_bytes(rows):
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return output.getvalue().encode()


def harness():
    spec = importlib.util.spec_from_file_location("e023_harness", ROOT / "scripts/try_inputs.py")
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def ram(path):
    data = bytes.fromhex(path.read_text().strip())
    assert len(data) == 2048
    return data


def ram_state(data):
    return {name: data[address] for name, address in RAM_FIELDS.items()}


def x(row):
    return row["x_page"] * 256 + row["x"]


def camera(row):
    return row["camera_page"] * 256 + row["camera_x"]


def same(row):
    return tuple(row[key] for key in ("world", "level", "area_type", "mode", "task", "engine", "y_high")) == (3, 1, 2, 1, 3, 8, 1)


def audit_beam(out, h, previous=None):
    manifest = json.loads((out / "search.json").read_text())
    config = json.loads((out / "config.json").read_text())
    result = json.loads((out / "result.json").read_text())
    assert manifest["status"] == "complete", out
    assert manifest["config"] == config and manifest["result"] == result
    assert config["action_buttons"] == ACTIONS
    assert config["actions"] == [h.button_mask(value) for value in ACTIONS]
    assert (config["layers"], config["chunk"], config["width"], config["per_bucket"],
            config["max_expansions"]) == (192, 2, 96, 2, 294912)
    assert (config["world"], config["level"], config["area_type"]) == (3, 1, 2)
    assert config["last"] == config["branch"] + 384
    assert result["expanded"] <= config["max_expansions"]
    assert manifest["automatic_controls"] == result["automatic_controls"] == 2
    assert manifest["expansions_are_not_grid_trials"] is True
    assert result["restoration_control_passed"] is True
    assert (out / "complete.txt").read_text() == "ok\n"
    kind = "cycle" if previous else "search"
    parent = Path(manifest["movie"])
    paths = dict(movie=parent, rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                 runner=ROOT / "external/nesl/build/nesl", worker=HERE / (kind + ".lua"),
                 driver=HERE / (kind + ".py"), config=out / "config.json", job=out / "job.lua")
    for key, path in paths.items():
        assert sha(path) == manifest["hashes"][key], (out.name, key)
    assert manifest["hashes"]["rom"] == h.ROM_SHA256
    for filename, expected in manifest["outputs_sha256"].items():
        assert sha(out / filename) == expected, (out.name, filename)
    initial = ram(out / "branch-ram.hex")
    selected = ram(out / "selected-ram.hex")
    ram(out / "baseline-ram.hex")
    initial_fields = ram_state(initial)
    selected_fields = ram_state(selected)
    assert same(initial_fields)
    assert result["branch_x"] == x(initial_fields) + initial_fields["x_sub"] / 256
    assert result["branch_y"] == initial_fields["y"]
    assert result["branch_camera"] == camera(initial_fields)
    assert result["selected_x"] == x(selected_fields) + selected_fields["x_sub"] / 256
    assert result["selected_y"] == selected_fields["y"]
    assert result["selected_camera"] == camera(selected_fields)
    assert result["selected_state"] == selected_fields["state"]
    if previous:
        assert config["seed"] == "cycle"
        assert previous["result"]["goal_frame"] > 0, "cannot continue after an unsuccessful round"
        assert sha(parent) == previous["candidate_sha256"]
        assert config["branch"] == previous["result"]["goal_frame"]
        assert config["branch_state"] == previous["result"]["selected_state"]
        assert config["branch_y"] == previous["result"]["selected_y"]
        assert initial == previous["selected_ram"], "original-start recurrence differs from selected state"
    else:
        branch, parent_hash, branch_x, branch_camera = SEEDS[config["seed"]]
        assert (config["branch"], sha(parent)) == (branch, parent_hash)
        assert (result["branch_x"], result["branch_camera"]) == (branch_x, branch_camera)
        assert (initial_fields["state"], initial_fields["y"]) == (0, 112)

    _, lines, indices, inputs = h.read_movie(parent)
    job = dict(config, rom=str(paths["rom"]), out=str(out), inputs=inputs)
    assert (out / "job.lua").read_text() == "return " + h.lua_value(job) + "\n"
    masks = [int(value) for value in (out / "path.txt").read_text().split()]
    assert len(masks) == result["last_frame"] - config["branch"]
    assert all(mask in config["actions"] for mask in masks)
    assert all(a == b for a, b in zip(masks[::2], masks[1::2]))
    edits = [dict(frame=config["branch"] + index + 1, length=1,
                  buttons="".join(char if mask & (1 << (7 - offset)) else "."
                                  for offset, char in enumerate(h.BUTTONS)))
             for index, mask in enumerate(masks)]
    assert (out / "candidate.fm2").read_bytes() == h.edited_movie(lines, indices, dict(edits=edits))
    candidate_hash = sha(out / "candidate.fm2")
    assert candidate_hash == manifest["candidate_sha256"]
    layers = read_csv(out / "layers.csv")
    assert len(layers) == result["layer"] <= 192
    previous_retained, expanded = 1, 0
    for number, row in enumerate(layers, 1):
        assert int(row["layer"]) == number
        assert int(row["frame"]) == config["branch"] + number * 2
        assert int(row["expanded_this_layer"]) == previous_retained * 16
        assert 0 <= int(row["retained"]) <= 96
        expanded += int(row["expanded_this_layer"])
        assert int(row["expanded_total"]) == expanded
        if number < len(layers):
            assert int(row["goals"]) == 0
        previous_retained = int(row["retained"])
    assert expanded == result["expanded"]
    goal = None
    if result["goal_frame"] > 0:
        assert int(layers[-1]["goals"]) > 0
        assert result["last_frame"] == result["goal_frame"]
        assert result["placement_frame"] + 1 == result["goal_frame"]
        assert result["goal_camera_delta"] > 0
        entries = read_csv(out / "goal.csv")
        assert len(entries) == 1
        goal = {key: float(value) for key, value in entries[0].items()}
        assert goal["placement_frame"] == result["placement_frame"]
        assert goal["correction_frame"] == result["goal_frame"]
        assert goal["correction_camera"] == result["goal_camera"]
        assert goal["camera_delta"] == result["goal_camera_delta"]
        assert goal["correction_x"] == result["selected_x"]
        assert goal["correction_y"] == result["selected_y"]
        assert goal["correction_camera"] - goal["placement_camera"] == goal["camera_delta"]
        assert x(selected_fields) == camera(selected_fields)
    else:
        assert not (out / "goal.csv").exists()
        assert all(int(row["goals"]) == 0 for row in layers)
        assert len(layers) == 192 or int(layers[-1]["retained"]) == 0
    return dict(name=out.name, manifest=manifest, manifest_sha256=sha(out / "search.json"),
                config=config, result=result, layers=layers, goal=goal,
                candidate_sha256=candidate_hash, selected_ram=selected,
                branch_fields=initial_fields, selected_fields=selected_fields)


def audit_observation(out, beam, h):
    manifest = json.loads((out / "run.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["explicit_trials"] == 1 and manifest["automatic_controls"] == 2
    assert manifest["hashes"]["movie"] == beam["candidate_sha256"]
    config_path = LOCAL / (out.name.rsplit("-", 1)[0] + ".json")
    config = json.loads(config_path.read_text())
    assert len(config["trials"]) == 1 and config["trials"][0]["edits"] == []
    assert (config["branch_frame"], config["end_frame"]) == (manifest["branch_frame"], manifest["end_frame"])
    paths = dict(movie=Path(manifest["movie"]), rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                 runner=ROOT / "external/nesl/build/nesl", worker=HERE.parent / "native/run.lua",
                 driver=HERE.parent / "native/run.py", config=config_path)
    for key, path in paths.items():
        assert sha(path) == manifest["hashes"][key], (out.name, key)
    for filename in ("results", "trace"):
        assert sha(out / (filename + ".csv")) == manifest[filename + "_sha256"]
    _, lines, indices, inputs = h.read_movie(paths["movie"])
    job = h.validate_config(config, inputs)
    job.update(rom=str(paths["rom"]), out=str(out), inputs=inputs)
    assert (out / "job.lua").read_text() == "return " + h.lua_value(job) + "\n"
    trial = config["trials"][0]
    assert (out / "candidates" / (trial["id"] + ".fm2")).read_bytes() == paths["movie"].read_bytes()
    groups = {}
    for raw in read_csv(out / "trace.csv"):
        groups.setdefault(raw["id"], []).append({key: int(value) for key, value in raw.items() if key != "id"})
    assert set(groups) == {"baseline", trial["id"]}
    assert groups["baseline"] == groups[trial["id"]]
    rows = groups["baseline"]
    assert [row["frame"] for row in rows] == list(range(config["branch_frame"] + 1, config["end_frame"] + 1))
    results = read_csv(out / "results.csv")
    assert len(results) == 2 and results[0]["ram_hex"] == results[1]["ram_hex"]
    assert (out / "complete.txt").read_text() == "ok\n"
    at = {row["frame"]: row for row in rows}
    selected_row = at[beam["result"]["last_frame"]]
    assert all(selected_row[key] == value for key, value in beam["selected_fields"].items())
    events = []
    for first, following in zip(rows, rows[1:]):
        if not (same(first) and first["state"] == 3 and first["x_page"] > 8):
            continue
        corrected = same(following) and x(following) == camera(following)
        events.append(dict(placement_frame=first["frame"], placement_x=x(first), placement_y=first["y"],
                           facing=first["facing"], saved_scroll=first["player_scroll"],
                           placement_camera=camera(first), correction_frame=following["frame"],
                           correction_x=x(following) + following["x_sub"] / 256,
                           correction_y=following["y"], correction_state=following["state"],
                           correction_camera=camera(following), corrected=corrected,
                           camera_delta=camera(following) - camera(first),
                           lift_y=following["enemy_y3"], lift_id=following["enemy_id3"],
                           lift_flag=following["enemy_flag3"], platform_collision=following["platform_collision3"]))
    positive = [event for event in events if event["corrected"] and event["camera_delta"] > 0]
    if beam["goal"]:
        expected_goal = beam["result"]["goal_frame"]
        assert any(event["correction_frame"] == expected_goal and event["camera_delta"] == beam["result"]["goal_camera_delta"] for event in positive)
    start_camera = camera(rows[0])
    last_positive = positive[-1] if positive else None
    endpoint = last_positive["correction_camera"] if last_positive else start_camera
    teleport_delta = sum(event["camera_delta"] for event in positive)
    return dict(name=out.name, beam=beam["name"], manifest=manifest,
                manifest_sha256=sha(out / "run.json"), matching_trace_frames=len(rows),
                unchanged_input_observations=1, automatic_controls=2, events=events,
                first_observed_camera=start_camera, camera_at_last_positive_step=endpoint,
                total_camera_advance_to_last_positive_step=endpoint - start_camera,
                positive_teleport_camera_contribution=teleport_delta,
                other_camera_advance_to_last_positive_step=endpoint - start_camera - teleport_delta,
                final_observed_camera=camera(rows[-1]),
                selected_state_fields_match_beam=True, baseline_noop_full_trace_equal=True,
                baseline_noop_terminal_ram_equal=True)


def collect():
    h = harness()
    beams = [audit_beam(LOCAL / ("recovery-" + seed + "-001"), h) for seed in ("fast", "slow")]
    cycles = sorted((path for path in LOCAL.glob("cycle-*") if path.is_dir() and path.name[6:].isdigit()),
                    key=lambda path: int(path.name[6:]))
    assert 1 <= len(cycles) <= 3
    assert [path.name for path in cycles] == ["cycle-" + str(n) for n in range(1, len(cycles) + 1)]
    previous = beams[1]
    for directory in cycles:
        beam = audit_beam(directory, h, previous)
        beams.append(beam)
        previous = beam
    assert len(cycles) == 3 or previous["result"]["goal_frame"] == -1, "recurrence not yet at a planned stopping condition"
    assert sum(beam["result"]["expanded"] for beam in beams[:2]) <= 589824
    assert sum(beam["result"]["expanded"] for beam in beams[2:]) <= 884736
    by_hash = {beam["candidate_sha256"]: beam for beam in beams}
    observations = []
    for manifest_path in sorted(LOCAL.glob("*observe*/run.json")):
        manifest = json.loads(manifest_path.read_text())
        movie_hash = manifest.get("hashes", {}).get("movie")
        if movie_hash in by_hash:
            observations.append(audit_observation(manifest_path.parent, by_hash[movie_hash], h))
    observed_beams = {observation["beam"] for observation in observations}
    assert {beam["name"] for beam in beams} <= observed_beams, "selected beam movie lacks native reobservation"
    layers, goals, catalog = [], [], []
    for beam in beams:
        layers.extend(dict(search=beam["name"], **row) for row in beam["layers"])
        event = beam["goal"] or {}
        result = beam["result"]
        goals.append(dict(
            search=beam["name"], goal_found=int(result["goal_frame"] > 0), expanded=result["expanded"],
            branch_frame=beam["config"]["branch"], branch_camera=result["branch_camera"],
            placement_frame=event.get("placement_frame", ""), placement_x=event.get("placement_x", ""),
            placement_y=event.get("placement_y", ""), placement_facing=event.get("placement_facing", ""),
            saved_scroll=event.get("saved_scroll", ""), placement_camera=event.get("placement_camera", ""),
            correction_frame=event.get("correction_frame", ""), correction_x=event.get("correction_x", ""),
            correction_y=event.get("correction_y", ""), correction_camera=event.get("correction_camera", ""),
            camera_delta=event.get("camera_delta", ""),
            other_camera_advance_from_beam_branch=(event["placement_camera"] - result["branch_camera"]) if event else "",
            selected_last_frame=result["last_frame"], selected_camera=result["selected_camera"],
            selected_x=result["selected_x"], selected_y=result["selected_y"], selected_state=result["selected_state"]))
        catalog.append({key: value for key, value in beam.items() if key not in ("layers", "selected_ram")})
    summary = dict(
        experiment="E023", beam_searches=len(beams), initial_searches=2, cycle_rounds=len(cycles),
        initial_expansions=sum(beam["result"]["expanded"] for beam in beams[:2]),
        cycle_expansions=sum(beam["result"]["expanded"] for beam in beams[2:]),
        total_action_expansions=sum(beam["result"]["expanded"] for beam in beams),
        beam_automatic_controls=2 * len(beams), grid_entries_counted_here=0,
        unchanged_movie_observations=len(observations), observation_automatic_controls=2 * len(observations),
        planned_cycle_ceiling=3,
        stop_reason="first unsuccessful cycle" if previous["result"]["goal_frame"] == -1 else "three-cycle bound reached",
        searches=catalog, observations=observations, summarizer_sha256=sha(Path(__file__)),
        controls="Each worker restores the complete branch savestate, checks branch RAM/frame counter, repeats the inherited baseline, and asserts equal terminal RAM before writing complete.txt.",
        limitations="RAM deduplication and bucket pruning are heuristic; no optimality or global impossibility claim. Candidate exports are controller-only. Native observations are not independent FCEUX verification or full-run timing.")
    return {"summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "layers.csv": csv_bytes(layers), "goals.csv": csv_bytes(goals)}, summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true")
    mode.add_argument("--inspect", action="store_true")
    args = parser.parse_args()
    files, summary = collect()
    destination = HERE / "evidence"
    if args.write:
        assert not destination.exists(), "evidence already exists"
        destination.mkdir()
        for filename, data in files.items():
            (destination / filename).write_bytes(data)
    elif not args.inspect:
        for filename, data in files.items():
            assert (destination / filename).read_bytes() == data, filename
    print(json.dumps({key: summary[key] for key in ("beam_searches", "total_action_expansions",
                                                   "beam_automatic_controls", "unchanged_movie_observations",
                                                   "observation_automatic_controls", "stop_reason")}))


if __name__ == "__main__":
    main()
