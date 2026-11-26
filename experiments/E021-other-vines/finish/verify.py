#!/usr/bin/env python3
"""Read-only verification of three completed E021 route repairs; no emulator calls."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / "local/experiments/E021"
REFERENCE_SHA = "a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423"
CONFIGS = [
    dict(arm="two-one", world=1, level=0, branch=8852, layers=128, start=8717,
         ending=9513, ready=10716, reference_ready=10485, expanded=18928),
    dict(arm="three-one", world=2, level=0, branch=18665, layers=96, start=18600,
         ending=19043, ready=19855, reference_ready=19212, expanded=10776),
    dict(arm="five-two", world=4, level=1, branch=35672, layers=128, start=35630,
         ending=36336, ready=37157, reference_ready=36926, expanded=18360),
]
FIELDS = ["frame", "world", "level", "mode", "task", "engine", "state", "area_type",
          "area_pointer", "entrance_page", "current_page", "area_offset", "x_page", "x",
          "x_sub", "world_x", "y", "y_high", "y_speed", "player_size", "player_status"]
spec = importlib.util.spec_from_file_location("input_harness", ROOT / "scripts/try_inputs.py")
harness = importlib.util.module_from_spec(spec)
spec.loader.exec_module(harness)


def require(condition, message):
    if not condition:
        raise ValueError(message)


def sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def rel(path):
    return str(path.relative_to(ROOT))


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def ints(row):
    return {key: int(value) for key, value in row.items()}


def ready(row, config):
    return (row["world"], row["level"], row["mode"], row["task"], row["engine"]) == (
        config["world"], config["level"] + 1, 1, 3, 8)


def checkpoint(arm, source, event, row):
    result = dict(arm=arm, source=source, event=event)
    for field in FIELDS:
        if field == "world_x":
            result[field] = row["x_page"] * 256 + row["x"] + row["x_sub"] / 256
        else:
            result[field] = row[field]
    return result


def reference():
    directory = LOCAL / "reference-observe-001"
    manifest = json.loads((directory / "run.json").read_text())
    require(manifest["status"] == "complete" and (directory / "complete.txt").read_text() == "ok\n",
            "reference incomplete")
    require(sha(Path(manifest["movie"])) == manifest["hashes"]["movie"] == REFERENCE_SHA,
            "reference movie changed")
    for filename, key in [("trace.csv", "trace_sha256"), ("results.csv", "results_sha256")]:
        require(sha(directory / filename) == manifest[key], "reference " + filename + " changed")
    observed = {}
    first_ready = {}
    expected_frames = {config["reference_ready"] + offset for config in CONFIGS for offset in [-1, 0]}
    last = manifest["branch_frame"]
    for raw in rows(directory / "trace.csv"):
        if raw.pop("id") != "baseline":
            continue
        row = ints(raw)
        require(row["frame"] == last + 1, "reference baseline trace is not contiguous")
        last = row["frame"]
        row["area_pointer"] = row["destination"]
        row["entrance_page"] = row["entrance"]
        if row["frame"] in expected_frames:
            observed[row["frame"]] = row
        for config in CONFIGS:
            if config["arm"] not in first_ready and ready(row, config):
                first_ready[config["arm"]] = row["frame"]
    require(last == manifest["end_frame"], "reference baseline trace truncated")
    for config in CONFIGS:
        require(first_ready[config["arm"]] == config["reference_ready"], "reference ready event differs")
    return observed, dict(directory=rel(directory), movie_sha256=REFERENCE_SHA,
                          manifest_sha256=sha(directory / "run.json"),
                          trace_sha256=manifest["trace_sha256"], results_sha256=manifest["results_sha256"],
                          observation_source="native unchanged original-start baseline")


def inspect(config, reference_rows, common_hashes):
    arm = config["arm"]
    native = LOCAL / f"finish-{arm}-001"
    replay = LOCAL / f"fceux-{arm}-finish-001"
    movie = HERE.parent / arm / "candidates/completed-level.fm2"
    search = json.loads((native / "search.json").read_text())
    validation = json.loads((replay / "validation.json").read_text())
    result = json.loads((native / "result.json").read_text())
    require(search["status"] == validation["status"] == "complete", arm + " incomplete")
    for directory in [native, replay]:
        require((directory / "complete.txt").read_text() == "ok\n", arm + " missing completion marker")
    require(result == search["result"] and sha(native / "result.json") == search["result_sha256"],
            arm + " native result differs")
    for key in ["expanded", "ending", "ready"]:
        require(result[{"ending": "ending_frame", "ready": "ready_frame"}.get(key, key)] == config[key],
                arm + " unexpected " + key)
    require(result["last_frame"] == config["ready"], arm + " native selected path horizon")
    expected_config = {key: config[key] for key in ["branch", "world", "level", "layers"]}
    expected_config.update(chunk=8, last=config["branch"] + config["layers"] * 8, width=32,
                           per_bucket=2, neutral_tail=1600, actions=[130, 131, 128, 129, 0, 2, 194, 195])
    require(search["config"] == expected_config, arm + " unexpected search configuration")
    require(result["expanded"] <= config["layers"] * 32 * 8, arm + " expansion ceiling exceeded")
    require(config["branch"] < config["ending"] <= expected_config["last"] and
            config["ready"] <= config["ending"] + 1600, arm + " timing exceeds search bounds")
    require(sha(HERE / "search.lua") == search["hashes"]["worker"], arm + " beam worker changed")
    for filename, digest in search["outputs_sha256"].items():
        require(sha(native / filename) == digest, arm + " native log changed")
    parent = Path(search["movie"])
    require(sha(parent) == search["hashes"]["movie"], arm + " parent movie changed")
    movie_hash = sha(movie)
    require(movie_hash == sha(native / "candidate.fm2") == search["candidate_sha256"] ==
            validation["hashes"]["movie"], arm + " selected movie differs")
    parent_bytes, lines, indices, inputs = harness.read_movie(parent)
    movie_bytes, _, _, _ = harness.read_movie(movie)
    masks = [int(value) for value in (native / "path.txt").read_text().split()]
    require(len(masks) == config["ready"] - config["branch"], arm + " path length differs")
    require(all(mask in expected_config["actions"] for mask in masks), arm + " unexpected controller mask")
    require(all(mask == 0 for mask in masks[config["ending"] - config["branch"]:]),
            arm + " ending tail not neutral")
    edits = [dict(frame=config["branch"] + index + 1, length=1,
                  buttons="".join(button if mask & (1 << (7 - bit)) else "."
                                  for bit, button in enumerate(harness.BUTTONS)))
             for index, mask in enumerate(masks)]
    require(harness.edited_movie(lines, indices, dict(edits=edits)) == movie_bytes,
            arm + " exported path/prefix/reset/controller2/suffix preservation differs")
    require(Path(validation["movie"]) == movie, arm + " replayed a different path")
    require(validation["start_frame"] == config["start"] and
            validation["end_frame"] == config["ready"] + 5, arm + " observation window differs")
    require(validation["settings"] == {"PAL": 0, "NewPPU": 0}, arm + " settings differ")
    for key, digest in common_hashes.items():
        require(validation["hashes"][key] == digest, arm + " FCEUX " + key + " hash differs")
    for key in ["rom", "runner"]:
        expected = common_hashes["rom"] if key == "rom" else sha(ROOT / "external/nesl/build/nesl")
        require(search["hashes"][key] == expected, arm + " native " + key + " hash differs")
    command = validation["command"]
    require(command[command.index("--playmov") + 1] == str(movie) and
            not any("loadstate" in argument.lower() for argument in command), arm + " original-start invocation differs")
    for filename, key in [("trace.csv", "trace_sha256"), ("hooks.csv", "hooks_sha256")]:
        require(sha(replay / filename) == validation[key], arm + " replay " + filename + " changed")
    for filename, digest in validation["screenshots_sha256"].items():
        require(sha(replay / filename) == digest, arm + " screenshot changed")
    trace = [ints(row) for row in rows(replay / "trace.csv")]
    require([row["frame"] for row in trace] == list(range(config["start"], config["ready"] + 6)),
            arm + " replay trace is not contiguous")
    by_frame = {row["frame"]: row for row in trace}
    endings = [row for row in trace if (row["world"], row["level"]) == (config["world"], config["level"])
               and row["engine"] in [4, 5]]
    require(endings[0]["frame"] == config["ending"] and endings[0]["mode"] == 1 and
            endings[0]["task"] == 3, arm + " first ending event differs")
    first_ready = next(row for row in trace if ready(row, config))
    require(first_ready["frame"] == config["ready"] and
            by_frame[config["ready"] - 1]["engine"] == 7, arm + " first ready event differs")
    reference_ready = reference_rows[config["reference_ready"]]
    # AreaPointer/EntrancePage can describe a destination or retain old values;
    # readiness is the world/level/mode/task/engine predicate above. Keep the
    # diagnostic bytes and verify the actual entry geometry against the parent.
    for field in ["area_type", "area_pointer", "entrance_page", "current_page", "area_offset",
                  "x_page", "x", "x_sub", "y", "y_high", "state"]:
        require(first_ready[field] == reference_ready[field], arm + " next-area entry differs: " + field)
    engine5 = next(row for row in endings if row["engine"] == 5)
    checkpoints = [checkpoint(arm, "FCEUX", event, by_frame[frame]) for frame, event in [
        (config["start"], "observation_start"), (config["branch"], "beam_branch"),
        (config["ending"] - 1, "before_ending"), (config["ending"], "first_ending"),
        (engine5["frame"], "first_engine5"), (config["ready"] - 1, "next_level_not_ready"),
        (config["ready"], "next_level_playable"), (config["ready"] + 5, "observation_end")]]
    checkpoints += [checkpoint(arm, "native_reference", event, reference_rows[frame]) for frame, event in [
        (config["reference_ready"] - 1, "next_level_not_ready"),
        (config["reference_ready"], "next_level_playable")]]
    summary = dict(arm=arm, selected_movie=rel(movie), movie_sha256=movie_hash,
                   parent_movie=rel(parent), parent_movie_sha256=sha(parent),
                   beam_directory=rel(native), beam_manifest_sha256=sha(native / "search.json"),
                   beam_hashes=search["hashes"], beam_git=search["git"], beam_config=search["config"],
                   beam_result=result, beam_result_sha256=search["result_sha256"],
                   beam_outputs_sha256=search["outputs_sha256"], selected_path_sha256=sha(native / "path.txt"),
                   exact_export_reconstructed=True, prefix_reset_controller2_suffix_preserved=True,
                   beam_restoration_assertions_completed=True,
                   native_trajectory_comparison="Not performed: beam exports no per-frame selected-path trajectory",
                   replay_directory=rel(replay), validation_sha256=sha(replay / "validation.json"),
                   trace_sha256=validation["trace_sha256"], hooks_sha256=validation["hooks_sha256"],
                   screenshots_sha256=validation["screenshots_sha256"],
                   observation_window=[config["start"], config["ready"] + 5], observed_frames=len(trace),
                   ending_frame=config["ending"], ending_engine=endings[0]["engine"],
                   first_engine5_frame=engine5["frame"], next_playable_frame=config["ready"],
                   reference_next_playable_frame=config["reference_ready"],
                   slower_than_reference_frames=config["ready"] - config["reference_ready"],
                   next_entry_geometry_matches_reference=True)
    return summary, checkpoints


def build():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    common_hashes = {key: sha(path) for key, path in dict(
        rom=ROOT / toolchain["baseline"]["local_rom_path"], emulator=Path(toolchain["fceux"]["binary_path"]),
        worker=HERE.parent / "verification/trace.lua", driver=HERE.parent / "verification/trace.py").items()}
    require(common_hashes["rom"] == toolchain["baseline"]["rom_file_sha256"] and
            common_hashes["emulator"] == toolchain["fceux"]["binary_sha256"], "toolchain differs")
    reference_rows, reference_summary = reference()
    runs, checkpoints = [], []
    for config in CONFIGS:
        summary, points = inspect(config, reference_rows, common_hashes)
        runs.append(summary)
        checkpoints.extend(points)
    summary = dict(schema_version=1, experiment="E021", scope="Three ordinary-controller level completions",
                   original_start_fceux_replays=3, total_beam_expansions=sum(c["expanded"] for c in CONFIGS),
                   declared_expansion_ceiling=sum(c["layers"] * 32 * 8 for c in CONFIGS),
                   explicit_grid_entries_added=0, record_promoted=False, common_hashes=common_hashes,
                   reference=reference_summary,
                   readiness_predicate="same world; next level; mode=1; task=3; engine=8",
                   destination_note="AreaPointer and EntrancePage are retained diagnostics, not readiness criteria; actual entry geometry also matches the reference.",
                   scope_note="Ending and next-playable events agree with native results. No per-frame native beam identity or unobserved full-run completion is claimed.",
                   runs=runs)
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=["arm", "source", "event"] + FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(checkpoints)
    return {HERE / "evidence/summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            HERE / "evidence/checkpoints.csv": stream.getvalue().encode()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="create immutable evidence; refuse existing directory")
    args = parser.parse_args()
    directory = HERE / "evidence"
    if args.write:
        require(not directory.exists(), "refusing to overwrite existing evidence")
    artifacts = build()
    if args.write:
        require(all(not path.exists() for path in artifacts), "refusing to overwrite existing evidence")
        directory.mkdir(exist_ok=False)
        for path, data in artifacts.items():
            with path.open("xb") as stream:
                stream.write(data)
    else:
        for path, data in artifacts.items():
            require(path.read_bytes() == data, rel(path) + " differs from recomputed evidence")
    print("Three original-start finishes verified: +231, +643, +231 frames versus reference; 48,064 beam expansions.")


if __name__ == "__main__":
    main()
