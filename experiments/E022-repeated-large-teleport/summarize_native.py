#!/usr/bin/env python3
"""Recheck E022 native trials; --write creates compact, immutable evidence.

Reads existing files only except when explicitly asked to create evidence.
Never launches an emulator or changes inputs. Default mode rebuilds expected
compact evidence in memory and compares it byte-for-byte with retained files.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E022"
RUNS = [
    ("facing3-001", "facing3.json", "facing3-low", 7499),
    ("facing0-001", "facing0.json", "facing0-low", 7503),
    ("camera-round-1", "camera-round-1.json", "camera-step", 7581),
]
ROM_HASH = "f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de"
PARENT_HASHES = {
    "facing3-001": "4b9725eca59207802b5d614576370d5a101db59f787ab2a568c100029443a505",
    "facing0-001": "ee52dbd0a947dee769d7b059563a4ea098865dc936c694ffc40ac766165136f7",
    "camera-round-1": "848b6eb01c9b82a91be6a8d3ddd270cd445fca915f21484b99b0d9d61ce94e98",
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def same_area(row):
    return tuple(row[key] for key in ("world", "level", "area_type", "mode", "task")) == (3, 1, 2, 1, 3)


def large(row):
    return same_area(row) and row["engine"] == 8 and row["x_page"] > 8


def xpos(row):
    return 256 * row["x_page"] + row["x"]


def camera(row):
    return 256 * row["camera_page"] + row["camera_x"]


def corrected(row):
    return same_area(row) and row["engine"] == 8 and row["y_high"] == 1 and xpos(row) == camera(row)


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def collect():
    generator = module("e022_generator", HERE / "generate.py")
    harness = module("e022_harness", ROOT / "scripts/try_inputs.py")
    screening, checkpoints, events, run_catalog = [], [], [], []
    total_explicit = total_controls = 0
    corrected_initial = 0
    native_worker = ROOT / "experiments/E021-other-vines/native/run.lua"
    native_driver = native_worker.with_suffix(".py")
    tool_paths = dict(rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                      runner=ROOT / "external/nesl/build/nesl", worker=native_worker, driver=native_driver)
    assert sha(tool_paths["rom"]) == ROM_HASH

    def checkpoint(run, ident, event_frame, role, row):
        output = dict(run=run, id=ident, event_frame=event_frame, role=role)
        output.update({key: value for key, value in row.items() if key != "id"})
        checkpoints.append(output)

    for name, config_name, family, branch in RUNS:
        out = LOCAL / name
        manifest = json.loads((out / "run.json").read_text())
        config_path = LOCAL / config_name
        config = json.loads(config_path.read_text())
        expected = generator.build(family, branch if family == "camera-step" else None)
        assert config == expected, (name, "generator/config mismatch")
        assert config["branch_frame"] == branch and config["end_frame"] == branch + 512
        assert manifest["status"] == "complete"
        assert manifest["branch_frame"] == branch and manifest["end_frame"] == branch + 512
        assert manifest["explicit_trials"] == len(config["trials"]) == 209
        assert manifest["automatic_controls"] == 2
        assert (out / "complete.txt").read_text() == "ok\n"
        movie = Path(manifest["movie"])
        assert sha(movie) == PARENT_HASHES[name]
        for key, path in dict(tool_paths, movie=movie, config=config_path).items():
            assert sha(path) == manifest["hashes"][key], (name, key, "hash mismatch")
        for label in ("results", "trace"):
            assert sha(out / (label + ".csv")) == manifest[label + "_sha256"]

        _, movie_lines, movie_indices, movie_inputs = harness.read_movie(movie)
        job = harness.validate_config(config, movie_inputs)
        job.update(rom=str(tool_paths["rom"]), out=str(out), inputs=movie_inputs)
        assert (out / "job.lua").read_text() == "return " + harness.lua_value(job) + "\n"
        branch_ram = bytes.fromhex((out / "branch-ram.hex").read_text().strip())
        assert len(branch_ram) == 2048
        branch_camera = branch_ram[0x71a] * 256 + branch_ram[0x71c]
        assert branch_camera == (953 if family == "camera-step" else 951)
        with (out / "results.csv").open() as stream:
            result_rows = list(csv.DictReader(stream))
        result_map = {row["id"]: row for row in result_rows}
        trial_ids = [trial["id"] for trial in config["trials"]]
        assert [row["id"] for row in result_rows] == ["baseline"] + trial_ids
        assert len(result_map) == 210
        assert result_map["baseline"]["ram_hex"] == result_map["inherited-noop"]["ram_hex"]
        assert len(bytes.fromhex(result_map["baseline"]["ram_hex"])) == 2048

        traces = defaultdict(list)
        with (out / "trace.csv").open() as stream:
            for row in csv.DictReader(stream):
                ident = row["id"]
                traces[ident].append({key: int(value) for key, value in row.items() if key != "id"})
        assert set(traces) == set(result_map)
        frame_range = list(range(branch + 1, branch + 513))
        for ident, rows in traces.items():
            assert [row["frame"] for row in rows] == frame_range, (name, ident, "coverage")
        assert traces["baseline"] == traces["inherited-noop"]
        trial_map = {trial["id"]: trial for trial in config["trials"]}
        run_events, all_initial_corrected = [], True
        for ident in ["baseline"] + trial_ids:
            rows = traces[ident]
            is_explicit = ident != "baseline"
            movie_hash = manifest["hashes"]["movie"]
            if is_explicit:
                candidate = out / "candidates" / (ident + ".fm2")
                data = candidate.read_bytes()
                assert data == harness.edited_movie(movie_lines, movie_indices, trial_map[ident])
                movie_hash = digest(data)
            terminal = bytes.fromhex(result_map[ident]["ram_hex"])
            assert len(terminal) == 2048
            initial_ok = corrected(rows[0]) if family != "camera-step" else None
            if is_explicit and initial_ok is not None:
                corrected_initial += int(initial_ok)
                all_initial_corrected = all_initial_corrected and initial_ok
            found = []
            for index, row in enumerate(rows):
                if not large(row):
                    continue
                assert index + 1 < len(rows), (name, ident, "large event at horizon")
                following = rows[index + 1]
                event = dict(run=name, id=ident, frame=row["frame"],
                             player_x=xpos(row), facing=row["facing"],
                             camera_at_placement=camera(row), saved_scroll=row["player_scroll"],
                             correction_frame=following["frame"],
                             next_frame_corrected=corrected(following),
                             camera_at_correction=camera(following),
                             correction_camera_delta=camera(following) - camera(row),
                             camera_gain_over_branch=camera(following) - branch_camera,
                             movie_sha256=movie_hash)
                assert is_explicit, "unexpected automatic baseline repeat"
                assert event["next_frame_corrected"]
                assert following["frame"] == row["frame"] + 1
                found.append(event); run_events.append(event); events.append(event)
                for offset, role in [(-1, "before_placement"), (0, "placement"),
                                     (1, "next_frame_correction"), (2, "after_correction")]:
                    if 0 <= index + offset < len(rows):
                        checkpoint(name, ident, row["frame"], role, rows[index + offset])
            ending = next((row["frame"] for row in rows
                           if row["world"] == 3 and row["level"] == 1 and
                           ((row["mode"] == 1 and row["engine"] in (4, 5)) or row["mode"] == 2)), None)
            area_rows = [row for row in rows if same_area(row)]
            screening.append(dict(
                run=name, id=ident, kind="explicit_trial" if is_explicit else "automatic_direct_baseline",
                branch_frame=branch, end_frame=branch + 512, trace_frames=len(rows),
                initial_large_corrected_first_frame="" if initial_ok is None else int(initial_ok),
                repeat_events=len(found), repeat_frames=";".join(str(event["frame"]) for event in found),
                corrected_repeat_events=sum(event["next_frame_corrected"] for event in found),
                max_correction_camera_delta=max([event["correction_camera_delta"] for event in found], default=0),
                max_correction_camera=max([event["camera_at_correction"] for event in found], default=""),
                max_same_area_camera_including_ordinary_motion=max([camera(row) for row in area_rows], default=""),
                first_flag_or_axe_state="" if ending is None else ending,
                end_world=rows[-1]["world"], end_level=rows[-1]["level"],
                end_area_type=rows[-1]["area_type"], end_engine=rows[-1]["engine"],
                end_mode=rows[-1]["mode"], movie_sha256=movie_hash, terminal_ram_sha256=digest(terminal)))
            assert ending is None, (name, ident, "unexpected ending")
        assert all_initial_corrected
        qualifying = [event for event in run_events
                      if event["next_frame_corrected"] and event["camera_at_correction"] > branch_camera]
        qualifying.sort(key=lambda event: (-event["camera_at_correction"], event["correction_frame"], event["id"]))
        if family == "camera-step":
            assert not run_events and not qualifying
            assert json.loads((out / "selection.json").read_text()) == []
        run_catalog.append(dict(
            run=name, local_only_source=str(out.relative_to(ROOT)), config=str(config_path.relative_to(ROOT)),
            manifest_sha256=sha(out / "run.json"), manifest=manifest,
            job_sha256=sha(out / "job.lua"), branch_ram_sha256=digest(branch_ram),
            branch_camera=branch_camera, trace_rows=sum(len(rows) for rows in traces.values()),
            initial_large_corrected_first_frame=(209 if family != "camera-step" else None),
            repeat_events=len(run_events), qualifying_camera_repeat_events=len(qualifying),
            checks=dict(config_matches_generator=True, manifest_and_input_hashes=True,
                        generated_job_matches=True, all_candidate_inputs_match_config=True,
                        complete_trace_coverage=True, baseline_noop_full_trace_equal=True,
                        baseline_noop_terminal_ram_equal=True,
                        restored_baseline_passed="native worker assertion before complete.txt; no separate repeat trace")))
        total_explicit += manifest["explicit_trials"]
        total_controls += manifest["automatic_controls"]

    assert total_explicit == 627 and total_controls == 6
    assert corrected_initial == 418 and len(events) == 9
    assert sum(event["correction_camera_delta"] == 2 for event in events) == 2
    assert sum(event["correction_camera_delta"] == 0 for event in events) == 7
    summary = dict(
        experiment="E022", explicit_trials=total_explicit, automatic_controls=total_controls,
        automatic_direct_baseline_rows=3, unlogged_restored_baseline_controls=3,
        total_screening_rows=len(screening), initial_large_corrected_first_frame=corrected_initial,
        later_large_placement_events=len(events), events=events, runs=run_catalog,
        generator_sha256=sha(HERE / "generate.py"), summarizer_sha256=sha(Path(__file__)),
        predicates=dict(same_area="world3, level1, area_type2, mode1, task3",
                        large="same_area and engine8 and player_page>8",
                        correction="next frame: same_area, engine8, y_high1, player_world_x==camera_world_x",
                        camera_gain="camera at immediate correction minus camera at large placement; ordinary later movement excluded"),
        extension=dict(completed_rounds=1, maximum_planned_rounds=4,
                       additional_explicit_trials=209, qualifying_repeat_events=0,
                       stopped="Round1 has no new large placement, so its prescribed greedy recurrence stops."),
        conclusions=dict(all_repeated_large_placements_correct_next_frame=True,
                         positive_immediate_camera_steps=[2, 2], flag_or_axe_states_observed=0,
                         full_run_gain_verified=False,
                         limitation="Finite input families and one greedy recurrence; not global impossibility or optimality."))
    return {"native-screening.csv": csv_bytes(screening),
            "native-checkpoints.csv": csv_bytes(checkpoints),
            "native-summary.json": (json.dumps(summary, indent=2) + "\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="create absent compact evidence; never replace it")
    args = parser.parse_args()
    evidence = HERE / "evidence"
    products = collect()
    if args.write:
        assert not any((evidence / name).exists() for name in products), "evidence already exists"
        evidence.mkdir(exist_ok=True)
        for name, data in products.items():
            with (evidence / name).open("xb") as output:
                output.write(data)
    else:
        for name, data in products.items():
            assert (evidence / name).read_bytes() == data, (name, "retained evidence mismatch")
    print(json.dumps(dict(status="written" if args.write else "verified", explicit_trials=627,
                          automatic_controls=6, repeat_events=9, extension_rounds=1)))


if __name__ == "__main__":
    main()
