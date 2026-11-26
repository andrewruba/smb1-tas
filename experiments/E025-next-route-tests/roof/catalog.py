#!/usr/bin/env python3
"""Audit the finite roof pilot and three original-start diagnostic replays."""
import argparse
import csv
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / "local/experiments/E025"
RUN = LOCAL / "roof-probe-001"
OBS = LOCAL / "roof-probe-001-observed"
GENERATOR_SHA = "cee81cd8b90470c5c87c4887b5e741e361838eb33677932cbbff441e09c5c6e6"
CONFIG_SHA = "cc79c1d5e78f6585017caeff52a1e80b2b1d9a0f65e7af25dcc547542d2137de"
ALIASES = dict(x_page="xpage", x_sub="xsub", y_high="yhigh", y_speed="yspeed")
COMMON = "world level mode task engine state x_page x x_sub speed force y y_high y_speed facing moving camera_page camera_x scroll side_timer collision pointer entrance area_type warp_control interval saved_pad previous_ab".split()
REPLAYS = {"no-ascent-rb": "roof-fceux-no-ascent-001", "corner-j7547-h2": "roof-fceux-corner-001", "runoff-l7630": "roof-fceux-runoff-001"}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def table(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def x(r):
    return r["xpage"] * 256 + r["x"] + r["xsub"] / 256


def first(rows, predicate):
    return next((r for r in rows if predicate(r)), None)


def active(r):
    return tuple(r[k] for k in ("world", "level", "mode", "task", "engine", "area_type", "pointer", "entrance", "yhigh")) == (3, 1, 1, 3, 8, 1, 47, 0, 1)


def compact(r):
    return None if r is None else dict(frame=r["frame"], x=x(r), y=r["y"], state=r["state"], speed=r["speed"],
                                      facing=r["facing"], moving=r["moving"], camera=r["camera_page"] * 256 + r["camera_x"])


def collect():
    gen = module("roof_generator", HERE / "generate.py")
    mapping = module("roof_map_audit", HERE / "summarize_map.py")
    h = module("roof_harness", ROOT / "scripts/try_inputs.py")
    assert sha(HERE / "generate.py") == GENERATOR_SHA and sha(HERE / "probe.json") == CONFIG_SHA
    config = json.loads((HERE / "probe.json").read_text())
    assert config == gen.build()
    manifest = json.loads((RUN / "run.json").read_text())
    observation = json.loads((OBS / "observation.json").read_text())
    assert manifest["status"] == observation["status"] == "complete"
    assert manifest["source"]["commit"] == "a568bf4ce4da74ed5a3dfd6a7d14df7a56e639d4"
    assert manifest["config"] == config
    for key, path in dict(movie=gen.PARENT, config=HERE / "probe.json", rom=Path(manifest["rom"]), runner=Path(manifest["runner"]),
                          driver=ROOT / "scripts/try_inputs.py", worker=ROOT / "scripts/try_inputs.lua").items():
        assert sha(path) == manifest["hashes_sha256"][key]
    assert observation["source_run_sha256"] == sha(RUN / "run.json")
    assert observation["job_sha256"] == sha(RUN / "job.lua")
    for key, path in dict(driver_sha256=ROOT / "experiments/E018-transition-gains/camera/observe.py",
                          worker_sha256=ROOT / "experiments/E018-transition-gains/camera/observe.lua",
                          runner_sha256=Path(manifest["runner"])).items():
        assert sha(path) == observation[key]
    for name, digest in observation["outputs_sha256"].items():
        assert sha(OBS / name) == digest
    _, lines, indices, inputs = h.read_movie(gen.PARENT)
    job = h.validate_config(config, inputs)
    # The shared driver adds these exact fields to its validated job.
    job.update(rom=manifest["rom"], out=str(RUN), inputs=inputs)
    assert (RUN / "job.lua").read_text() == "return " + h.lua_value(job) + "\n"
    result_rows = table(RUN / "results.csv")
    results = {r["trial_id"]: r for r in result_rows}
    ram_rows = {r["trial_id"]: r for r in table(RUN / "observations.csv")}
    trials = {t["id"]: t for t in config["trials"]}
    ordered = ["baseline"] + list(trials)
    assert list(results) == list(ram_rows) == ordered and len(result_rows) == 29
    assert all(not r["target_frame"] for r in result_rows)
    for ident in ordered:
        ram = bytes.fromhex(ram_rows[ident]["ram_hex"])
        assert len(ram) == 2048 and hashlib.sha256(ram).hexdigest() == results[ident]["ram_sha256"]
        if ident != "baseline":
            candidate = RUN / "candidates" / (ident + ".fm2")
            assert candidate.read_bytes() == h.edited_movie(lines, indices, trials[ident])
            assert sha(candidate) == manifest["candidate_sha256"][candidate.name]
    for ident in ("inherited-noop", "corner-j7544-h2"):
        assert ram_rows[ident]["ram_hex"] == ram_rows["baseline"]["ram_hex"]
    grouped = {}
    for ident, group in itertools.groupby(table(OBS / "checkpoints.csv"), lambda r: r["trial_id"]):
        rows = [{k: int(v) for k, v in r.items() if k != "trial_id"} for r in group]
        assert [r["frame"] for r in rows] == list(range(7544, 7666))
        grouped[ident] = rows
    assert list(grouped) == ordered
    assert grouped["baseline"] == grouped["inherited-noop"] == grouped["corner-j7544-h2"]
    screening, summaries = [], {}
    for ident, rows in grouped.items():
        assert all(active(r) for r in rows)
        roof = first(rows, lambda r: r["state"] == 0 and r["y"] == 32)
        land = first(rows, lambda r: r["state"] == 0 and r["y"] == 128 and
                     any(lo <= int(x(r)) + add <= lo + 31 for lo in (800, 864, 928) for add in (3, 12)))
        side = first(rows, lambda r: r["side_timer"] == 16)
        fall = first(rows, lambda r: r["frame"] > 7600 and r["state"] == 2 and r["y"] >= 32)
        left_entry, maximum = None, 0
        for r in rows:
            maximum = max(maximum, x(r))
            if left_entry is None and 784 <= x(r) <= 956 and 80 <= r["y"] <= 128 and maximum < 957:
                left_entry = r
        assert left_entry is None
        bound = x(land) - 2.5 * (7710 - land["frame"]) if land else None
        last = rows[-1]
        summaries[ident] = dict(first_roof=compact(roof), first_side=compact(side), first_fall=compact(fall),
                               first_pipe_landing=compact(land), landing_bound_x7710=bound,
                               final=compact(last), final_bound_x7710=x(last) - 2.5 * (7710 - 7665))
        screening.append(dict(id=ident, first_roof_frame=roof["frame"] if roof else "",
                              first_side_frame=side["frame"] if side else "", first_fall_frame=fall["frame"] if fall else "",
                              max_x=maximum, first_pipe_frame=land["frame"] if land else "",
                              first_pipe_x=x(land) if land else "", first_pipe_speed=land["speed"] if land else "",
                              landing_bound_x7710=bound, landing_passes_ordinary_bound=bound is not None and bound <= 812.9375,
                              max_warp_control=max(r["warp_control"] for r in rows), left_access_without_right_shaft=False,
                              final_x=x(last), final_y=last["y"], final_state=last["state"],
                              final_bound_x7710=summaries[ident]["final_bound_x7710"],
                              movie_sha256=gen.PARENT_SHA if ident == "baseline" else manifest["candidate_sha256"][ident + ".fm2"],
                              terminal_ram_sha256=results[ident]["ram_sha256"]))
    assert all(not r["landing_passes_ordinary_bound"] for r in screening)
    reference_map = {int(r["frame"]): r for r in table(LOCAL / "roof-map-fceux-001/trace.csv")}
    replay_catalog, checkpoints, hook_points = {}, [], []
    for ident, directory in REPLAYS.items():
        out = LOCAL / directory
        m = json.loads((out / "validation.json").read_text())
        assert m["status"] == "complete" and m["original_start"] and m["new_input_trials"] == 0
        assert m["settings"] == dict(PAL=0, NewPPU=0)
        assert (out / "complete.txt").read_text() == "ok\n"
        movie = HERE / "candidates" / (ident + ".fm2")
        assert movie.read_bytes() == (RUN / "candidates" / movie.name).read_bytes()
        assert m["hashes"]["movie"] == manifest["candidate_sha256"][movie.name]
        for key, path in dict(movie=movie, rom=Path(manifest["rom"]), runner=Path(m["command"][0]),
                              driver=HERE / "replay.py", worker=HERE / "map.lua", job=out / "job.lua").items():
            assert sha(path) == m["hashes"][key]
        for name, expected in m["output_sha256"].items():
            assert sha(out / name) == expected
        frows = table(out / "trace.csv")
        assert [int(r["frame"]) for r in frows] == list(range(7526, 7666))
        native = {r["frame"]: r for r in grouped[ident]}
        pairs = [(k, ALIASES.get(k, k)) for k in frows[0] if k not in ("frame", "ram_hex") and ALIASES.get(k, k) in grouped[ident][0]]
        assert [a for a, _ in pairs] == COMMON and len(pairs) == 28
        for r in frows:
            frame = int(r["frame"])
            if frame < 7544:
                assert r == reference_map[frame]
            else:
                assert all(int(r[a]) == native[frame][b] for a, b in pairs), (ident, frame)
        assert frows[-1]["ram_hex"] == ram_rows[ident]["ram_hex"]
        hooks = table(out / "hooks.csv")
        impede = [r for r in hooks if r["site"] == "impede"]
        if ident == "no-ascent-rb":
            assert impede[0]["frame"] == "7548" and impede[0]["s3"] == "97"
            assert float(summaries[ident]["final"]["x"]) < 768
        elif ident == "corner-j7547-h2":
            assert not impede
            assert summaries[ident]["first_pipe_landing"]["frame"] == 7661
            assert summaries[ident]["first_pipe_landing"]["x"] == 940.375
        else:
            assert impede[0]["frame"] == "7638" and impede[0]["s3"] == "97"
            at = {int(r["frame"]): r for r in frows}
            assert (at[7656]["x"], at[7656]["x_sub"], at[7656]["y"], at[7656]["state"]) == ("195", "32", "128", "2")
        frames = {7543, 7544, 7665}
        for key in ("first_roof", "first_side", "first_fall", "first_pipe_landing"):
            event = summaries[ident][key]
            if event:
                frames.update(range(event["frame"] - 1, event["frame"] + 2))
        if ident == "runoff-l7630":
            frames.add(7656)
        for r in frows:
            if int(r["frame"]) in frames:
                checkpoints.append(dict(candidate=ident, **{k: v for k, v in r.items() if k != "ram_hex"}))
        for r in hooks:
            if int(r["frame"]) in frames and r["site"] in ("sample_result", "ground_land", "impede", "warp_activate"):
                hook_points.append(dict(candidate=ident, **r))
        replay_catalog[ident] = dict(manifest=m, manifest_sha256=sha(out / "validation.json"),
                                     overlapping_native_frames=122, matching_common_fields=pairs,
                                     unchanged_prefix_full_ram_frames=18, terminal_full_ram_equal=True,
                                     observations=summaries[ident])
    summary = dict(experiment="E025", scope="Roof pilot only; original map and replay observations are separate from candidate trials.",
                   explicit_entries=28, changed_movies=26, parent_identical_entries=2, distinct_exported_movies=27,
                   harness_automatic_controls=2, reobserved_native_entries=28,
                   native_observer_direct_baselines=1, native_observer_restoration_controls=1,
                   fceux_original_start_diagnostics=3, fceux_native_overlap_frames=366, common_fields=28,
                   manifest=manifest, manifest_sha256=sha(RUN / "run.json"), observation=observation,
                   observer_manifest_sha256=sha(OBS / "observation.json"), summarizer_sha256=sha(Path(__file__)),
                   evidence_hashes={name: sha(RUN / name) for name in ("results.csv", "observations.csv", "job.lua")},
                   checks=dict(config_and_exact_inputs=True, all_provenance_hashes=True, full_coverage=True,
                               full_control_trace_and_ram_equal=True, original_start_selected_fields_and_terminal_ram_equal=True),
                   outcome=dict(left_access_without_right_shaft=0, pipe_landings_passing_ordinary_bound=0,
                                repair_entries_run=0, full_run_gain=None,
                                limitation="No accepted gate on these trajectories by7665; this is not a proof excluding all alternative prelanding controls, corner interactions, or later horizons."),
                   baseline=summaries["baseline"], replays=replay_catalog)
    return {"probe-summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "probe-screening.csv": mapping.csv_bytes(screening),
            "probe-fceux-checkpoints.csv": mapping.csv_bytes(checkpoints),
            "probe-fceux-hooks.csv": mapping.csv_bytes(hook_points)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    products = collect()
    out = HERE / "evidence"
    if a.write:
        assert not any((out / name).exists() for name in products)
        for name, data in products.items():
            (out / name).write_bytes(data)
    else:
        for name, data in products.items():
            assert (out / name).read_bytes() == data, name
    print("verified28 entries;3 original-start replays;366 overlapping frames x28 fields; no repair run")


if __name__ == "__main__":
    main()
