#!/usr/bin/env python3
"""Audit four supplemental probes and aggregate the closed32-entry roof pilot.

Old28-entry and original-map evidence remain immutable. Default checks only.
"""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / "local/experiments/E025"
RUN = LOCAL / "roof-supplement-001"
OBS = LOCAL / "roof-supplement-001-observed"
REPLAY = LOCAL / "roof-fceux-supplement-001"
SELECTED = "lastground-lr7628-g2"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def collect():
    c = module("roof_existing_catalog", HERE / "catalog.py")
    s = module("roof_supplement_generator", HERE / "supplement.py")
    h = module("roof_supplement_harness", ROOT / "scripts/try_inputs.py")
    mapping = module("roof_mapping", HERE / "summarize_map.py")
    for name, data in c.collect().items():
        assert (HERE / "evidence" / name).read_bytes() == data, ("old evidence", name)
    for name, data in s.products().items():
        assert (HERE / name).read_bytes() == data
    plan = json.loads((HERE / "supplement-plan.json").read_text())
    config = json.loads((HERE / "supplement.json").read_text())
    m = json.loads((RUN / "run.json").read_text())
    observation = json.loads((OBS / "observation.json").read_text())
    assert m["status"] == observation["status"] == "complete" and m["config"] == config
    assert m["source"]["commit"] == "285921920c4cebe87fa5bbac1ec184d9fb1a9d3f"
    assert (config["branch_frame"], config["end_frame"]) == (7624, 7665)
    for key, path in dict(movie=s.PARENT, config=HERE / "supplement.json", rom=Path(m["rom"]), runner=Path(m["runner"]),
                          driver=ROOT / "scripts/try_inputs.py", worker=ROOT / "scripts/try_inputs.lua").items():
        assert c.sha(path) == m["hashes_sha256"][key]
    assert c.sha(RUN / "run.json") == observation["source_run_sha256"]
    assert c.sha(RUN / "job.lua") == observation["job_sha256"]
    for key, path in dict(driver_sha256=ROOT / "experiments/E018-transition-gains/camera/observe.py",
                          worker_sha256=ROOT / "experiments/E018-transition-gains/camera/observe.lua",
                          runner_sha256=Path(m["runner"])).items():
        assert c.sha(path) == observation[key]
    for name, expected in observation["outputs_sha256"].items():
        assert c.sha(OBS / name) == expected
    _, lines, indices, inputs = h.read_movie(s.PARENT)
    job = h.validate_config(config, inputs)
    job.update(rom=m["rom"], out=str(RUN), inputs=inputs)
    assert (RUN / "job.lua").read_text() == "return " + h.lua_value(job) + "\n"
    trials = {t["id"]: t for t in config["trials"]}
    ordered = ["baseline"] + list(trials)
    results = {r["trial_id"]: r for r in c.table(RUN / "results.csv")}
    ram = {r["trial_id"]: r for r in c.table(RUN / "observations.csv")}
    assert list(results) == list(ram) == ordered and len(ordered) == 5
    assert all(not r["target_frame"] for r in results.values())
    for ident in ordered:
        raw = bytes.fromhex(ram[ident]["ram_hex"])
        assert len(raw) == 2048 and hashlib.sha256(raw).hexdigest() == results[ident]["ram_sha256"]
        if ident != "baseline":
            candidate = RUN / "candidates" / (ident + ".fm2")
            assert candidate.read_bytes() == h.edited_movie(lines, indices, trials[ident])
            assert c.sha(candidate) == m["candidate_sha256"][candidate.name] == plan["candidates_sha256"][ident]
    assert ram["baseline"]["ram_hex"] == ram["inherited-noop"]["ram_hex"]
    groups = {}
    for ident, group in itertools.groupby(c.table(OBS / "checkpoints.csv"), lambda r: r["trial_id"]):
        rows = [{k: int(v) for k, v in r.items() if k != "trial_id"} for r in group]
        assert [r["frame"] for r in rows] == list(range(7625, 7666)) and all(c.active(r) for r in rows)
        groups[ident] = rows
    assert list(groups) == ordered and groups["baseline"] == groups["inherited-noop"]
    outcomes, screening = {}, []
    for ident, rows in groups.items():
        fall = c.first(rows, lambda r: r["state"] == 2 and r["y"] >= 32)
        side = c.first(rows, lambda r: r["side_timer"] == 16)
        land = c.first(rows, lambda r: r["state"] == 0 and r["y"] == 128 and
                       any(lo <= int(c.x(r)) + add <= lo + 31 for lo in (800, 864, 928) for add in (3, 12)))
        bound = c.x(land) - 2.5 * (7710 - land["frame"]) if land else None
        outcomes[ident] = dict(first_fall=c.compact(fall), first_side=c.compact(side), first_pipe_landing=c.compact(land),
                               landing_bound_x7710=bound, final=c.compact(rows[-1]),
                               final_bound_x7710=c.x(rows[-1]) - 2.5 * (7710 - 7665))
        screening.append(dict(id=ident, fall_frame=fall["frame"] if fall else "", fall_x=c.x(fall) if fall else "",
                              fall_facing=fall["facing"] if fall else "", first_side_frame=side["frame"] if side else "",
                              pipe_frame=land["frame"] if land else "", pipe_x=c.x(land) if land else "", landing_bound_x7710=bound,
                              passes_ordinary_bound=bound is not None and bound <= 812.9375,
                              final_x=c.x(rows[-1]), final_y=rows[-1]["y"], final_state=rows[-1]["state"],
                              final_bound_x7710=outcomes[ident]["final_bound_x7710"],
                              candidate_sha256=s.PARENT_SHA if ident == "baseline" else m["candidate_sha256"][ident + ".fm2"],
                              terminal_ram_sha256=results[ident]["ram_sha256"]))
    assert all(not r["passes_ordinary_bound"] for r in screening)
    selected = {r["frame"]: r for r in groups[SELECTED]}
    assert (selected[7628]["state"], selected[7628]["speed"], selected[7628]["facing"]) == (0, 24, 3)
    assert (selected[7629]["state"], selected[7629]["facing"]) == (2, 3)
    assert selected[7630]["saved_pad"] == 2 and selected[7630]["facing"] == 3
    assert outcomes[SELECTED]["first_side"] is None
    assert outcomes[SELECTED]["first_pipe_landing"]["frame"] == 7657
    assert outcomes[SELECTED]["first_pipe_landing"]["x"] == 956.1875
    assert outcomes[SELECTED]["landing_bound_x7710"] == 823.6875
    v = json.loads((REPLAY / "validation.json").read_text())
    assert v["status"] == "complete" and v["original_start"] and v["new_input_trials"] == 0
    assert v["settings"] == dict(PAL=0, NewPPU=0) and (v["first"], v["last"]) == (7624, 7665)
    assert (REPLAY / "complete.txt").read_text() == "ok\n"
    movie = HERE / "candidates" / (SELECTED + ".fm2")
    assert movie.read_bytes() == (RUN / "candidates" / movie.name).read_bytes()
    for key, path in dict(movie=movie, rom=Path(m["rom"]), runner=Path(v["command"][0]),
                          worker=HERE / "map.lua", driver=HERE / "supplement_replay.py", job=REPLAY / "job.lua").items():
        assert c.sha(path) == v["hashes"][key]
    for name, expected in v["output_sha256"].items():
        assert c.sha(REPLAY / name) == expected
    frows = c.table(REPLAY / "trace.csv")
    assert [int(r["frame"]) for r in frows] == list(range(7624, 7666))
    old_branch = next(r for r in c.table(LOCAL / "roof-map-fceux-001/trace.csv") if r["frame"] == "7624")
    assert frows[0] == old_branch
    for r in frows[1:]:
        assert all(int(r[k]) == selected[int(r["frame"])][c.ALIASES.get(k, k)] for k in c.COMMON)
    assert frows[-1]["ram_hex"] == ram[SELECTED]["ram_hex"]
    hooks = c.table(REPLAY / "hooks.csv")
    assert not any(r["site"] == "impede" for r in hooks)
    land_hooks = [r for r in hooks if r["site"] == "ground_land" and r["frame"] == "7657"]
    assert len(land_hooks) == 1 and land_hooks[0]["y"] == "128"
    keep = set(range(7624, 7633)) | {7655, 7656, 7657, 7658, 7665}
    points = [{k: val for k, val in r.items() if k != "ram_hex"} for r in frows if int(r["frame"]) in keep]
    hook_points = [r for r in hooks if int(r["frame"]) in keep and r["site"] in ("sample_result", "ground_land", "impede")]
    summary = dict(experiment="E025", scope="Four separately committed final-grounded-brake probes; earlier28 evidence is immutable.",
                   explicit_entries=4, changed_entries=3, parent_identical_entries=1, harness_automatic_controls=2,
                   native_observation_rows=205, fceux_diagnostics=1, matching_native_frames=41, common_fields=c.COMMON,
                   original_start_branch_full_ram_equal=True, terminal_full_ram_equal=True,
                   plan_sha256=c.sha(HERE / "supplement-plan.json"), manifest=m, manifest_sha256=c.sha(RUN / "run.json"),
                   observation=observation, observer_manifest_sha256=c.sha(OBS / "observation.json"),
                   replay=v, replay_manifest_sha256=c.sha(REPLAY / "validation.json"),
                   summarizer_sha256=c.sha(Path(__file__)),
                   output_hashes={name: c.sha(RUN / name) for name in ("results.csv", "observations.csv", "job.lua")},
                   checks=dict(exact_declared_candidates_and_hashes=True, complete_ordered_frames=True,
                               full_baseline_noop_trace_and_ram_equal=True, all_selected_common_fields_equal=True),
                   outcomes=outcomes,
                   conclusion="Facing3 persists into the earlier fall and removes the observed wall collision, but the first pipe landing is too far right for ordinary continuation from that state. Stop initial roof pilot at32;0 repair entries. No earlier8-1 or full-run gain demonstrated.",
                   limitation="The distance bound applies from an observed state, not to every alternative earlier input, clipping mechanism, or later horizon.")
    products = {"supplement-summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
                "supplement-screening.csv": mapping.csv_bytes(screening),
                "supplement-fceux-checkpoints.csv": mapping.csv_bytes(points),
                "supplement-fceux-hooks.csv": mapping.csv_bytes(hook_points)}
    previous = json.loads((HERE / "evidence/probe-summary.json").read_text())
    all_hashes = set(previous["manifest"]["candidate_sha256"].values()) | set(m["candidate_sha256"].values())
    assert len(all_hashes) == 30
    aggregate = dict(experiment="E025", arm="roof", initial_entries=32, changed_entries=29,
                     parent_identical_entries=3, distinct_exported_movies=30, harness_automatic_controls=4,
                     repair_entries=0, original_start_fceux_candidate_diagnostics=4,
                     candidate_overlap_frames=407, matching_common_fields_per_frame=28,
                     full_ram_terminal_matches=4, unchanged_map_frames_per_core=140,
                     unchanged_map_full_ram_bytes_per_frame=2048,
                     source_evidence={"probe-summary.json": c.sha(HERE / "evidence/probe-summary.json"),
                                      "map-summary.json": c.sha(HERE / "evidence/map-summary.json"),
                                      **{name: hashlib.sha256(data).hexdigest() for name, data in products.items()}},
                     result="No passing observed landing bound or earlier correct8-1; a five-frame earlier landing is a local diagnostic only. No full-run timing measured; R000 unchanged.")
    products["roof-aggregate.json"] = (json.dumps(aggregate, indent=2) + "\n").encode()
    return products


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
    print("verified32 roof entries,4 FCEUX diagnostics,407 matching frames x28 fields;0 repairs")


if __name__ == "__main__":
    main()
