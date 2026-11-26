#!/usr/bin/env python3
"""Audit the completed E024 return grids without launching an emulator.

Default mode recomputes and checks retained evidence byte-for-byte. --write
creates the evidence once and refuses to overwrite it. Input movies, native
jobs, complete trace coverage, terminal RAM observations, restoration controls,
and the selected wait-family parent states are checked before scoring.
"""
import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E024"
WORKER = ROOT / "experiments/E023-vine-camera-recovery/native/run.lua"
COMMIT = "db6c69d2be78443fb3194e8958435e102b186db7"
ROM_SHA = "f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de"
SEEDS = [
    (64, "w292", 8041, 63, "49d19e70f8e56c468f10b34501b87f40c63b08947cd0a51b9b5768b3ef34c9b5"),
    (80, "w306", 8059, 80, "edb8d2750cdf07ed775c1547ee548d1eec325251d64dbee7d0c7e7800a11c6f3"),
    (96, "w319", 8076, 96, "b85a956dc7cba1c22af6bf3c0da82d461ca80c31774f1cc6693e00f28f1da4c2"),
]
STATE_KEYS = (
    "frame", "world", "level", "area_type", "mode", "task", "engine", "state",
    "x_page", "x", "x_sub", "speed", "y", "y_high", "y_speed", "facing",
    "camera_page", "camera_x", "player_scroll", "scroll_amount", "pos_for_scroll",
    "climb_timer", "saved_pad", "previous_ab", "ab", "lr", "ud",
    "enemy_flag3", "enemy_id3", "enemy_page3", "enemy_x3", "enemy_y3",
    "enemy_y_high3", "enemy_y_dummy3", "platform_collision3",
)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    return digest(path.read_bytes())


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def rel(path):
    return str(path.relative_to(ROOT))


def read_json(path):
    return json.loads(path.read_text())


def audit_digest(value):
    return digest(json.dumps(value, sort_keys=True, separators=(",", ":")).encode())


def same_area(row):
    return tuple(row[k] for k in ("world", "level", "area_type", "mode", "task")) == (3, 1, 2, 1, 3)


def active(row):
    return same_area(row) and row["engine"] == 8 and row["y_high"] == 1


def xpos(row):
    return row["x_page"] * 256 + row["x"]


def camera(row):
    return row["camera_page"] * 256 + row["camera_x"]


def normal_shape(row):
    return xpos(row) == 1017 and row["state"] == 3 and row["facing"] == 1 and row["player_scroll"] in (1, 2, 3)


def normal(row):
    return normal_shape(row) and active(row) and row["y"] >= 32


def signature(row):
    """Fixed attachment and camera, including preserved fractional position."""
    return tuple(row[k] for k in ("x_sub", "y", "player_scroll", "camera_page", "camera_x"))


def state(row):
    result = {k: row[k] for k in STATE_KEYS}
    result.update(player_world_x=xpos(row) + row["x_sub"] / 256, camera_world_x=camera(row))
    return result


def watch_map():
    """Read the pinned observer's literal watches, including its indexed slots."""
    source = WORKER.read_text()
    prefix, indexed = source.split("for i=0,5 do", 1)
    indexed = indexed.split("local function ram()", 1)[0]
    pattern = r"\{'([^']+)',(0x[0-9a-f]+|[0-9]+)\}"
    fixed = [(name, int(address, 0)) for name, address in re.findall(pattern, prefix)]
    slots = [(name, int(address, 0)) for name, address in re.findall(pattern, indexed)]
    assert len(fixed) == 74 and len(slots) == 16
    fields = fixed + [(name + str(i), address + (4 * i if name.startswith("enemy_bbox_") and name != "enemy_bbox_ctrl" else i))
                      for i in range(6) for name, address in slots]
    assert len(fields) == len(dict(fields)) == 170
    return fields


def stable_intervals(rows):
    intervals = []
    index = 0
    while index < len(rows):
        if not normal(rows[index]):
            index += 1
            continue
        end = index
        while end + 1 < len(rows) and normal(rows[end + 1]) and signature(rows[end + 1]) == signature(rows[index]):
            end += 1
        if end > index:
            assert all(row["speed"] == 0 for row in rows[index:end + 1])
            intervals.append((index, end))
        index = end + 1
    return intervals


def selected_wait_states(generator, harness, tools, fields):
    out = LOCAL / "wait-001"
    manifest = read_json(out / "run.json")
    config_path = LOCAL / "wait.json"
    config = read_json(config_path)
    assert config == generator.build("wait")
    assert manifest["status"] == "complete" and (out / "complete.txt").read_text() == "ok\n"
    assert manifest["git"] == {"commit": "5df80b1135ac6ce571248fa70304bafd83f87a10", "dirty": False}
    movie = Path(manifest["movie"])
    for key, path in dict(tools, movie=movie, config=config_path).items():
        assert sha(path) == manifest["hashes"][key], ("wait", key)
    assert manifest["hashes"]["movie"] == "7fedceafb037e480d9cf5eca9852718223fcfadc7f130e7f135064c108cc298f"
    assert sha(out / "trace.csv") == manifest["trace_sha256"]
    _, lines, indices, inputs = harness.read_movie(movie)
    job = harness.validate_config(config, inputs)
    job.update(rom=str(tools["rom"]), out=str(out), inputs=inputs)
    assert (out / "job.lua").read_text() == "return " + harness.lua_value(job) + "\n"
    by_id = {trial["id"]: trial for trial in config["trials"]}
    wanted = {(ident, branch) for _, ident, branch, _, _ in SEEDS}
    found = {}
    with (out / "trace.csv").open() as stream:
        reader = csv.DictReader(stream)
        assert reader.fieldnames == ["id", "frame"] + [name for name, _ in fields]
        for row in reader:
            key = row["id"], int(row["frame"])
            if key in wanted:
                found[key] = {k: int(v) for k, v in row.items() if k != "id"}
                if set(found) == wanted:
                    break
    assert set(found) == wanted
    for target, ident, branch, expected_y, expected_hash in SEEDS:
        candidate = out / "candidates" / (ident + ".fm2")
        data = candidate.read_bytes()
        assert digest(data) == expected_hash
        assert data == harness.edited_movie(lines, indices, by_id[ident])
        row = found[ident, branch]
        assert active(row) and xpos(row) == camera(row) == 979
        assert row["state"] == row["speed"] == 0 and row["platform_collision3"] == 3
        assert row["y"] == expected_y and row["enemy_y3"] == expected_y + 32
        assert row["enemy_flag3"] == 1 and row["enemy_id3"] == 39
        assert row["enemy_page3"] * 256 + row["enemy_x3"] == 940
    return found, dict(
        run="wait-001", manifest_sha256=sha(out / "run.json"), trace_sha256=sha(out / "trace.csv"),
        generator_config_and_selected_movies_verified=True,
        selected_parent_states_verified=True,
        scope="Only the three selected wait-family parents are audited here; full waiting-family outcomes are separate evidence.")


def collect():
    harness = module("e024_return_harness", ROOT / "scripts/try_inputs.py")
    generator = module("e024_return_generator", HERE / "generate.py")
    fields = watch_map()
    tool_paths = dict(rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                      runner=ROOT / "external/nesl/build/nesl", worker=WORKER, driver=WORKER.with_suffix(".py"))
    assert sha(tool_paths["rom"]) == ROM_SHA
    wait_states, lineage = selected_wait_states(generator, harness, tool_paths, fields)
    runs, screening, events, selections = [], [], [], []
    total_explicit = total_controls = 0
    for target, parent_id, branch, expected_y, expected_parent_hash in SEEDS:
        name = f"return-{target}-001"
        out = LOCAL / name
        config_path = LOCAL / f"return-{target}.json"
        config, manifest = read_json(config_path), read_json(out / "run.json")
        assert config == generator.build("return", branch)
        assert manifest["status"] == "complete" and (out / "complete.txt").read_text() == "ok\n"
        assert manifest["git"] == {"commit": COMMIT, "dirty": False}
        assert manifest["explicit_trials"] == len(config["trials"]) == 651
        assert manifest["automatic_controls"] == 2
        assert manifest["branch_frame"] == branch and manifest["end_frame"] == branch + 160
        movie = LOCAL / "wait-001/candidates" / (parent_id + ".fm2")
        assert Path(manifest["movie"]) == movie and sha(movie) == expected_parent_hash
        for key, path in dict(tool_paths, movie=movie, config=config_path).items():
            assert sha(path) == manifest["hashes"][key], (name, key)
        for label in ("results", "trace"):
            assert sha(out / (label + ".csv")) == manifest[label + "_sha256"]
        _, lines, indices, inputs = harness.read_movie(movie)
        job = harness.validate_config(config, inputs)
        job.update(rom=str(tool_paths["rom"]), out=str(out), inputs=inputs)
        assert (out / "job.lua").read_text() == "return " + harness.lua_value(job) + "\n"
        branch_ram = bytes.fromhex((out / "branch-ram.hex").read_text().strip())
        assert len(branch_ram) == 2048
        branch_state = {key: branch_ram[address] for key, address in fields}
        branch_state["frame"] = branch
        assert branch_state == wait_states[parent_id, branch], (name, "parent/branch state mismatch")
        with (out / "results.csv").open() as stream:
            results = list(csv.DictReader(stream))
        trial_map = {trial["id"]: trial for trial in config["trials"]}
        expected_ids = ["baseline"] + list(trial_map)
        assert [row["id"] for row in results] == expected_ids
        result_map = {row["id"]: row for row in results}
        assert len(result_map) == 652
        assert result_map["baseline"]["ram_hex"] == result_map["inherited-noop"]["ram_hex"]
        run_screening, run_events, stable_candidates, neutral_candidates = [], [], [], []
        observed_ids, baseline_rows = [], None
        with (out / "trace.csv").open() as stream:
            reader = csv.DictReader(stream)
            assert reader.fieldnames == ["id", "frame"] + [key for key, _ in fields]
            assert len(reader.fieldnames) == 172
            for ident, group in itertools.groupby(reader, lambda row: row["id"]):
                observed_ids.append(ident)
                rows = [{key: int(value) for key, value in row.items() if key != "id"} for row in group]
                assert [row["frame"] for row in rows] == list(range(branch + 1, branch + 161)), (name, ident, "coverage")
                if ident == "baseline":
                    baseline_rows = rows
                if ident == "inherited-noop":
                    assert rows == baseline_rows
                terminal = bytes.fromhex(result_map[ident]["ram_hex"])
                assert len(terminal) == 2048
                assert all(rows[-1][key] == terminal[address] for key, address in fields), (name, ident, "terminal watches")
                for result_key, predicate in (
                    ("first_vine", lambda r: r["vine_count"] > 0),
                    ("first_attach", lambda r: r["state"] == 3),
                    ("first_large_page", lambda r: r["x_page"] > 8),
                ):
                    first = next((str(row["frame"]) for row in rows if predicate(row)), "")
                    assert result_map[ident][result_key] == first, (name, ident, result_key)
                assert int(result_map[ident]["max_page"]) == max(row["x_page"] for row in rows)
                movie_hash = expected_parent_hash
                candidate = movie
                if ident != "baseline":
                    candidate = out / "candidates" / (ident + ".fm2")
                    data = candidate.read_bytes()
                    assert data == harness.edited_movie(lines, indices, trial_map[ident]), (name, ident, "candidate inputs")
                    movie_hash = digest(data)
                intervals = stable_intervals(rows)
                trial_stable, trial_neutral = [], []
                for start, end in intervals:
                    first = rows[start]
                    common = dict(run=name, id=ident, movie=rel(candidate), movie_sha256=movie_hash,
                                  first_contact_frame=first["frame"], stable_through_frame=rows[end]["frame"],
                                  stable_frames=end - start + 1, stable_through_horizon=end == len(rows) - 1)
                    stable = dict(common, branch=state(rows[start + 1]))
                    trial_stable.append(stable)
                    neutral_index = next((i for i in range(start + 1, end + 1)
                                          if rows[i]["climb_timer"] == 0 and rows[i]["saved_pad"] == 0), None)
                    if neutral_index is not None:
                        trial_neutral.append(dict(common, branch=state(rows[neutral_index])))
                if ident != "baseline":
                    stable_candidates.extend(trial_stable)
                    neutral_candidates.extend(trial_neutral)
                trial_events = []
                for i, row in enumerate(rows):
                    if row["x_page"] <= 8:
                        continue
                    assert i == 0 or rows[i - 1]["x_page"] <= 8, (name, ident, "non-isolated large row")
                    following = rows[i + 1] if i + 1 < len(rows) else None
                    rejected = []
                    if not active(row):
                        rejected.append("placement_outside_same_area_engine8_high1")
                    if following is None:
                        rejected.append("no_next_frame_in_trace")
                    else:
                        assert following["frame"] == row["frame"] + 1
                        if not active(following):
                            rejected.append("next_frame_outside_same_area_engine8_high1")
                        if xpos(following) != camera(following):
                            rejected.append("next_frame_not_camera_left_corrected")
                        if camera(following) <= camera(row):
                            rejected.append("no_positive_immediate_camera_delta")
                    event = dict(run=name, id=ident, movie_sha256=movie_hash,
                                 placement=state(row), next_frame=state(following) if following else None,
                                 previous_frame=state(rows[i - 1] if i else branch_state),
                                 qualifying_positive_correction=not rejected, rejected_reasons=rejected,
                                 immediate_camera_delta=camera(following) - camera(row) if following else None)
                    trial_events.append(event)
                run_events.extend(trial_events)
                valid_area_rows = [row for row in rows if active(row)]
                entry = dict(
                    run=name, id=ident, kind="automatic_direct_baseline" if ident == "baseline" else "explicit_trial",
                    movie_sha256=movie_hash, terminal_ram_sha256=digest(terminal), trace_frames=len(rows),
                    first_normal_shape_frame=next((r["frame"] for r in rows if normal_shape(r)), None),
                    first_proper_normal_frame=next((r["frame"] for r in rows if normal(r)), None),
                    stable_intervals=[dict(first_frame=t["first_contact_frame"], last_frame=t["stable_through_frame"],
                                           first_stable_frame=t["branch"]["frame"], y=t["branch"]["y"],
                                           saved_scroll=t["branch"]["player_scroll"]) for t in trial_stable],
                    first_neutral_stable_frame=trial_neutral[0]["branch"]["frame"] if trial_neutral else None,
                    raw_large_frames=[event["placement"]["frame"] for event in trial_events],
                    qualifying_correction_frames=[event["next_frame"]["frame"] for event in trial_events if event["qualifying_positive_correction"]],
                    max_active_same_area_camera_including_ordinary_motion=max(map(camera, valid_area_rows), default=None),
                    first_engine1_frame=next((r["frame"] for r in rows if same_area(r) and r["engine"] == 1), None),
                    terminal=dict(world=rows[-1]["world"], level=rows[-1]["level"], area_type=rows[-1]["area_type"],
                                  mode=rows[-1]["mode"], engine=rows[-1]["engine"]))
                run_screening.append(entry)
        assert observed_ids == expected_ids, (name, "trace ID order/coverage")
        assert not run_screening[0]["stable_intervals"] and not run_screening[0]["raw_large_frames"]
        explicit = run_screening[1:]
        for scroll in (1, 2, 3):
            selection = dict(target_height=target, saved_scroll=scroll)
            for label, options in (("earliest_stable", stable_candidates), ("earliest_neutral_stable", neutral_candidates)):
                eligible = [item for item in options if item["branch"]["player_scroll"] == scroll]
                selection[label] = min(eligible, key=lambda item: (item["branch"]["frame"], item["id"])) if eligible else None
            selections.append(selection)
        counts = dict(
            explicit_trials=651, modified_entries=650, inherited_noop_entries=1, automatic_controls=2,
            trace_rows=652 * 160,
            trials_with_normal_shape=sum(t["first_normal_shape_frame"] is not None for t in explicit),
            trials_with_proper_normal_attachment=sum(t["first_proper_normal_frame"] is not None for t in explicit),
            trials_with_stable_normal_attachment=sum(bool(t["stable_intervals"]) for t in explicit),
            trials_with_neutral_stable_attachment=sum(t["first_neutral_stable_frame"] is not None for t in explicit),
            raw_large_placement_events=len(run_events),
            qualifying_positive_correction_events=sum(event["qualifying_positive_correction"] for event in run_events),
            rejected_large_placement_events=sum(not event["qualifying_positive_correction"] for event in run_events),
        )
        runs.append(dict(run=name, target_height=target, parent_wait_id=parent_id, branch=state(branch_state),
                         manifest=manifest, manifest_sha256=sha(out / "run.json"), config=rel(config_path),
                         job_sha256=sha(out / "job.lua"), branch_ram_sha256=digest(branch_ram), counts=counts,
                         complete_trial_screening_sha256=audit_digest(run_screening),
                         complete_large_event_checkpoints_sha256=audit_digest(run_events),
                         stable_attachment_distribution=[dict(saved_scroll=scroll,
                             trials=len({item["id"] for item in stable_candidates if item["branch"]["player_scroll"] == scroll}),
                             heights=sorted({item["branch"]["y"] for item in stable_candidates if item["branch"]["player_scroll"] == scroll}))
                             for scroll in (1, 2, 3)],
                         checks=dict(generator_config_equal=True, manifest_and_file_hashes=True,
                                     generated_job_equal=True, parent_wait_trace_matches_all_170_ram_watches=True,
                                     all_candidate_movies_equal_declared_edits=True, full_trace_coverage_172_columns=True,
                                     all_terminal_ram_watches_match_trace=True, all_worker_result_markers_match_trace=True,
                                     baseline_noop_full_trace_equal=True, baseline_noop_terminal_ram_equal=True,
                                     restored_control_passed="Native worker asserts full2KiB RAM equality before complete.txt; final restored control has no separate trace.")))
        screening.extend(run_screening)
        events.extend(run_events)
        total_explicit += manifest["explicit_trials"]
        total_controls += manifest["automatic_controls"]
    totals = {key: sum(run["counts"][key] for run in runs) for key in runs[0]["counts"]}
    assert total_explicit == totals["explicit_trials"] == 1953 and total_controls == 6
    assert totals["trace_rows"] == 312960 and len(screening) == 1956
    compact_events = []
    for event in events:
        before, row, following = event["previous_frame"], event["placement"], event["next_frame"]
        compact_events.append(dict(
            run=event["run"], id=event["id"], placement_frame=row["frame"],
            placement_engine=row["engine"], placement_y=row["y"], placement_y_high=row["y_high"],
            placement_x=row["player_world_x"], facing=row["facing"], saved_scroll=row["player_scroll"],
            prior_player_x=before["player_world_x"], prior_state=before["state"], prior_facing=before["facing"],
            camera_at_placement=row["camera_world_x"],
            next_frame=following["frame"] if following else None,
            next_engine=following["engine"] if following else None,
            next_y_high=following["y_high"] if following else None,
            next_state=following["state"] if following else None,
            next_y=following["y"] if following else None,
            next_player_x=following["player_world_x"] if following else None,
            next_camera=following["camera_world_x"] if following else None,
            immediate_camera_delta=event["immediate_camera_delta"],
            qualifying_positive_correction=event["qualifying_positive_correction"],
            rejected_reasons=event["rejected_reasons"],
            movie_sha256=event["movie_sha256"],
        ))
    return dict(
        experiment="E024", scope="Completed landing-phase return grids only; native screening, not independent FCEUX verification or full-run timing.",
        trace_columns=172, observed_ram_fields=170, totals=totals,
        automatic_controls=dict(direct_baselines_logged=3, restored_baselines_unlogged=3),
        provenance=dict(generator_sha256=sha(HERE / "generate.py"), summarizer_sha256=sha(Path(__file__)),
                        shared_movie_harness_sha256=sha(ROOT / "scripts/try_inputs.py"), wait_parent_audit=lineage),
        predicates=dict(
            same_area="world3, level1, area_type2, mode1, task3",
            active="same_area and engine8 and y_high1",
            proper_normal="active, integer playerX1017, state3, facing1, saved scroll1..3, Y>=32",
            stable_normal="At least two consecutive proper_normal frames with identical X fraction, Y, saved scroll and camera; all have horizontal speed0.",
            neutral_stable="Second or later frame of a stable interval, climb-side timer0 and saved controller pad0; suitable observed state for a separately planned wait.",
            raw_large="player_page>8; retained even when automatic climb invalidates the goal",
            qualifying_positive_correction="Large placement and its next frame are active; next integer playerX equals cameraX and cameraX increased relative to placement.",
            immediate_gain="Only next-frame camera minus placement camera; later ordinary movement is never scored as a placement gain."),
        runs=runs, selected_stable_attachments=selections, large_events=compact_events,
        complete_trial_screening=dict(rows=len(screening), sha256=audit_digest(screening),
            encoding="SHA256 of UTF-8 json.dumps(records, sort_keys=True, separators=(',', ':')). Recomputed from local traces, results and exact exported movies by this script; bulky records are not retained here."),
        conclusions=dict(
            retained_normal_setups_are_not_themselves_camera_steps=True,
            automatic_climb_events_excluded=True, full_run_gain_verified=False,
            limitation="Finite declared R/RB/jump-duration grids from three lift phases. Neither global impossibility nor optimality is established."))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--write", action="store_true", help="create absent evidence; never replace it")
    mode.add_argument("--check", action="store_true", help="recompute and compare retained evidence (default)")
    args = parser.parse_args()
    summary = collect()
    data = (json.dumps(summary, indent=2) + "\n").encode()
    output = HERE / "evidence/returns-summary.json"
    if args.write:
        output.parent.mkdir(exist_ok=True)
        with output.open("xb") as stream:
            stream.write(data)
    else:
        assert output.read_bytes() == data, "retained returns-summary.json differs from recomputed evidence"
    print(json.dumps(dict(status="written" if args.write else "verified", **summary["totals"])))


if __name__ == "__main__":
    main()
