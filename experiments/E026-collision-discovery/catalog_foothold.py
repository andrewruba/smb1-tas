#!/usr/bin/env python3
"""Audit the 19 alignment and 100 higher-foothold entries and their FCEUX replay."""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recovery", HERE / "catalog_recovery.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)
c = r.c


def endpoint(row):
    return dict(frame=row["frame"], x=c.xp(row), camera=c.cam(row), offset=c.xp(row)-c.cam(row),
                y=row["y"], state=row["state"], speed=c.signed(row["speed"]),
                x_vs_r000=c.xp(row)-534.625, x_vs_e017=c.xp(row)-558.9375,
                offset_vs_e017=c.xp(row)-c.cam(row)-132.9375)


def audit(family, run_name):
    run = c.LOCAL / (run_name + "-001")
    obs = c.LOCAL / (run_name + "-observed-001")
    manifest = json.loads((run / "run.json").read_text())
    observed = json.loads((obs / "observation.json").read_text())
    assert manifest["status"] == observed["status"] == "complete"
    assert manifest["config"] == json.loads((HERE / family["config"]).read_text())
    assert manifest["hashes_sha256"]["config"] == family["config_sha256"]
    assert manifest["hashes_sha256"]["movie"] == family["parent_sha256"]
    assert c.sha(run / "run.json") == observed["source_run_sha256"]
    for name, digest in observed["outputs_sha256"].items():
        assert c.sha(obs / name) == digest
    rows = r.traces(obs / "checkpoints.csv")
    ids = [t["id"] for t in manifest["config"]["trials"]]
    assert set(rows) == set(ids) | {"baseline"}
    assert rows["baseline"] == rows["inherited-noop"]
    native = {x["trial_id"]: x["ram_hex"] for x in csv.DictReader((run / "observations.csv").open())}
    terminal = {x["trial_id"]: x["ram_hex"] for x in csv.DictReader((obs / "terminal.csv").open())}
    assert native == terminal and native["baseline"] == native["inherited-noop"]
    for name, digest in family["candidate_sha256"].items():
        assert c.sha(run / "candidates" / (name + ".fm2")) == digest
    screening = []
    for name in ids:
        rr = rows[name]
        assert [x["frame"] for x in rr] == list(range(observed["branch_frame"]+1, observed["end_frame"]+1))
        landing = next((x["frame"] for x in rr if x["state"] == 0 and x["y"] <= 112 and c.xp(x) >= 480), None)
        coin = next((x for x in rr if x["corner_coin"] == 0), None)
        screening.append(dict(family=run_name, id=name, **endpoint(rr[-1]),
            first_y=rr[0]["y"], first_state=rr[0]["state"], first_yspeed=c.signed(rr[0]["yspeed"]),
            first_vertical_force=rr[0]["vertical_force"], min_y=min(x["y"] for x in rr),
            upper_landing=landing or "", side_timer16_frames=sum(x["side_timer"] == 16 for x in rr),
            first_coin=coin["frame"] if coin else "", coin_speed=c.signed(coin["speed"]) if coin else "",
            movie_sha256=family["candidate_sha256"][name],
            terminal_ram_sha256=hashlib.sha256(bytes.fromhex(native[name])).hexdigest()))
    best = max(screening, key=lambda x:x["x"])
    survived = [x for x in screening if x["upper_landing"]]
    summary = dict(explicit_entries=len(ids), search_commit=manifest["source"]["commit"],
        harness_manifest_sha256=c.sha(run / "run.json"), observer_manifest_sha256=c.sha(obs / "observation.json"),
        harness_tool_hashes=manifest["hashes_sha256"], observer_output_hashes=observed["outputs_sha256"],
        top_landings=len(survived), best_x=best,
        best_surviving_offset=max(survived, key=lambda x:x["offset"]) if survived else None)
    return rows, screening, summary


def collect():
    phase = json.loads((HERE / "phase-plan.json").read_text())
    plans = {name: json.loads((HERE / (name + "-plan.json")).read_text()) for name in ["ledge", "early"]}
    result = dict(experiment="E026", explicit_entries=119, explicit_controls=5, changed_entries=114,
                  automatic_harness_controls=10, unchanged_observer_entries=119, automatic_observer_controls=10,
                  catalog_sha256=c.sha(Path(__file__)), families={})
    all_rows, screening, checkpoints = {}, [], []
    phase_family = dict(phase, config="configs/coin-phase.json")
    rr, ss, summary = audit(phase_family, "coin-phase")
    all_rows["coin-phase"] = rr
    screening += ss
    result["families"]["coin-phase"] = summary
    for name, ground in [("j6767-h3-rb6765", 6785), ("j6768-h3-rbnone", 6786)]:
        row = next(x for x in rr[name] if x["frame"] == ground)
        assert (row["state"], row["y"], row["speed"]) == (0, 160, 0)
        assert c.sha(HERE / "candidates" / (name + ".fm2")) == phase["candidate_sha256"][name]
        result.setdefault("grounded_seeds", {})[name] = row
        checkpoints += [dict(family="coin-phase", id=name, **x) for x in rr[name] if 6782 <= x["frame"] <= 6790]
    for stage, plan in plans.items():
        for index, (seed, family) in enumerate(plan["families"].items(), 1):
            run_name = f"{stage}-{index}"
            rr, ss, summary = audit(family, run_name)
            all_rows[run_name] = rr
            screening += ss
            result["families"][run_name] = dict(seed=seed, **summary)
            selected = {summary["best_x"]["id"]}
            if summary["best_surviving_offset"]:
                selected.add(summary["best_surviving_offset"]["id"])
            for name in sorted(selected):
                checkpoints += [dict(family=run_name, id=name, **x) for x in rr[name]
                                if x["frame"] <= 6820 or x["frame"] == 6843]
    assert sum(x["explicit_entries"] for x in result["families"].values()) == 119
    assert sum(x["top_landings"] for n, x in result["families"].items() if n.startswith("ledge")) == 32
    assert sum(x["top_landings"] for n, x in result["families"].items() if n.startswith("early")) == 47
    for run_name, rr in all_rows.items():
        if run_name == "coin-phase":
            continue
        for name, rows in rr.items():
            if name in ["baseline", "inherited-noop"]:
                continue
            assert (rows[0]["y"], rows[0]["state"], c.signed(rows[0]["yspeed"]), rows[0]["vertical_force"]) == (155, 1, -5, 40)
    for name, selected in [("foothold-top-passage", "h8-neutral-r8"), ("foothold-larger-offset", "h16-neutral-r6")]:
        assert c.sha(HERE / "candidates" / (name + ".fm2")) == plans["ledge"]["families"]["j6768-h3-rbnone"]["candidate_sha256"][selected]
    assert c.sha(HERE / "candidates/foothold-early-right.fm2") == plans["early"]["families"]["j6768-h3-rbnone"]["candidate_sha256"]["h8-r4"]
    final_best = all_rows["early-2"]["h8-r4"][-1]
    assert (c.xp(final_best), c.cam(final_best), final_best["speed"], final_best["y"]) == (555.9375, 436, 40, 112)
    result["retained_best_native"] = dict(movie="candidates/foothold-early-right.fm2", **endpoint(final_best))
    result["comparison_references"] = {str(p.relative_to(c.ROOT)): c.sha(p) for p in [
        c.ROOT / "experiments/E008-4-2-top-route/README.md",
        c.ROOT / "experiments/E017-acceleration-physics/camera/README.md",
        HERE / "evidence/initial-summary.json"]}
    fdir = c.LOCAL / "fceux-foothold-001"
    manifest = json.loads((fdir / "validation.json").read_text())
    assert manifest["status"] == "complete" and manifest["start_frame"] == 1 and manifest["end_frame"] == 6843
    assert manifest["hashes"]["movie"] == c.sha(HERE / "candidates/foothold-top-passage.fm2")
    for name, digest in manifest["output_sha256"].items():
        assert c.sha(fdir / name) == digest
    native = [x for x in all_rows["coin-phase"]["j6768-h3-rbnone"] if x["frame"] <= 6786]
    native += all_rows["ledge-2"]["h8-neutral-r8"]
    frows = {int(x["frame"]): {k: int(v) for k, v in x.items()} for x in csv.DictReader((fdir / "trace.csv").open())}
    aliases = {"xpage": "x_page", "xsub": "x_sub", "yhigh": "y_high", "yspeed": "y_speed", "pointer": "area_pointer"}
    names = {k: aliases.get(k, k) for k in native[0] if aliases.get(k, k) in frows[native[0]["frame"]] and k != "frame"}
    assert len(native) == 79 and len(names) == 27
    assert all(x[k] == frows[x["frame"]][v] for x in native for k, v in names.items())
    result["foothold_fceux"] = dict(manifest=manifest, manifest_sha256=c.sha(fdir / "validation.json"),
        matching_frames=len(native), matching_common_fields=len(names), aliases=names,
        checkpoints=[frows[n] for n in list(range(6784, 6791))+[6804, 6810, 6843]],
        scope="Accepted jump inferred from before/after RAM and movement, not a jump-entry instruction hook.")
    initial = json.loads((HERE / "plan.json").read_text())["pilots"]
    followup = json.loads((HERE / "followup-plan.json").read_text())["families"]
    all_families = list(initial.values()) + list(followup.values()) + [phase] + [f for p in plans.values() for f in p["families"].values()]
    digests = [v for f in all_families for v in f["candidate_sha256"].values()]
    assert len(digests) == 407 and len(set(digests)) == 392
    result["experiment_totals"] = dict(initial_entries=183, conditional_entries=224, total_entries=len(digests),
        distinct_full_movies=len(set(digests)), explicit_controls=11, automatic_harness_controls=22,
        unchanged_observer_entries=407, automatic_observer_controls=22, original_start_fceux_replays=3)
    result["scope"] = "Reachable coin-order and higher-foothold mechanics retained. No next-section or full-run timing gain; no new record."
    return {"foothold-summary.json": (json.dumps(result, indent=2)+"\n").encode(),
            "foothold-screening.csv": c.csv_bytes(screening), "foothold-checkpoints.csv": c.csv_bytes(checkpoints)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    for name, data in collect().items():
        path = HERE / "evidence" / name
        if args.write:
            with path.open("xb") as stream:
                stream.write(data)
        else:
            assert path.read_bytes() == data, name
    print("Verified 119 alignment/foothold entries and FCEUX passage; E026 total 407 explicit entries.")


if __name__ == "__main__":
    main()
