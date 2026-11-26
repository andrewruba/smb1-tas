#!/usr/bin/env python3
"""Audit the five E023 finite grids without running an emulator.

Default mode checks retained compact evidence against the local full runs.
--write creates absent native-* evidence files once; it never replaces them.
Beam searches and independent FCEUX replays are catalogued separately.
"""
import argparse
import csv
import hashlib
import importlib.util
import io
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E023"
GENERATOR_COMMIT = "88b86357f681b7a744c219985343b517c85fd82b"
GENERATOR_SHA256 = "606f3d36aa7d5b48077a2661ca8c3c75e8e356b0bb26516892b14b056438c63b"
ROM_SHA256 = "f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de"
RUNS = [
    ("height", 7556, 7716, 175, "848b6eb01c9b82a91be6a8d3ddd270cd445fca915f21484b99b0d9d61ce94e98"),
    ("lift", 7581, 7901, 859, "848b6eb01c9b82a91be6a8d3ddd270cd445fca915f21484b99b0d9d61ce94e98"),
    ("early", 7559, 7879, 859, "3124242919bd578fc737d93a90f50bb3994a4fba9b27de8f0e4758863b09ae05"),
    ("middle", 7566, 7886, 859, "eb1fa48849d11bdb57613fedffbe2e3a743fcbfade94ded91402fd982a7385aa"),
    ("high", 7574, 7894, 859, "477b42caabb941612820537c1983337b8e756318898c4bdaac984982af9b4c5e"),
]
CHECKPOINT_FIELDS = [
    "frame", "world", "level", "mode", "task", "area_type", "engine", "state",
    "x_page", "x", "x_sub", "y", "y_high", "speed", "y_speed", "facing",
    "camera_page", "camera_x", "player_scroll", "scroll_amount", "pos_for_scroll",
    "climb_timer", "saved_pad", "previous_ab", "side_timer", "enemy_flag3",
    "enemy_id3", "enemy_page3", "enemy_x3", "enemy_y3", "enemy_y_high3",
    "platform_collision3", "player_bbox_left", "player_bbox_bottom",
    "enemy_bbox_right3", "enemy_bbox_top3",
]
REPRESENTATIVES = {
    "height": {"w0-neutral1-lr", "w0-up8-lrud", "w0-up16-lrud", "inherited-noop"},
    "lift": {"d12-j44-h40-rb", "d20-j40-h40-rb", "inherited-noop"},
    "early": {"d12-j36-h40-rb", "d12-j36-h40-r", "d8-j32-h40-r"},
    "middle": {"d0-j40-h40-r", "inherited-noop"},
    "high": {"d0-j40-h40-r", "inherited-noop"},
}


def sha(path):
    result = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def same_area(row):
    return tuple(row[k] for k in ("world", "level", "area_type", "mode", "task")) == (3, 1, 2, 1, 3)


def active(row):
    return same_area(row) and row["engine"] == 8 and row["y_high"] == 1


def xpos(row):
    return row["x_page"] * 256 + row["x"]


def camera(row):
    return row["camera_page"] * 256 + row["camera_x"]


def lift_landing(row):
    return (active(row) and row["state"] == 0 and row["enemy_flag3"] != 0
            and row["enemy_id3"] == 0x27 and row["enemy_y_high3"] == 1
            and row["platform_collision3"] == 3 and row["y"] == row["enemy_y3"] - 32
            and row["y_speed"] == 0)


def foothold(row):
    return active(row) and row["state"] == 0 and 1024 <= xpos(row) <= 1088 and row["y"] <= 112


def normal_vine(row):
    return (active(row) and row["state"] == 3 and row["vine_count"] > 0
            and xpos(row) in (1017, 1031) and row["facing"] in (1, 2))


def large(row):
    return active(row) and row["state"] == 3 and row["x_page"] > 8


def first_where(rows, predicate):
    return next((row for row in rows if predicate(row)), None)


def transitions(rows, predicate):
    return [row for i, row in enumerate(rows) if predicate(row) and (i == 0 or not predicate(rows[i - 1]))]


def compact_event(row):
    if row is None:
        return None
    return {"frame": row["frame"], "x": xpos(row), "y": row["y"],
            "camera": camera(row), "state": row["state"], "speed": row["speed"],
            "facing": row["facing"], "lift_y": row["enemy_y3"]}


def csv_bytes(rows):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def collect():
    assert sha(HERE / "generate.py") == GENERATOR_SHA256
    generator = module("e023_generator", HERE / "generate.py")
    harness = module("e023_harness", ROOT / "scripts/try_inputs.py")
    tool_paths = dict(rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                      runner=ROOT / "external/nesl/build/nesl",
                      worker=HERE / "native/run.lua", driver=HERE / "native/run.py")
    assert sha(tool_paths["rom"]) == ROM_SHA256
    screening, checkpoints, run_catalog = [], [], []
    count_explicit = count_controls = 0

    def add_checkpoints(family, ident, rows, frame, role):
        for delta, suffix in ((-1, "before"), (0, "event"), (1, "after")):
            index = frame + delta - rows[0]["frame"]
            if 0 <= index < len(rows):
                row = rows[index]
                checkpoints.append(dict(family=family, id=ident, event=role,
                                        relative=suffix, **{k: row[k] for k in CHECKPOINT_FIELDS}))

    for family, branch, end, expected_count, parent_hash in RUNS:
        out = LOCAL / (family + "-001")
        manifest = json.loads((out / "run.json").read_text())
        config_path = LOCAL / (family + ".json")
        config = json.loads(config_path.read_text())
        assert config == generator.build(family), (family, "config/generator")
        assert (config["branch_frame"], config["end_frame"]) == (branch, end)
        assert manifest["status"] == "complete"
        assert manifest["explicit_trials"] == len(config["trials"]) == expected_count
        assert manifest["automatic_controls"] == 2
        assert (manifest["branch_frame"], manifest["end_frame"]) == (branch, end)
        assert (out / "complete.txt").read_text() == "ok\n"
        parent = Path(manifest["movie"])
        assert sha(parent) == parent_hash
        for name, path in dict(tool_paths, movie=parent, config=config_path).items():
            assert sha(path) == manifest["hashes"][name], (family, name, "hash")
        for name in ("results", "trace"):
            assert sha(out / (name + ".csv")) == manifest[name + "_sha256"]

        _, movie_lines, movie_indices, movie_inputs = harness.read_movie(parent)
        job = harness.validate_config(config, movie_inputs)
        job.update(rom=str(tool_paths["rom"]), out=str(out), inputs=movie_inputs)
        assert (out / "job.lua").read_text() == "return " + harness.lua_value(job) + "\n"
        branch_ram = bytes.fromhex((out / "branch-ram.hex").read_text().strip())
        assert len(branch_ram) == 2048
        with (out / "results.csv").open() as stream:
            results = list(csv.DictReader(stream))
        result_map = {row["id"]: row for row in results}
        trial_ids = [trial["id"] for trial in config["trials"]]
        trial_map = {trial["id"]: trial for trial in config["trials"]}
        assert list(result_map) == ["baseline"] + trial_ids
        assert len(result_map) == expected_count + 1
        assert result_map["baseline"]["ram_hex"] == result_map["inherited-noop"]["ram_hex"]

        summaries, ids_seen, baseline_rows = [], [], None
        frame_range = list(range(branch + 1, end + 1))
        with (out / "trace.csv").open() as stream:
            for ident, group in itertools.groupby(csv.DictReader(stream), lambda row: row["id"]):
                rows = [{key: int(value) for key, value in row.items() if key != "id"} for row in group]
                ids_seen.append(ident)
                assert [row["frame"] for row in rows] == frame_range, (family, ident, "coverage")
                if ident == "baseline":
                    baseline_rows = rows
                elif ident == "inherited-noop":
                    assert rows == baseline_rows, (family, "baseline/noop trace")
                is_explicit = ident != "baseline"
                movie_hash = parent_hash
                if is_explicit:
                    candidate_bytes = (out / "candidates" / (ident + ".fm2")).read_bytes()
                    assert candidate_bytes == harness.edited_movie(movie_lines, movie_indices, trial_map[ident])
                    movie_hash = digest(candidate_bytes)
                terminal_ram = bytes.fromhex(result_map[ident]["ram_hex"])
                assert len(terminal_ram) == 2048

                landings = transitions(rows, lift_landing)
                platforms = [row for row in rows if lift_landing(row)]
                footholds = [row for row in rows if foothold(row)]
                vines = [row for row in rows if normal_vine(row)]
                large_events = []
                for i, row in enumerate(rows):
                    if not large(row):
                        continue
                    assert i + 1 < len(rows), (family, ident, "large at horizon")
                    following = rows[i + 1]
                    corrected = active(following) and xpos(following) == camera(following)
                    event = dict(frame=row["frame"], player_x=xpos(row), y=row["y"], facing=row["facing"],
                                 camera_at_placement=camera(row), correction_frame=following["frame"],
                                 corrected=corrected, camera_after=camera(following),
                                 camera_delta=camera(following) - camera(row))
                    large_events.append(event)
                    if is_explicit:
                        add_checkpoints(family, ident, rows, row["frame"], "large_placement")
                autoclimb = first_where(rows, lambda r: same_area(r) and r["engine"] == 1)
                ending = first_where(rows, lambda r: (r["world"], r["level"]) == (3, 1) and
                                     ((r["mode"] == 1 and r["engine"] in (4, 5)) or r["mode"] == 2))
                next_level = first_where(rows, lambda r: (r["mode"], r["task"], r["engine"]) == (1, 3, 8)
                                        and (r["world"], r["level"]) != (3, 1))
                first_landing = landings[0] if landings else None
                first_foothold = footholds[0] if footholds else None
                if ident in REPRESENTATIVES[family] and first_landing:
                    add_checkpoints(family, ident, rows, first_landing["frame"], "first_lift_landing")
                if first_foothold and is_explicit:
                    add_checkpoints(family, ident, rows, first_foothold["frame"], "first_high_foothold")
                counts = dict(lift_landing=bool(landings), foothold=bool(footholds), normal_vine=bool(vines),
                              large=bool(large_events), auto_climb=autoclimb is not None,
                              ending=ending is not None, next_level=next_level is not None)
                summaries.append(dict(id=ident, explicit=is_explicit, modified=ident not in ("baseline", "inherited-noop"),
                                      counts=counts, large_events=large_events,
                                      first_landing=compact_event(first_landing),
                                      first_foothold=compact_event(first_foothold)))
                screening.append(dict(
                    family=family, id=ident, kind="explicit_trial" if is_explicit else "automatic_direct_baseline",
                    branch_frame=branch, end_frame=end, trace_frames=len(rows),
                    lift_landings=len(landings), lift_grounded_frames=len(platforms),
                    first_lift_frame=first_landing["frame"] if first_landing else "",
                    first_lift_player_x=xpos(first_landing) if first_landing else "",
                    first_lift_player_y=first_landing["y"] if first_landing else "",
                    first_lift_y=first_landing["enemy_y3"] if first_landing else "",
                    foothold_frames=len(footholds), first_foothold_frame=first_foothold["frame"] if first_foothold else "",
                    first_foothold_x=xpos(first_foothold) if first_foothold else "",
                    first_foothold_y=first_foothold["y"] if first_foothold else "",
                    normal_vine_frames=len(vines), first_normal_vine_frame=vines[0]["frame"] if vines else "",
                    large_events=len(large_events), large_frames=";".join(str(e["frame"]) for e in large_events),
                    placement_heights=";".join(str(e["y"]) for e in large_events),
                    correction_camera_deltas=";".join(str(e["camera_delta"]) for e in large_events),
                    first_auto_climb_frame=autoclimb["frame"] if autoclimb else "",
                    first_ending_frame=ending["frame"] if ending else "",
                    first_next_level_frame=next_level["frame"] if next_level else "",
                    max_camera_including_ordinary_motion=max([camera(r) for r in rows if active(r)], default=""),
                    movie_sha256=movie_hash, terminal_ram_sha256=digest(terminal_ram)))
        assert ids_seen == ["baseline"] + trial_ids, (family, "ordered IDs")
        count_explicit += expected_count
        count_controls += 2
        keys = list(summaries[0]["counts"])
        tallies = {kind: {key: sum(s["counts"][key] for s in summaries if s[kind]) for key in keys}
                   for kind in ("explicit", "modified")}
        events_explicit = [dict(id=s["id"], **e) for s in summaries if s["explicit"] for e in s["large_events"]]
        foothold_catalog = [dict(id=s["id"], **s["first_foothold"]) for s in summaries
                            if s["explicit"] and s["first_foothold"]]
        run_catalog.append(dict(
            family=family, local_only_source=str(out.relative_to(ROOT)), config=str(config_path.relative_to(ROOT)),
            manifest=manifest, manifest_sha256=sha(out / "run.json"), job_sha256=sha(out / "job.lua"),
            branch_ram_sha256=digest(branch_ram), counts=tallies,
            explicit_large_events=events_explicit, explicit_footholds=foothold_catalog,
            baseline_summary=summaries[0],
            checks=dict(config_matches_generator=True, manifest_and_input_hashes=True,
                        generated_job_matches=True, every_candidate_exactly_matches_declared_edits=True,
                        complete_trace_coverage=True, baseline_noop_full_trace_equal=True,
                        baseline_noop_terminal_ram_equal=True,
                        restored_baseline="worker assertion before complete.txt; repeat trace not separately logged")))
        print(json.dumps(dict(family=family, explicit=expected_count, counts=tallies)), flush=True)

    assert count_explicit == 3611 and count_controls == 10
    assert len(screening) == 3616
    summary = dict(
        experiment="E023", scope="Only five finite input grids; beam branches and FCEUX replays are separate.",
        explicit_trials=count_explicit, modified_trials=3606, inherited_noops=5,
        automatic_controls=count_controls, automatic_direct_baselines=5, unlogged_restoration_controls=5,
        screening_rows=len(screening), checkpoint_rows=len(checkpoints),
        generator_provenance=dict(commit=GENERATOR_COMMIT, sha256=GENERATOR_SHA256),
        summarizer_sha256=sha(Path(__file__)), runs=run_catalog,
        predicates=dict(
            active="world3, level1, area_type2, mode1, task3, engine8, y_high1",
            lift_landing="active, state0, slot3 active ID39, enemy_y_high3=1, platform_collision3=3, player_y=enemy_y3-32, y_speed0; count transitions into predicate",
            high_foothold="active, state0, worldX1024..1088, Y<=112",
            normal_vine="active, state3, vine_count>0, worldX1017/1031, facing1/2; initial attachment in height family is not a recovered contact",
            large="active, state3, player_page>8; next frame and camera delta inspected",
            camera_gain="camera at immediate correction minus camera at placement; ordinary later camera motion is separate"),
        limitation="These are bounded native observations, not optimality, arbitrary-state reachability, independent FCEUX verification or full-run timing.")
    return {"native-screening.csv": csv_bytes(screening), "native-checkpoints.csv": csv_bytes(checkpoints),
            "native-summary.json": (json.dumps(summary, indent=2) + "\n").encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    files = collect()
    destination = HERE / "evidence"
    if args.write:
        assert not any((destination / name).exists() for name in files), "evidence already exists"
        destination.mkdir(exist_ok=True)
        for name, data in files.items():
            with (destination / name).open("xb") as stream:
                stream.write(data)
    else:
        for name, data in files.items():
            assert (destination / name).read_bytes() == data, (name, "retained evidence mismatch")
    print(json.dumps(dict(status="written" if args.write else "verified", explicit_trials=3611, automatic_controls=10)))


if __name__ == "__main__":
    main()
