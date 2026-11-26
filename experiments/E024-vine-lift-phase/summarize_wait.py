#!/usr/bin/env python3
"""Audit E024 wait-001 from existing evidence, without running an emulator.

Default mode verifies the retained summary and compact trial table.
--write creates them once, exclusively. --compact-uncommitted performs only the
authorized replacement of the original, uncommitted all-outcome JSON by hash.
Return grids, later continuations, and independent FCEUX replays are separate.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import itertools
import json
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E024"
OUT = LOCAL / "wait-001"
BRANCH, END = 7736, 8408
PARENT_SHA = "7fedceafb037e480d9cf5eca9852718223fcfadc7f130e7f135064c108cc298f"
GENERATOR_COMMIT = "5df80b1135ac6ce571248fa70304bafd83f87a10"
GENERATOR_SHA = "1c245ed36137053e37b8d10429fed830713ef80527173060996244ca06ea9cfd"
UNCOMMITTED_SUMMARY_SHA = "e23f6418737cf2900b560d1e471b382dfb142d4802c28c4ffb4f3b6e06b989dd"
STABLE = dict(world=3, level=1, area_type=2, mode=1, task=3, engine=8,
              x_page=3, x=249, x_sub=16, y=38, y_high=1, state=3,
              facing=1, speed=0, player_scroll=1, camera_page=3, camera_x=210,
              climb_timer=0, pause=0, scroll_lock=0, y_speed=0)
LIFT = dict(enemy_flag3=1, enemy_id3=39, enemy_page3=3, enemy_x3=172,
            enemy_y_high3=1, enemy_y_speed3=0, enemy_y_force3=240)
CHECKPOINT_FIELDS = [
    "frame", "world", "level", "mode", "task", "area_type", "engine",
    "state", "x_page", "x", "x_sub", "y", "y_high", "speed", "y_speed",
    "facing", "player_scroll", "camera_page", "camera_x", "scroll_amount",
    "saved_pad", "lr", "ud", "ab", "climb_timer", "enemy_flag3",
    "enemy_id3", "enemy_page3", "enemy_x3", "enemy_y3", "enemy_y_high3",
    "enemy_y_speed3", "enemy_y_force3", "enemy_y_dummy3", "platform_collision3",
    "player_bbox_left", "player_bbox_bottom", "enemy_bbox_right3", "enemy_bbox_top3",
]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def camera(row):
    return row["camera_page"] * 256 + row["camera_x"]


def xpos(row):
    return row["x_page"] * 256 + row["x"]


def active(row):
    return tuple(row[k] for k in ("world", "level", "area_type", "mode", "task", "engine", "y_high")) == (3, 1, 2, 1, 3, 8, 1)


def lift_landing(row):
    return (active(row) and row["state"] == 0 and row["enemy_flag3"] != 0
            and row["enemy_id3"] == 39 and row["enemy_y_high3"] == 1
            and row["platform_collision3"] == 3 and row["y_speed"] == 0
            and row["y"] == row["enemy_y3"] - 32)


def event(row):
    if row is None:
        return None
    return dict(frame=row["frame"], x=xpos(row), x_sub=row["x_sub"], y=row["y"],
                state=row["state"], camera=camera(row), facing=row["facing"],
                saved_scroll=row["player_scroll"], lift_y=row["enemy_y3"],
                lift_fraction=row["enemy_y_dummy3"])


def first_where(rows, predicate):
    return next((r for r in rows if predicate(r)), None)


def addresses(worker):
    result = {}
    for name, address in re.findall(r"\{'(\w+)',(0x[0-9a-f]+|[0-9]+)\}", worker):
        address = int(address, 0)
        if (name.startswith("enemy_") and name != "enemy_offset") or name == "platform_collision":
            stride = 4 if name in ("enemy_bbox_left", "enemy_bbox_top", "enemy_bbox_right", "enemy_bbox_bottom") else 1
            for slot in range(6):
                result[name + str(slot)] = address + stride * slot
        else:
            result[name] = address
    return result


def collect():
    manifest = json.loads((OUT / "run.json").read_text())
    config_path = LOCAL / "wait.json"
    config = json.loads(config_path.read_text())
    frozen_generator = subprocess.check_output([
        "git", "show", GENERATOR_COMMIT + ":experiments/E024-vine-lift-phase/generate.py"
    ], cwd=ROOT)
    assert digest(frozen_generator) == GENERATOR_SHA
    generator = {"__name__": "e024_frozen_wait_generator"}
    exec(compile(frozen_generator, "frozen_e024_generate.py", "exec"), generator)
    assert config == generator["build"]("wait")
    assert manifest["status"] == "complete"
    assert manifest["git"] == dict(commit=GENERATOR_COMMIT, dirty=False)
    assert manifest["explicit_trials"] == len(config["trials"]) == 550
    assert manifest["automatic_controls"] == 2
    assert (manifest["branch_frame"], manifest["end_frame"]) == (BRANCH, END)
    assert (OUT / "complete.txt").read_text() == "ok\n"
    parent = ROOT / "experiments/E023-vine-camera-recovery/candidates/second-step-lift.fm2"
    assert Path(manifest["movie"]) == parent and sha(parent) == PARENT_SHA
    native = ROOT / "experiments/E023-vine-camera-recovery/native"
    tools = dict(movie=parent, config=config_path,
                 rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                 runner=ROOT / "external/nesl/build/nesl", worker=native / "run.lua",
                 driver=native / "run.py")
    assert manifest["hashes"]["rom"] == "f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de"
    for name, path in tools.items():
        assert sha(path) == manifest["hashes"][name], (name, "provenance")
    for name in ("trace", "results"):
        assert sha(OUT / (name + ".csv")) == manifest[name + "_sha256"]
    harness_path = ROOT / "scripts/try_inputs.py"
    harness = module("e024_wait_harness", harness_path)
    _, movie_lines, movie_indices, movie_inputs = harness.read_movie(parent)
    job = harness.validate_config(config, movie_inputs)
    job.update(rom=str(tools["rom"]), out=str(OUT), inputs=movie_inputs)
    assert (OUT / "job.lua").read_text() == "return " + harness.lua_value(job) + "\n"
    branch_ram = bytes.fromhex((OUT / "branch-ram.hex").read_text().strip())
    assert len(branch_ram) == 2048
    field_addresses = addresses(tools["worker"].read_text())
    for field, value in dict(STABLE, **LIFT, enemy_y3=65, enemy_y_dummy3=192, y_speed=1).items():
        assert branch_ram[field_addresses[field]] == value, (field, "branch")
    with (OUT / "results.csv").open() as stream:
        results = list(csv.DictReader(stream))
    result_map = {r["id"]: r for r in results}
    trials = {t["id"]: t for t in config["trials"]}
    ordered_ids = ["baseline"] + list(trials)
    assert len(results) == len(result_map) == 551 and list(result_map) == ordered_ids
    assert result_map["baseline"]["ram_hex"] == result_map["inherited-noop"]["ram_hex"]
    outcomes, ids_seen, baseline_rows = [], [], None
    representatives = {}
    neutral_rows = 0
    area_fields = ("world", "level", "area_type", "destination", "entrance")
    initial_area = tuple(branch_ram[field_addresses[k]] for k in area_fields)
    with (OUT / "trace.csv").open() as stream:
        reader = csv.DictReader(stream)
        assert set(reader.fieldnames) == {"id", "frame"} | set(field_addresses)
        for ident, group in itertools.groupby(reader, lambda r: r["id"]):
            rows = [{k: int(v) for k, v in r.items() if k != "id"} for r in group]
            ids_seen.append(ident)
            assert [r["frame"] for r in rows] == list(range(BRANCH + 1, END + 1)), (ident, "coverage")
            if ident == "baseline":
                baseline_rows = rows
            elif ident == "inherited-noop":
                assert rows == baseline_rows, "full baseline/noop trace"
            terminal = bytes.fromhex(result_map[ident]["ram_hex"])
            assert len(terminal) == 2048
            assert all(rows[-1][k] == terminal[a] for k, a in field_addresses.items()), (ident, "terminal fields")
            for key, predicate in (("first_vine", lambda r: r["vine_count"] > 0),
                                   ("first_attach", lambda r: r["state"] == 3),
                                   ("first_large_page", lambda r: r["x_page"] > 8)):
                first = first_where(rows, predicate)
                assert result_map[ident][key] == (str(first["frame"]) if first else "")
            assert int(result_map[ident]["max_page"]) == max(r["x_page"] for r in rows)
            candidate_sha = PARENT_SHA
            if ident != "baseline":
                candidate = OUT / "candidates" / (ident + ".fm2")
                data = candidate.read_bytes()
                assert data == harness.edited_movie(movie_lines, movie_indices, trials[ident]), (ident, "exact inputs")
                candidate_sha = digest(data)
            first_landing = first_where(rows, lift_landing)
            landings = [r for i, r in enumerate(rows) if lift_landing(r) and (i == 0 or not lift_landing(rows[i - 1]))]
            area_change = first_where(rows, lambda r: tuple(r[k] for k in area_fields) != initial_area)
            engine_change = first_where(rows, lambda r: (r["mode"], r["task"], r["engine"]) != (1, 3, 8))
            auto_entry = first_where(rows, lambda r: r["engine"] == 1)
            ending = first_where(rows, lambda r: r["mode"] == 2 or r["engine"] in (4, 5))
            outcome = dict(id=ident, candidate_sha256=candidate_sha,
                           terminal_ram_sha256=digest(terminal), first_lift_landing=event(first_landing),
                           lift_landing_transitions=len(landings),
                           first_area_change_frame=area_change["frame"] if area_change else None,
                           first_nonactive_engine_frame=engine_change["frame"] if engine_change else None,
                           first_nonactive_engine=engine_change["engine"] if engine_change else None,
                           first_auto_entry_frame=auto_entry["frame"] if auto_entry else None,
                           first_ending_frame=ending["frame"] if ending else None)
            large_rows = [r for r in rows if active(r) and r["state"] == 3 and r["x_page"] > 8]
            assert len(large_rows) == 1, (ident, "one large placement")
            if ident.startswith("w"):
                wait = int(ident[1:])
                assert 0 <= wait <= 548
                wraps, previous_y = [], 65
                for r in rows[:wait]:
                    assert all(r[k] == v for k, v in dict(STABLE, **LIFT).items()), (ident, r["frame"], "neutral stability")
                    assert tuple(r[k] for k in area_fields) == initial_area
                    phase = (65 * 256 + 192 + (r["frame"] - BRANCH) * 240) % 65536
                    assert r["enemy_y3"] * 256 + r["enemy_y_dummy3"] == phase, (ident, r["frame"], "lift phase")
                    assert r["saved_pad"] == r["lr"] == r["ud"] == r["ab"] == 0
                    if r["enemy_y3"] < previous_y:
                        wraps.append(r["frame"])
                    previous_y = r["enemy_y3"]
                neutral_rows += wait
                placement, correction = rows[wait:wait + 2]
                assert large_rows == [placement]
                assert placement["frame"] == 7737 + wait
                assert (xpos(placement), placement["y"], placement["facing"], placement["player_scroll"], camera(placement)) == (2954, 38, 0, 1, 978)
                assert placement["saved_pad"] == 3
                assert active(correction) and correction["state"] in (0, 2)
                assert xpos(correction) in (979, 980), (ident, "correction position")
                assert (correction["x_sub"], camera(correction)) == (16, 979)
                assert correction["saved_pad"] == 0
                delta = camera(correction) - camera(placement)
                assert delta == 1
                assert first_landing is None or first_landing["frame"] >= correction["frame"]
                outcome.update(wait_frames=wait, neutral_wait_stable=True, neutral_lift_wrap_frames=wraps,
                               placement=event(placement), correction=event(correction), camera_correction_delta=delta)
                if wait in (292, 306, 319):
                    frames = {placement["frame"] - 1, placement["frame"], correction["frame"]}
                    assert first_landing is not None
                    frames.update((first_landing["frame"] - 1, first_landing["frame"], first_landing["frame"] + 1))
                    representatives[ident] = [{k: r[k] for k in CHECKPOINT_FIELDS} for r in rows if r["frame"] in frames]
            outcomes.append(outcome)
    assert ids_seen == ordered_ids
    waits = [r for r in outcomes if r["id"].startswith("w")]
    assert len(waits) == 549 and neutral_rows == 150426
    selected = []
    for target in (64, 80, 96):
        chosen = min((r for r in waits if r["wait_frames"] >= 273 and r["first_lift_landing"]),
                     key=lambda r: (abs(r["first_lift_landing"]["y"] - target), r["first_lift_landing"]["frame"], r["id"]))
        selected.append(dict(target_player_y=target, selection_rule="wait >=273; minimize absolute first-landing Y error, then first-landing frame, then trial ID",
                             candidate=str((OUT / "candidates" / (chosen["id"] + ".fm2")).relative_to(ROOT)),
                             **chosen, checkpoints=representatives[chosen["id"]]))
    assert [r["id"] for r in selected] == ["w292", "w306", "w319"]
    counts = dict(modified_trials=549, neutral_wait_stable=549, camera_correction_plus_one=549,
                  neutral_frame_observations=neutral_rows,
                  first_true_lift_landing=sum(r["first_lift_landing"] is not None for r in waits),
                  wait_at_least_273=sum(r["wait_frames"] >= 273 for r in waits),
                  wait_at_least_273_with_landing=sum(r["wait_frames"] >= 273 and r["first_lift_landing"] is not None for r in waits),
                  any_neutral_wait_lift_wrap=sum(bool(r["neutral_lift_wrap_frames"]) for r in waits),
                  correction_player_integer_x={str(x): sum(r["correction"]["x"] == x for r in waits) for x in (979, 980)},
                  area_change=sum(r["first_area_change_frame"] is not None for r in waits),
                  nonactive_engine=sum(r["first_nonactive_engine_frame"] is not None for r in waits),
                  auto_entry=sum(r["first_auto_entry_frame"] is not None for r in waits),
                  ending=sum(r["first_ending_frame"] is not None for r in waits))
    assert counts["first_true_lift_landing"] == 285
    table = []
    for r in outcomes:
        placement, correction, landing = r.get("placement") or {}, r.get("correction") or {}, r["first_lift_landing"] or {}
        table.append(dict(id=r["id"], wait=r.get("wait_frames", ""), trigger=placement.get("frame", ""),
                          correction_frame=correction.get("frame", ""), correction_x=correction.get("x", ""),
                          correction_camera=correction.get("camera", ""), camera_delta=r.get("camera_correction_delta", ""),
                          landing_frame=landing.get("frame", ""), landing_y=landing.get("y", ""),
                          lift_y=landing.get("lift_y", ""), lift_fraction=landing.get("lift_fraction", ""),
                          landings=r["lift_landing_transitions"], nonactive_frame=r["first_nonactive_engine_frame"],
                          nonactive_engine=r["first_nonactive_engine"], area_field_change_frame=r["first_area_change_frame"],
                          wait_wraps=";".join(map(str, r.get("neutral_lift_wrap_frames", []))),
                          candidate_sha256=r["candidate_sha256"]))
    output = io.StringIO(newline="")
    writer = csv.DictWriter(output, fieldnames=list(table[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(table)
    trial_bytes = output.getvalue().encode()
    summary = dict(
        experiment="E024", scope="Only wait-001: 549 modified waits plus inherited-noop; return grids and replay observations are separate.",
        explicit_trials=550, inherited_noops=1, automatic_controls=2,
        logged_trace_groups=551, logged_trace_frames=551 * (END - BRANCH),
        branch_frame=BRANCH, end_frame=END, counts=counts,
        local_only_source=str(OUT.relative_to(ROOT)), manifest=manifest,
        provenance=dict(generator_commit=GENERATOR_COMMIT, frozen_generator_sha256=GENERATOR_SHA,
                        summarizer_sha256=sha(Path(__file__)), harness_sha256=sha(harness_path),
                        manifest_sha256=sha(OUT / "run.json"), job_sha256=sha(OUT / "job.lua"),
                        branch_ram_sha256=digest(branch_ram)),
        checks=dict(config_matches_frozen_pretrial_generator=True, source_input_and_output_hashes=True,
                    complete_ordered_trace_coverage=True, exact_candidate_inputs=True,
                    terminal_trace_fields_match_all_result_ram_observations=True,
                    full_baseline_noop_trace_equal=True, baseline_noop_terminal_ram_equal=True,
                    restored_baseline="Pinned worker asserts restored framecounter and branch RAM before each trial, then full final RAM equality on an unlogged replay before complete.txt.",
                    neutral_attachment_and_camera_stable=True, neutral_lift_phase_exact=True),
        definitions=dict(
            first_lift_landing="world3 level1 area_type2 mode1 task3 engine8 y_high1 state0, active slot3 ID39 enemy_y_high3=1 platform_collision3=3, y_speed0, player_y=lift_y-32; first row after correction satisfying all fields",
            lift_phase="During neutral waiting only: (65*256+192+elapsed_frames*240) mod65536 equals enemy_y3*256+enemy_y_dummy3; exact phase period4096 active frames, Y-byte wrap intervals273/274 frames.",
            camera_correction="Immediate next frame after sole large placement; camera979 minus camera978 =1, independently of later ordinary movement.",
            area_change="Any change to world, level, area_type, destination, entrance; engine/mode/task changes are separately counted.",
            limits="A missing landing means none observed by8408. Waiting here is before the second correction; it changes the launch phase for a later return/third-step attempt, and does not itself demonstrate a third step."),
        selected=selected,
        control_outcomes=[r for r in outcomes if r["id"] in ("baseline", "inherited-noop")],
        representative_outcomes=[r for r in waits if r["id"] in ("w000", "w273", "w548")],
        trial_table=dict(path="evidence/wait-trials.csv", rows=len(table), sha256=digest(trial_bytes),
                         nonactive_engine="6=PlayerLoseLife, 11=PlayerDeath; blanks mean no event within the horizon",
                         correction_x="Integer part; every modified correction has fractional x=16/256",
                         provenance="Every full candidate was compared byte-for-byte with parent+declared edits; full terminal RAM remains in hashed local results.csv"),
        retention_note="The original uncommitted 698938-byte all-outcome JSON was compacted by request; its SHA256 was " + UNCOMMITTED_SUMMARY_SHA + ". Full traces and RAM remain local.")
    print(json.dumps(dict(counts=counts, selected=[dict(id=r["id"], landing=r["first_lift_landing"]) for r in selected])), flush=True)
    files = {"wait-summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
             "wait-trials.csv": trial_bytes}
    assert sum(map(len, files.values())) < 150000, "compact evidence size bound"
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--compact-uncommitted", action="store_true")
    args = parser.parse_args()
    assert not (args.write and args.compact_uncommitted)
    files = collect()
    destination = HERE / "evidence"
    if args.compact_uncommitted:
        assert sha(destination / "wait-summary.json") == UNCOMMITTED_SUMMARY_SHA
        assert not (destination / "wait-trials.csv").exists()
        (destination / "wait-summary.json").write_bytes(files["wait-summary.json"])
        with (destination / "wait-trials.csv").open("xb") as stream:
            stream.write(files["wait-trials.csv"])
    elif args.write:
        assert not any((destination / name).exists() for name in files), "evidence already exists"
        destination.mkdir(exist_ok=True)
        for name, data in files.items():
            with (destination / name).open("xb") as stream:
                stream.write(data)
    else:
        for name, data in files.items():
            assert (destination / name).read_bytes() == data, (name, "retained wait evidence mismatch")
    print("written" if args.write or args.compact_uncommitted else "verified", destination.relative_to(ROOT))


if __name__ == "__main__":
    main()
