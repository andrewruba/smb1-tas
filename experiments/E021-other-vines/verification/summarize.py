#!/usr/bin/env python3
"""Check completed E021 replays; never launch an emulator or change game state."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / "local/experiments/E021"
REFERENCE_SHA = "a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423"
RENAME = dict(x_speed="speed", x_force="force", area_pointer="destination",
              entrance_page="entrance", right_page="screen_right_page",
              scroll="player_scroll")
RUNS = [
    dict(name="two-one-fast", arm="two-one", movie="fast-obstacle-jump",
         native="two-one-final", candidate="teleport-d40-h40", start=8717,
         end=8890, trigger=8722, landing=8723, pointer=0x05d3,
         placement=1466, size=0, status=2, overlap=172,
         checkpoints={8717: "approach", 8718: "attachment", 8721: "before_trigger",
                      8722: "placement", 8723: "raised_bridge_landing",
                      8773: "jump_past_x1536", 8852: "later_floor_landing",
                      8890: "horizon"}),
    dict(name="three-one-stairs", arm="three-one", movie="staircase-placement",
         native="three-one-placement", candidate="place-n00-ldr", start=18600,
         end=18670, trigger=18604, landing=18621, pointer=0x0503,
         placement=2234, size=1, status=0, overlap=70,
         checkpoints={18600: "attached_start", 18603: "before_trigger",
                      18604: "placement", 18621: "staircase_landing",
                      18665: "far_side_floor_landing", 18670: "horizon"}),
    dict(name="five-two-gap", arm="five-two", movie="gap-landing",
         native="five-two-placement", candidate="place-n00-lr", start=35630,
         end=35700, trigger=35635, landing=35672, pointer=0x05d5,
         placement=1498, size=0, status=2, overlap=69,
         checkpoints={35630: "approach", 35631: "attachment", 35634: "before_trigger",
                      35635: "placement_over_gap", 35672: "far_bank_landing",
                      35700: "horizon"}),
    dict(name="six-two-known", arm="six-two", movie="published-setup-extra-b",
         native="six-two-contact", candidate="contact-f42812-m23", start=42809,
         end=44400, trigger=42812, landing=42846, pointer=0x05d1,
         placement=1434, size=0, status=2, overlap=1590,
         checkpoints={42809: "approach", 42810: "attachment", 42811: "before_trigger",
                      42812: "placement_past_pipes", 42846: "floor_landing",
                      43674: "end_level_engine", 44321: "next_level_not_ready",
                      44322: "next_level_playable", 44400: "horizon"}),
]
REPAIR = dict(RUNS[-1], name="six-two-repaired", movie="repaired-fraction-lead",
              native="six-two-brake", candidate="brake-f43045-r1", overlap=1370,
              checkpoints={42809: "approach", 42811: "before_trigger", 42812: "placement_past_pipes",
                           42846: "floor_landing_with_fraction_lead", 43044: "last_frame_with_lead",
                           43045: "brake_rejoins_reference_x", 43046: "narrow_floor_landing",
                           43047: "ordinary_jump", 43674: "end_level_engine",
                           44321: "next_level_not_ready", 44322: "next_level_playable", 44400: "horizon"})
STATE_FIELDS = ["frame", "world", "level", "mode", "task", "engine", "state",
                "x_page", "x", "x_sub", "world_x", "y", "y_high", "y_speed",
                "facing", "moving", "camera_page", "camera_x", "camera_world_x",
                "saved_pad", "climb_timer", "area_pointer", "entrance_page",
                "player_size", "player_status"]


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


def read_rows(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row


def as_ints(row):
    return {key: int(value) for key, value in row.items()}


def state(row):
    values = {key: row[key] for key in STATE_FIELDS
              if key not in ("world_x", "camera_world_x")}
    values["world_x"] = row["x_page"] * 256 + row["x"] + row["x_sub"] / 256
    values["camera_world_x"] = row["camera_page"] * 256 + row["camera_x"]
    return values


def csv_bytes(rows, fields):
    stream = io.StringIO(newline="")
    writer = csv.DictWriter(stream, fieldnames=fields, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue().encode()


def inspect_run(config, common_hashes):
    name = config["name"]
    directory = LOCAL / f"fceux-{name}-001"
    native = LOCAL / f"{config['native']}-001"
    manifest = json.loads((directory / "validation.json").read_text())
    nm = json.loads((native / "run.json").read_text())
    movie = HERE.parent / config["arm"] / "candidates" / f"{config['movie']}.fm2"
    require(manifest["status"] == nm["status"] == "complete", name + " incomplete")
    require((directory / "complete.txt").read_text() == "ok\n", name + " incomplete marker")
    require((native / "complete.txt").read_text() == "ok\n", name + " native marker")
    require(manifest["start_frame"] == config["start"] and
            manifest["end_frame"] == config["end"], name + " window differs")
    require(Path(manifest["movie"]) == movie, name + " movie path differs")
    require(manifest["settings"] == {"PAL": 0, "NewPPU": 0}, name + " settings differ")
    for key, digest in common_hashes.items():
        require(manifest["hashes"][key] == digest, name + " " + key + " hash differs")
    movie_sha = sha(movie)
    require(movie_sha == manifest["hashes"]["movie"] ==
            sha(native / "candidates" / f"{config['candidate']}.fm2"), name + " candidate differs")
    header = movie.read_text().split("|", 1)[0].splitlines()
    require(not any(line.startswith("savestate ") for line in header), name + " embedded state")
    require("palFlag 0" in header and "NewPPU 0" in header, name + " movie settings")
    command = manifest["command"]
    require(command[command.index("--playmov") + 1] == str(movie), name + " replay command")
    require(not any("loadstate" in arg.lower() for arg in command), name + " state-load command")
    for filename, key in [("trace.csv", "trace_sha256"), ("hooks.csv", "hooks_sha256")]:
        require(sha(directory / filename) == manifest[key], name + " " + filename + " changed")
    for filename, key in [("trace.csv", "trace_sha256"), ("results.csv", "results_sha256")]:
        require(sha(native / filename) == nm[key], name + " native " + filename + " changed")
    require(sha(Path(nm["movie"])) == nm["hashes"]["movie"], name + " native parent changed")
    rows = [as_ints(row) for row in read_rows(directory / "trace.csv")]
    require([row["frame"] for row in rows] == list(range(config["start"], config["end"] + 1)),
            name + " missing observation frames")
    by_frame = {row["frame"]: row for row in rows}
    groups = {key: [] for key in [config["candidate"], "baseline", "noop"]}
    for row in read_rows(native / "trace.csv"):
        ident = row.pop("id")
        if ident in groups:
            groups[ident].append(as_ints(row))
    require(groups["baseline"] == groups["noop"], name + " native trace controls differ")
    results = {row["id"]: row for row in read_rows(native / "results.csv")}
    require(results["baseline"]["ram_hex"] == results["noop"]["ram_hex"],
            name + " native full-RAM controls differ")
    selected = {row["frame"]: row for row in groups[config["candidate"]]}
    pairs = [(key, RENAME.get(key, key)) for key in rows[0]
             if RENAME.get(key, key) in next(iter(selected.values()))]
    require(len(pairs) == 45, name + " unexpected common schema")
    overlap = sorted(by_frame.keys() & selected.keys())
    require(len(overlap) == config["overlap"], name + " missing overlap")
    for frame in overlap:
        for fceux_field, native_field in pairs:
            require(by_frame[frame][fceux_field] == selected[frame][native_field],
                    f"{name}: frame {frame} field {fceux_field} differs")
    trigger, landing = config["trigger"], config["landing"]
    placement = by_frame[trigger]
    require(state(placement)["world_x"] - state(by_frame[trigger - 1])["world_x"] == 145,
            name + " placement delta differs")
    require(placement["x_page"] * 256 + placement["x"] == config["placement"] and
            placement["facing"] == 0 and placement["state"] == 3, name + " placement differs")
    require(all(row["player_size"] == config["size"] and row["player_status"] == config["status"]
                for row in rows), name + " player size/status differs")
    after = [row for row in rows if trigger < row["frame"] <= landing]
    require(next(row["frame"] for row in after if row["state"] == 0) == landing,
            name + " landing differs")
    require(all(row["engine"] == 8 for row in after), name + " lost active control before landing")
    require(all(state(row)["world_x"] >= state(placement)["world_x"] for row in after),
            name + " placement snapped back before landing")
    selected_hooks = []
    for raw in read_rows(directory / "hooks.csv"):
        site = raw.pop("site")
        row = as_ints(raw)
        if row["frame"] == trigger and site in ("vine_attach", "vine_offset", "vine_exit"):
            require(row["scratch6"] + row["scratch7"] * 256 == config["pointer"] and
                    row["facing"] == 0, name + " hook pointer/facing differs")
            selected_hooks.append(dict(run=name, site=site, **state(row),
                                       cpu_a=row["cpu_a"], cpu_x=row["cpu_x"], cpu_y=row["cpu_y"],
                                       block_pointer=f"{config['pointer']:04x}"))
    require([row["site"] for row in selected_hooks] == ["vine_attach", "vine_offset", "vine_exit"],
            name + " instruction hooks differ")
    require(selected_hooks[-1]["world_x"] - selected_hooks[1]["world_x"] == 131,
            name + " vine placement write differs")
    checkpoints = [dict(run=name, event=event, **state(by_frame[frame]))
                   for frame, event in config["checkpoints"].items()]
    expected_images = set(range(config["start"], config["end"] + 1)) if manifest["capture_all"] else {
        config["start"], config["end"]}
    require(set(manifest["screenshots_sha256"]) == {f"frame-{frame}.png" for frame in expected_images},
            name + " screenshot coverage differs")
    screenshots = []
    for filename, digest in sorted(manifest["screenshots_sha256"].items()):
        require(sha(directory / filename) == digest, name + " screenshot changed: " + filename)
        screenshots.append(dict(run=name, path=rel(directory / filename), sha256=digest))
    result = dict(run=name, fceux_directory=rel(directory), movie=rel(movie), movie_sha256=movie_sha,
                  observation_window=[config["start"], config["end"]], observed_frames=len(rows),
                  validation_sha256=sha(directory / "validation.json"),
                  trace_sha256=manifest["trace_sha256"], hooks_sha256=manifest["hooks_sha256"],
                  screenshots=len(screenshots), native_directory=rel(native),
                  native_candidate=config["candidate"], native_manifest_sha256=sha(native / "run.json"),
                  native_trace_sha256=nm["trace_sha256"], native_results_sha256=nm["results_sha256"],
                  native_parent_movie_sha256=nm["hashes"]["movie"], native_controls_equal=True,
                  overlap_frames=len(overlap), overlap_window=[overlap[0], overlap[-1]],
                  compared_fields=len(pairs), mismatch_count=0, trigger_frame=trigger,
                  first_landing_frame=landing, frame_displacement_pixels=145,
                  placement_instruction_displacement_pixels=131,
                  player_size=config["size"], player_status=config["status"])
    if name == "six-two-known":
        playable = lambda row: (row["world"], row["level"], row["mode"], row["task"], row["engine"]) == (5, 2, 1, 3, 8)
        candidate_ready = next(row["frame"] for row in rows if playable(row))
        baseline_ready = next(row["frame"] for row in groups["baseline"] if playable(row))
        require(nm["hashes"]["movie"] == REFERENCE_SHA and candidate_ready == baseline_ready == 44322,
                "6-3 comparable ready event differs")
        result.update(next_playable_frame=candidate_ready, reference_next_playable_frame=baseline_ready,
                      next_playable_gain_frames=baseline_ready - candidate_ready)
    return result, checkpoints, selected_hooks, screenshots, pairs


def build():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    common_paths = dict(rom=ROOT / toolchain["baseline"]["local_rom_path"],
                        emulator=Path(toolchain["fceux"]["binary_path"]),
                        worker=HERE / "trace.lua", driver=HERE / "trace.py")
    common_hashes = {key: sha(path) for key, path in common_paths.items()}
    require(common_hashes["emulator"] == toolchain["fceux"]["binary_sha256"], "unpinned FCEUX")
    require(common_hashes["rom"] == toolchain["baseline"]["rom_file_sha256"], "ROM differs")
    runs, checkpoints, hooks, screenshots = [], [], [], []
    pairs = None
    for config in RUNS:
        result, cp, hs, ss, fields = inspect_run(config, common_hashes)
        require(pairs is None or pairs == fields, "common schemas differ between runs")
        pairs = fields
        runs.append(result)
        checkpoints.extend(cp)
        hooks.extend(hs)
        screenshots.extend(ss)
    video = LOCAL / "fceux-five-two-gap-001/gap-teleport.mp4"
    require(sha(video) == "370292e091214119e668b284ecfc5a0bed6e4fc5948cc9893a2ce6fb40d646ef",
            "retained video changed")
    summary = dict(schema_version=1, experiment="E021", scope="Four original-start FCEUX mechanism replays; no full-run timing promotion",
                   replay_count=4, new_input_trials=0, settings=dict(PAL=0, NewPPU=0),
                   common_hashes=common_hashes, reference_movie_sha256=REFERENCE_SHA,
                   common_field_mapping=dict(pairs), common_field_count_including_frame=len(pairs),
                   total_overlap_frames=sum(run["overlap_frames"] for run in runs),
                   total_observed_frames=sum(run["observed_frames"] for run in runs),
                   total_screenshots=len(screenshots), mismatches=0, runs=runs,
                   local_media=dict(path=rel(video), sha256=sha(video), bytes=video.stat().st_size,
                                    source_run="five-two-gap", source_frames=[35630, 35700],
                                    source_frame_rate=20, output_frame_rate=60, duration_seconds=4.55,
                                    width=768, height=720, scale="3x nearest-neighbor",
                                    endpoint_hold_seconds=0.5, codec="H.264", pixel_format="yuv420p",
                                    audio=False, note="Slow presentation, not a timing artifact; rendered teleport appears one captured frame after the RAM change."))
    return {
        HERE / "evidence/summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
        HERE / "evidence/checkpoints.csv": csv_bytes(checkpoints, ["run", "event"] + STATE_FIELDS),
        HERE / "evidence/hooks.csv": csv_bytes(hooks, ["run", "site"] + STATE_FIELDS + ["cpu_a", "cpu_x", "cpu_y", "block_pointer"]),
        HERE / "evidence/screenshots.csv": csv_bytes(screenshots, ["run", "path", "sha256"]),
    }


def build_repair():
    # Appended evidence: never change the initial four-run bundle.
    original = json.loads((HERE / "evidence/summary.json").read_text())
    result, checkpoints, hooks, screenshots, pairs = inspect_run(REPAIR, original["common_hashes"])
    directory = LOCAL / "fceux-six-two-repaired-001"
    known_directory = LOCAL / "fceux-six-two-known-001"
    repaired = {int(row["frame"]): as_ints(row) for row in read_rows(directory / "trace.csv")}
    known = {int(row["frame"]): as_ints(row) for row in read_rows(known_directory / "trace.csv")}
    known_summary = next(run for run in original["runs"] if run["run"] == "six-two-known")
    require(sha(known_directory / "trace.csv") == known_summary["trace_sha256"], "known reference trace changed")
    for frame, expected in [(42846, 0.125), (43044, 0.125), (43045, 0), (43046, 0)]:
        require(state(repaired[frame])["world_x"] - state(known[frame])["world_x"] == expected,
                f"repair lead differs at {frame}")
    playable = lambda row: (row["world"], row["level"], row["mode"], row["task"], row["engine"]) == (5, 2, 1, 3, 8)
    ready = next(row["frame"] for row in repaired.values() if playable(row))
    require(ready == known_summary["reference_next_playable_frame"] == 44322, "repair ready event differs")
    require(repaired[43046]["state"] == 0 and repaired[43047]["state"] == 1, "repair landing/jump differs")
    result.update(next_playable_frame=ready, reference_next_playable_frame=44322, next_playable_gain_frames=0)
    summary = dict(schema_version=1, experiment="E021", scope="Appended original-start FCEUX repaired 6-2 replay",
                   replay_count=1, new_input_trials=0, common_hashes=original["common_hashes"],
                   initial_summary_sha256=sha(HERE / "evidence/summary.json"),
                   common_field_mapping=dict(pairs), common_field_count_including_frame=len(pairs),
                   overlap_frames=result["overlap_frames"], mismatches=0, run=result,
                   comparison=dict(reference_trace_sha256=known_summary["trace_sha256"],
                                   fractional_lead_pixels=0.125, lead_verified_frames=[42846, 43044],
                                   lead_relinquished_frame=43045, narrow_floor_landing_frame=43046,
                                   ordinary_jump_frame=43047, next_playable_gain_frames=0))
    target = HERE / "evidence/six-two-repaired"
    return {
        target / "summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
        target / "checkpoints.csv": csv_bytes(checkpoints, ["run", "event"] + STATE_FIELDS),
        target / "hooks.csv": csv_bytes(hooks, ["run", "site"] + STATE_FIELDS + ["cpu_a", "cpu_x", "cpu_y", "block_pointer"]),
        target / "screenshots.csv": csv_bytes(screenshots, ["run", "path", "sha256"]),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="create immutable evidence; refuse any existing target")
    parser.add_argument("--repair", action="store_true", help="operate only on appended repaired-6-2 evidence")
    args = parser.parse_args()
    target = HERE / ("evidence/six-two-repaired" if args.repair else "evidence")
    if args.write:
        require(not target.exists(), "refusing to overwrite existing evidence directory")
    artifacts = build_repair() if args.repair else build()
    if not args.repair and not args.write:
        artifacts.update(build_repair())
    if args.write:
        require(all(not path.exists() for path in artifacts), "refusing to overwrite evidence")
        target.mkdir(exist_ok=False)
        for path, data in artifacts.items():
            with path.open("xb") as stream:
                stream.write(data)
    else:
        for path, data in artifacts.items():
            require(path.read_bytes() == data, rel(path) + " differs from recomputed evidence")
    print("Replay evidence checked; zero common-field mismatches. " +
          ("Appended repair: 1,370 frames x 45 fields." if args.repair else
           "Initial four: 1,901 frames x 45 fields; default also checks appended repair."))


if __name__ == "__main__":
    main()
