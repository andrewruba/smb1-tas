#!/usr/bin/env python3
"""Audit the completed 14-entry E025 wall pilot without running an emulator."""
import argparse
import csv
import hashlib
import io
import itertools
import json
from pathlib import Path
import re
import subprocess
import generate as g

HERE, ROOT = g.HERE, g.ROOT
RUN = ROOT / "local/experiments/E025/wall-pilot-001"
OBS = ROOT / "local/experiments/E025/wall-pilot-001-observed"
COMMIT = "387b4a47854a696e6864fc04d2de8cbd5c035175"
SELECTED = {"f16075-j16133-h26-L": "grounded-approach-walljump-miss.fm2",
            "f16074-j16132-h24-L": "airborne-facing-miss.fm2"}


def read_json(path):
    return json.loads(path.read_text())


def read_csv(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def data_csv(rows):
    f = io.StringIO(newline="")
    writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return f.getvalue().encode()


def active(r):
    return tuple(r[k] for k in ("world", "level", "mode", "task", "engine", "area_type", "yhigh")) == (7, 3, 1, 3, 8, 3, 1)


def x(r):
    return 256 * r["xpage"] + r["x"] + r["xsub"] / 256


def state(r):
    return {k: r[k] for k in ("frame", "input_mask", "before_state", "state", "facing", "moving",
            "y", "yhigh", "yspeed", "speed", "force", "absolute", "collision", "side_timer", "engine")} | {"world_x": x(r)}


def collect():
    products = g.products()
    for name, data in products.items():
        assert (HERE / name).read_bytes() == data
    plan = read_json(HERE / "plan.json")
    manifest, observation = read_json(RUN / "run.json"), read_json(OBS / "observation.json")
    config, hashes = g.generate()
    assert manifest["status"] == observation["status"] == "complete"
    assert manifest["source"]["commit"] == COMMIT and manifest["config"] == config
    for name in ("generate.py", "pilot.json", "plan.json"):
        frozen = subprocess.check_output(["git", "show", COMMIT + ":experiments/E025-next-route-tests/wall/" + name], cwd=ROOT)
        assert frozen == (HERE / name).read_bytes()
    h = g.harness()
    tools = dict(rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes", movie=g.BASE,
                 config=HERE / "pilot.json", runner=ROOT / "external/nesl/build/nesl",
                 driver=ROOT / "scripts/try_inputs.py", worker=ROOT / "scripts/try_inputs.lua")
    assert manifest["hashes_sha256"]["rom"] == h.ROM_SHA256
    for name, path in tools.items():
        assert g.sha(path) == manifest["hashes_sha256"][name]
    for name, expected in plan["tools_sha256"].items():
        assert g.sha(ROOT / name) == expected
    assert g.sha(ROOT / "external/smb1-disassembly/src/prg.asm") == plan["source_sha256"]
    _, lines, indices, inputs = h.read_movie(g.BASE)
    job = h.validate_config(config, inputs)
    job.update(rom=str(tools["rom"]), out=str(RUN), inputs=inputs)
    assert (RUN / "job.lua").read_text() == "return " + h.lua_value(job) + "\n"
    assert (RUN / "complete.txt").read_text() == (OBS / "complete.txt").read_text() == "ok\n"
    assert observation["source_run"] == str(RUN) and observation["source_run_sha256"] == g.sha(RUN / "run.json")
    observer = ROOT / "experiments/E018-transition-gains/wall"
    assert observation["driver_sha256"] == g.sha(observer / "observe.py")
    assert observation["worker_sha256"] == g.sha(observer / "observe.lua")
    assert observation["runner_sha256"] == g.sha(tools["runner"])
    assert observation["job_sha256"] == g.sha(RUN / "job.lua")
    for name, expected in observation["outputs_sha256"].items():
        assert g.sha(OBS / name) == expected
    watches = {name: int(address, 16) for name, address in re.findall(r"\{'(\w+)',(0x[0-9a-f]+)\}", (observer / "observe.lua").read_text())}
    raw = read_csv(RUN / "observations.csv")
    results = read_csv(RUN / "results.csv")
    summaries = read_csv(OBS / "summary.csv")
    ids = ["baseline"] + [t["id"] for t in config["trials"]]
    assert [r["trial_id"] for r in raw] == [r["trial_id"] for r in results] == [r["trial_id"] for r in summaries] == ids
    terminal = {r["trial_id"]: bytes.fromhex(r["ram_hex"]) for r in raw}
    assert terminal["baseline"] == terminal["r000-noop"]
    for a, b, s in zip(raw, results, summaries):
        assert len(terminal[a["trial_id"]]) == 2048
        assert hashlib.sha256(terminal[a["trial_id"]]).hexdigest() == b["ram_sha256"]
        assert a["target_frame"] == b["target_frame"] == s["target_frame"]
    trial_data = {t["id"]: t for t in config["trials"]}
    for ident, trial in trial_data.items():
        movie = RUN / "candidates" / (ident + ".fm2")
        assert movie.read_bytes() == h.edited_movie(lines, indices, trial)
        assert g.sha(movie) == hashes[ident] == manifest["candidate_sha256"][ident + ".fm2"]
        _, _, _, candidate_inputs = h.read_movie(movie)
        assert candidate_inputs[:g.BRANCH] == inputs[:g.BRANCH]
        assert len(candidate_inputs) == len(inputs)
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(candidate_inputs, inputs))
    rows_by_id = {}
    for ident, group in itertools.groupby(read_csv(OBS / "checkpoints.csv"), lambda r: r["trial_id"]):
        rows = [{k: int(v) for k, v in r.items() if k != "trial_id"} for r in group]
        assert ident not in rows_by_id
        assert [r["frame"] for r in rows] == list(range(16071, 16206)) + [16353, 16354, 16420]
        assert all(rows[-1][name] == terminal[ident][address] for name, address in watches.items())
        changes = {f: h.button_mask(e["buttons"]) for e in trial_data.get(ident, {"edits": []})["edits"]
                   for f in range(e["frame"], e["frame"] + e["length"])}
        for r in rows:
            assert r["input_mask"] == changes.get(r["frame"], inputs[r["frame"] - 1][1])
        for before, after in zip(rows, rows[1:]):
            if after["frame"] == before["frame"] + 1:
                assert all(after["before_" + k] == before[k] for k in ("state", "engine", "y", "yspeed"))
        rows_by_id[ident] = {r["frame"]: r for r in rows}
    assert list(rows_by_id) == ids and rows_by_id["baseline"] == rows_by_id["r000-noop"]
    outcomes, screening, points = [], [], []
    for ident, measured in zip(ids, summaries):
        at = rows_by_id[ident]
        changed = ident.startswith("f")
        second = int(ident.split("-")[1][1:]) if changed else 16135
        prep, approach, launch, contact = at[second - 1], at[second], at[16163], at[16168]
        ground = [r for f, r in at.items() if 16140 <= f <= 16162 and active(r)
                  and r["state"] == 0 and r["y"] <= 112 and x(r) >= 2400]
        fresh = bool(launch["input_mask"] & 1) and not bool(at[16162]["input_mask"] & 1)
        accepted = active(launch) and fresh and launch["before_state"] == 0 and launch["state"] == 1 and launch["yspeed"] >= 128
        height = active(contact) and contact["y"] <= 71
        collision_clear = all(active(at[f]) and at[f]["collision"] == 255 and at[f]["side_timer"] < 16 for f in range(16165, 16169))
        go = bool(ground) and accepted and height and collision_clear
        o = dict(trial_id=ident, modified=changed, movie_sha256=hashes.get(ident, g.BASE_SHA),
                 facing_prep=state(prep), approach_jump=state(approach),
                 first_early_wall_ground=state(ground[0]) if ground else None,
                 walljump=state(launch), frame16168=state(contact),
                 walljump_fresh_A=fresh, walljump_accepted_native=accepted,
                 height_gate=height, collision_clear_native=collision_clear, gate_passed_native=go,
                 correct_room=int(measured["target_frame"]) if measured["target_frame"] else None,
                 first_engine11=int(measured["death"]) if measured["death"] else None,
                 first_below_high1=int(measured["below"]) if measured["below"] else None)
        outcomes.append(o)
        screening.append(dict(trial_id=ident, modified=int(changed),
            prep_before_state=prep["before_state"], prep_facing=prep["facing"],
            approach_before_state=approach["before_state"], approach_after_state=approach["state"],
            first_wall_ground=ground[0]["frame"] if ground else "", walljump_before_state=launch["before_state"],
            walljump_accepted=int(accepted), walljump_y=launch["y"], frame16168_y=contact["y"],
            frame16168_yhigh=contact["yhigh"], height_gate=int(height), collision_clear=int(collision_clear),
            gate=int(go), correct_room=measured["target_frame"], first_engine11=measured["death"],
            first_below_high1=measured["below"]))
        if ident in SELECTED or ident in ("baseline", "higher-arc-control"):
            frames = set(range(16128, 16136)) | set(range(16158, 16176)) | {16178, 16183, 16184, 16353, 16354, 16420}
            points += [dict(trial_id=ident, **at[f]) for f in sorted(frames)]
    modified = [o for o in outcomes if o["modified"]]
    assert len(modified) == 12 and not any(o["gate_passed_native"] for o in modified)
    assert all(o["correct_room"] is None for o in modified)
    assert sum(o["facing_prep"]["before_state"] == 0 for o in modified) == 4
    assert all(not o["walljump_accepted_native"] and o["first_early_wall_ground"] is None for o in modified)
    retained = {}
    for ident, filename in SELECTED.items():
        path = HERE / "candidates" / filename
        assert path.read_bytes() == (RUN / "candidates" / (ident + ".fm2")).read_bytes()
        retained[filename] = dict(source_trial=ident, sha256=g.sha(path), native_horizon=16420,
                                  scope="Unsuccessful controller-only diagnostic; no valid full-run continuation or timing gain.")
    summary = dict(experiment="E025", arm="wall", status="no_gain", search_commit=manifest["source"],
        explicit_entries=14, modified_entries=12, configured_controls=2, distinct_movie_hashes=14,
        harness_automatic_controls=2, unchanged_observer_jobs=1, observer_replayed_explicit_movies=14,
        observer_automatic_controls=2, native_gate_passes=0, earlier_correct_rooms=0,
        grounded_facing_preparations=4, accepted_walljumps16163=0, repair_entries_used=0,
        no_op_ram_and_full_observed_trace_match=True, retained=retained,
        provenance=dict(plan_sha256=g.sha(HERE / "plan.json"), manifest_sha256=g.sha(RUN / "run.json"),
                        harness=manifest["hashes_sha256"], observer=observation,
                        results_sha256=g.sha(RUN / "results.csv"), observations_sha256=g.sha(RUN / "observations.csv")),
        outcomes=outcomes,
        limit="Only these12 joint early approaches fail the contact gate; stop14, no conditional repairs. Native before/after state supports jump observations; exact instruction claims and FCEUX comparisons are separate.")
    return {"summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "screening.csv": data_csv(screening), "checkpoints.csv": data_csv(points)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    directory = HERE / "evidence"
    products = collect()
    if a.write:
        directory.mkdir(exist_ok=False)
        for name, data in products.items():
            with (directory / name).open("xb") as f:
                f.write(data)
    else:
        for name, data in products.items():
            assert (directory / name).read_bytes() == data, name
    print("Audited14 wall entries, exact input provenance, controls, observations and failed contact gate.")


if __name__ == "__main__":
    main()
