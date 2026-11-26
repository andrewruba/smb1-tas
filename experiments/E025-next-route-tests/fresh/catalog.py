#!/usr/bin/env python3
"""Recompute E025 fresh-lead evidence from immutable local observations/trials.

Default/--check compares retained evidence; --write creates it once. No emulator
is launched and no input/movie/source file is changed.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / "local/experiments/E025"
RUNS = [("r000", "fresh-r000-001", "observe.py"),
        ("slot3", "fresh-slot3-002", "observe.py"),
        ("direct", "fresh-direct-002", "observe.py"),
        ("closest", "fresh-coin-fceux-001", "coin_verify.py")]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    obj = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(obj)
    return obj


def read_csv(path, text_fields=()):
    with path.open() as stream:
        return [{k: v if k in text_fields else int(v) for k, v in r.items()} for r in csv.DictReader(stream)]


def xpos(row):
    return 256 * row["x_page"] + row["x"] + row["x_sub"] / 256


def camera(row):
    return 256 * row["camera_page"] + row["camera_x"]


def signed(value):
    return value - 256 if value >= 128 else value


def snapshot(row):
    return dict(frame=row["frame"], x=xpos(row), y=row["y"], state=row["state"],
                speed_raw=row["speed"], speed_signed=signed(row["speed"]), force=row["force"],
                camera=camera(row), side_timer=row["side_timer"], engine=row["engine"])


def slots(row):
    return [dict(slot=i, flag=row[f"enemy_flag{i}"], id=row[f"enemy_id{i}"],
                 state=row[f"enemy_state{i}"], x=256 * row[f"enemy_page{i}"] + row[f"enemy_x{i}"],
                 y=row[f"enemy_y{i}"], y_high=row[f"enemy_y_high{i}"]) for i in range(6)]


def occupied(row):
    return sum(row[f"enemy_flag{i}"] != 0 for i in range(5))


def collect():
    harness = module("e025_fresh_harness", ROOT / "scripts/try_inputs.py")
    observer = module("e025_fresh_observer", HERE / "observe.py")
    verifier = module("e025_fresh_verifier", HERE / "coin_verify.py")
    generator = module("e025_coin_generator", HERE / "coin_generate.py")
    traces, event_maps, manifests, movie_inputs = {}, {}, [], {}
    for case, folder, driver in RUNS:
        out = LOCAL / folder
        m = json.loads((out / "validation.json").read_text())
        movie_name, end, expected = (verifier.CASES if case == "closest" else observer.CASES)[case]
        movie = ROOT / movie_name
        assert m["status"] == "complete" and (out / "complete.txt").read_text() == "ok\n"
        assert m["case"] == case and m["end_frame"] == end and m["input_interventions"] == 0
        assert sha(movie) == m["hashes"]["movie"] == expected
        assert sha(HERE / driver) == m["hashes"]["driver"]
        assert sha(HERE / "observe.lua") == m["hashes"]["worker"]
        assert sha(Path(m["command"][0])) == m["hashes"]["emulator"]
        assert sha(ROOT / "roms/Super Mario Bros. (Japan, USA).nes") == m["hashes"]["rom"] == harness.ROM_SHA256
        assert sha(ROOT / "external/smb1-disassembly/src/prg.asm") == m["hashes"]["game_source"]
        assert sha(ROOT / "local/reference/smb1-disassembly/smb1.lst") == m["hashes"]["game_listing"]
        assert m["settings"] == dict(PAL=0, NewPPU=0)
        for filename, expected_hash in m["output_sha256"].items():
            assert sha(out / filename) == expected_hash
        rows = read_csv(out / "trace.csv")
        assert [r["frame"] for r in rows] == list(range(1, end + 1))
        traces[case] = rows
        event_maps[case] = read_csv(out / "events.csv", ("site",))
        _, _, _, movie_inputs[case] = harness.read_movie(movie)
        manifests.append(dict(case=case, local_run=str(out.relative_to(ROOT)),
                              manifest_sha256=sha(out / "validation.json"), manifest=m,
                              all_hashes_and_complete_trace_checked=True))
    assert manifests[0]["manifest"]["internal_axe_frame"] == 17867
    prefix_checks = []
    for case in ("slot3", "direct", "closest"):
        first = next(i + 1 for i, (a, b) in enumerate(zip(movie_inputs["r000"], movie_inputs[case])) if a != b)
        assert traces[case][:first - 1] == traces["r000"][:first - 1], (case, "unchanged prefix mismatch")
        prefix_checks.append(dict(case=case, first_changed_input=first, identical_observed_prefix_frames=first - 1))

    castle = []
    for case in ("r000", "slot3", "direct"):
        events = event_maps[case]
        calls = [r for r in events if r["site"] == "castle_slot_return" and r["world"] == 7 and r["level"] in (1, 2)]
        for call in calls:
            after = next(r for r in events if r["frame"] == call["frame"] and r["site"] == "castle_star_created")
            window = [r for r in traces[case] if r["visit"] == call["visit"] and call["frame"] - 120 <= r["frame"] < call["frame"]]
            assert after["enemy_id5"] == call["enemy_id5"] == 48
            castle.append(dict(case=case, world=8, level=call["level"] + 1, frame=call["frame"],
                returned_x=call["cpu_x"], returned_carry=call["cpu_p"] & 1,
                ordinary_slots_before=occupied(call), ordinary_slots_after=occupied(after),
                before=snapshot(call), slots_before=slots(call), slots_after=slots(after),
                ordinary_occupancy_max_previous120=max(map(occupied, window), default=0),
                pole_flag_replaced=False))
    assert [(r["case"], r["level"], r["ordinary_slots_before"]) for r in castle] == [("r000", 2, 3), ("r000", 3, 0), ("direct", 2, 3)]
    direct_context = []
    for frame in (12250, 12269, 12270, 12309):
        row = traces["direct"][frame - 1]
        direct_context.append(dict(frame=frame, player=snapshot(row), ordinary_occupied=occupied(row),
                                   slots=slots(row), slot4_speed_raw=row["enemy_speed4"],
                                   slot4_direction=row["enemy_dir4"]))
    assert [r["ordinary_occupied"] for r in direct_context] == [4, 4, 3, 4]  # final row includes the new star
    assert traces["direct"][12269 - 1]["enemy_id4"] == 2
    assert traces["direct"][12270 - 1]["enemy_flag4"] == 0
    srows = [r for r in traces["slot3"] if r["world"] == 7 and r["level"] == 1 and r["mode"] == 1 and r["task"] == 3]
    first_death = next(r for r in srows if r["engine"] == 6)
    early = [r for r in srows if r["frame"] < first_death["frame"]]
    slot3_limit = dict(castle_call_observed=False, first_death=snapshot(first_death),
                      max_camera_before_death=max(map(camera, early)),
                      occupancy_at12223=occupied(traces["slot3"][12223 - 1]),
                      slots_at12223=slots(traces["slot3"][12223 - 1]),
                      prior_verified_horizon=12300,
                      interpretation="Earlier four-slot occupancy is not a castle-load setup. The inherited continuation stalls and dies; the existing movie's tie refers to Bill timing.")
    slot5_changes = []
    for case in ("r000", "slot3", "direct"):
        slot5_changes.extend(dict(case=case, frame=r["frame"], world=r["world"] + 1, level=r["level"] + 1,
                                 site=r["site"], flag5=r["enemy_flag5"], id5=r["enemy_id5"],
                                 x5=256 * r["enemy_page5"] + r["enemy_x5"], y5=r["enemy_y5"])
                             for r in event_maps[case] if r["world"] == 7 and r["level"] in (1, 2) and
                             r["site"] in ("slot5_after_frame_change", "pole_flag_created", "castle_star_created", "pole_slide_missing_flag"))

    columns = read_csv(LOCAL / "fresh-r000-001/columns.csv", ("tiles_hex",))
    maps, scene = defaultdict(dict), {}
    for row in columns:
        data = bytes.fromhex(row["tiles_hex"])
        assert len(data) == 13 and row["world_column"] % 32 == row["buffer_column"]
        visit, col = row["visit"], row["world_column"]
        scene[visit] = dict(world=row["world"] + 1, level=row["level"] + 1, area_type=row["area_type"])
        for y, value in enumerate(data):
            maps[visit][col, y] = value
    map_catalog = []
    for visit, cells in sorted(maps.items()):
        locations = []
        for (col, y), value in sorted(cells.items()):
            if value not in (194, 195):
                continue
            ns = [cells.get((col + dx, y + dy)) for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
            if any(v not in (None, 0, 194, 195) for v in ns):
                locations.append(dict(x=col * 16, y=32 + y * 16, tile=value, neighbors_L_R_U_D=ns))
        map_catalog.append(dict(visit=visit, **scene[visit], rendered_columns=len(cells) // 13,
                                coin_tiles=sum(v in (194, 195) for v in cells.values()),
                                coins_with_nonempty_noncoin_cardinal_neighbor=locations))
    coin_rows = read_csv(LOCAL / "fresh-r000-001/coins.csv", ("phase",))
    before = [r for r in coin_rows if r["phase"] == "before"]
    after = [r for r in coin_rows if r["phase"] == "after"]
    assert len(before) == len(after) == 71
    assert [r["frame"] for r in before] == [r["frame"] for r in after]
    assert all(all(r[k] == 0 for k in ("foot_after", "side_after", "land_after", "impede_after")) for r in after)
    coin_compact = [dict(frame=r["frame"], visit=r["visit"], world=r["world"] + 1, level=r["level"] + 1,
                         probe_index=r["probe_index"], player_x=r["player_x"] + r["x_sub"] / 256,
                         player_y=r["player_y"], sampled_x=r["probe_x"], sampled_y=r["probe_y"],
                         probes_head_feet_sides=[r[f"probe{i}"] for i in range(7)]) for r in before]

    out = LOCAL / "fresh-coin-001"
    manifest = json.loads((out / "run.json").read_text())
    config_path = HERE / "coin-config.json"
    config = json.loads(config_path.read_text())
    assert config == generator.build()
    assert manifest["status"] == "complete" and (out / "complete.txt").read_text() == "ok\n"
    assert manifest["explicit_trials"] == 17 and manifest["automatic_controls"] == 2
    native_tools = dict(movie=ROOT / "movies/reference/happylee-smb-warps-1715M.fm2",
        rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes", runner=ROOT / "external/nesl/build/nesl",
        driver=HERE / "coin_native.py", worker=HERE / "coin_native.lua", config=config_path)
    for key, path in native_tools.items():
        assert sha(path) == manifest["hashes"][key]
    for key in ("trace", "results"):
        assert sha(out / (key + ".csv")) == manifest[key + "_sha256"]
    _, lines, indices, inputs = harness.read_movie(native_tools["movie"])
    job = harness.validate_config(config, inputs)
    job.update(rom=str(native_tools["rom"]), out=str(out), inputs=inputs)
    assert (out / "job.lua").read_text() == "return " + harness.lua_value(job) + "\n"
    native = defaultdict(list)
    for row in read_csv(out / "trace.csv", ("id",)):
        ident = row.pop("id")
        native[ident].append(row)
    results = list(csv.DictReader((out / "results.csv").open()))
    expected_ids = ["baseline"] + [t["id"] for t in config["trials"]]
    assert list(native) == [r["id"] for r in results] == expected_ids
    ram = {r["id"]: bytes.fromhex(r["ram_hex"]) for r in results}
    assert all(len(v) == 2048 for v in ram.values())
    assert ram["baseline"] == ram["inherited-noop"] == ram["j6771-h4"]
    assert native["baseline"] == native["inherited-noop"] == native["j6771-h4"]
    trials, hashes = [], []
    for trial in config["trials"]:
        ident = trial["id"]
        candidate = out / "candidates" / (ident + ".fm2")
        assert candidate.read_bytes() == harness.edited_movie(lines, indices, trial)
        rows = native[ident]
        assert [r["frame"] for r in rows] == list(range(6770, 6844))
        assert all((r["world"], r["level"], r["area_type"], r["mode"], r["task"], r["engine"], r["y_high"]) == (3, 1, 2, 1, 3, 8, 1) for r in rows)
        coin = next(r for r in rows if r["corner_coin"] != 194)
        eject = next(r for r in rows if r["side_timer"] == 16)
        assert coin["corner_coin"] == 0 and eject["frame"] == 6785 and eject["speed"] == 0
        gate = coin["frame"] <= eject["frame"] and signed(coin["speed"]) >= 25
        assert not gate
        movie_hash = sha(candidate); hashes.append(movie_hash)
        trials.append(dict(id=ident, movie_sha256=movie_hash,
                           terminal_ram_sha256=hashlib.sha256(ram[ident]).hexdigest(),
                           first_ejection=snapshot(eject), corner_coin_disappearance=snapshot(coin),
                           end=snapshot(rows[-1]), gate_passed=gate))
    assert len(set(hashes)) == 16
    retained = HERE / "candidates/j6770-h1.fm2"
    assert retained.read_bytes() == (out / "candidates/j6770-h1.fm2").read_bytes()
    comparisons = []
    for native_id, fceux_id in (("baseline", "r000"), ("j6770-h1", "closest")):
        common = sorted(set(native[native_id][0]) & set(traces[fceux_id][0]) - {"frame"})
        for row in native[native_id]:
            fceux = traces[fceux_id][row["frame"] - 1]
            assert all(row[k] == fceux[k] for k in common), (native_id, row["frame"], "native/FCEUX")
        comparisons.append(dict(native_id=native_id, fceux_case=fceux_id, frames=74,
                                 common_ram_fields=len(common), field_names=common, all_equal=True))
    negative_coin = read_csv(LOCAL / "fresh-coin-fceux-001/coins.csv", ("phase",))
    selected_negative = [r for r in negative_coin if r["frame"] == 6786]
    assert len(selected_negative) == 2 and all(r["metatile"] == 194 for r in selected_negative)
    assert all(r[k] == 0 for r in selected_negative for k in ("foot_after", "side_after", "land_after", "impede_after"))
    e017_path = ROOT / "local/experiments/E017/physics-camera-nine-001/trace.csv"
    e017_row = next(r for r in read_csv(e017_path) if r["frame"] == 6843)
    assert xpos(e017_row) == 558.9375 and e017_row["x_speed"] == 40 and e017_row["y"] == 112
    failed = []
    for name in ("fresh-slot3-001", "fresh-direct-001"):
        path = LOCAL / name
        m = json.loads((path / "validation.json").read_text())
        assert m["status"] == "failed" and "timed out" in m["error"]
        assert all(p.stat().st_size == 0 for p in path.glob("*.csv"))
        failed.append(dict(local_run=str(path.relative_to(ROOT)), manifest_sha256=sha(path / "validation.json"),
                           status="timed_out_with_empty_csv", input_trials=0,
                           interpretation="Unchanged isolated serial retry succeeded; no observer bug established."))
    return dict(experiment="E025", arm="fresh", input_trials=17, distinct_trial_movies=16,
        changed_movies=15, explicit_baseline_input_entries=2, automatic_native_controls=2,
        successful_original_start_observations=4, failed_observations=failed,
        provenance=dict(catalog_sha256=sha(Path(__file__)), observation_runs=manifests,
                        unchanged_prefix_checks=prefix_checks),
        castle=dict(calls=castle, slot5_events=slot5_changes, slot3_inherited_continuation=slot3_limit,
                    direct_four_slot_context=direct_context,
                    direct_four_slot_interpretation="Last four-slot stretch12250–12269 ends when slot4 Buzzy clears12270, X3030/camera3104. Source10168–10196 gives camera−73 for ID2 because CPY Piranha leaves carry0, consistent with cutoff3031. No erase-instruction hook was recorded, so cause is source-supported inference. Exact castle return12309 still has slots3 and4 empty; the after-frame snapshot already contains the new star in slot3. Keeping this Buzzy alone would still leave a separate missing fifth object.",
                    input_trial_gate_passed=False, input_trials=0,
                    limitation="Three existing histories; no claim that all slot-manipulation routes are impossible."),
        coins=dict(rendered_column_records=len(columns), rendered_maps=map_catalog,
                   map_scope="Actual collision-buffer columns at rendering time, grouped by area initialization visit. Pending AreaPointer is not treated as a stable loaded-area identity. Nonempty adjacency alone is not useful collision geometry.",
                   actual_collection_events=71, all_later_collision_counters_zero=True,
                   collections=coin_compact,
                   decisive_baseline_coin=[r for r in coin_rows if r["frame"] == 6788],
                   baseline_context=[snapshot(traces["r000"][f - 1]) for f in range(6783, 6791)]),
        pilot=dict(manifest=manifest, manifest_sha256=sha(out / "run.json"),
                   config_sha256=sha(config_path), generator_sha256=sha(HERE / "coin_generate.py"),
                   job_sha256=sha(out / "job.lua"), branch_ram_sha256=sha(out / "branch-ram.hex"),
                   checks=dict(config_generator_equal=True, all_input_and_tool_hashes=True,
                               all_exports_equal_declared_edits=True, complete_trace_coverage=True,
                               full_baseline_noop_and_grid_baseline_trace_equal=True,
                               full_baseline_noop_and_grid_baseline_terminal_ram_equal=True,
                               restored_baseline_control_passed=True),
                   outcomes=trials, gate_passes=0, repair_entries=0,
                   comparison_6843=dict(r000=snapshot(traces["r000"][6843 - 1]),
                       e017_nine_frame_route=dict(x=xpos(e017_row), y=e017_row["y"],
                                                 speed=e017_row["x_speed"], camera=camera(e017_row)),
                       e017_reference_trace_sha256=sha(e017_path)),
                   original_start_crosschecks=comparisons,
                   selected_negative_coin=selected_negative,
                   prior_hop_bound=[snapshot(traces["r000"][f - 1]) for f in (6768, 6769)],
                   conclusion="Every candidate ejects at6785 before the coin is collected. Closest contactY157 is below the required numericalY160. All15 changed movies are behind both R000 and E017 at6843; no repair family earned."),
        timing=dict(full_run_gain_verified=False, baseline_displayed_finish=17868,
                    observations_are_not_changed_movie_timing_gains=True))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--write", action="store_true")
    group.add_argument("--check", action="store_true")
    args = parser.parse_args()
    result = collect()
    data = (json.dumps(result, indent=2) + "\n").encode()
    path = HERE / "evidence/summary.json"
    if args.write:
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as stream:
            stream.write(data)
    else:
        assert path.read_bytes() == data, "retained evidence differs"
    print(json.dumps(dict(status="written" if args.write else "verified", bytes=len(data),
                          explicit_entries=17, castle_gate=False, coin_gate_passes=0,
                          independent_negative_replay=True)))


if __name__ == "__main__":
    main()
