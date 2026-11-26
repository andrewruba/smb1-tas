#!/usr/bin/env python3
"""Audit E026's124 recoveries and first independent coin reproduction."""
import argparse
import collections
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E026"
spec = importlib.util.spec_from_file_location("initial", HERE / "catalog_initial.py")
c = importlib.util.module_from_spec(spec)
spec.loader.exec_module(c)


def traces(path):
    out = collections.defaultdict(list)
    for r in csv.DictReader(path.open()):
        name = r.pop("trial_id")
        out[name].append({k: int(v) for k, v in r.items()})
    return out


def collect():
    plan = json.loads((HERE / "followup-plan.json").read_text())
    result = dict(experiment="E026", explicit_entries=124, changed_entries=120, explicit_controls=4,
                  harness_automatic_controls=8, unchanged_observer_entries=124, observer_automatic_controls=8,
                  initial_evidence_sha256=c.sha(HERE / "evidence/initial-summary.json"),
                  catalog_sha256=c.sha(Path(__file__)), families={})
    screening, checkpoints = [], []
    for index, (parent, family) in enumerate(plan["families"].items(), 1):
        run = LOCAL / f"followup-{index}-001"
        obs = LOCAL / f"followup-{index}-observed-001"
        m = json.loads((run / "run.json").read_text())
        o = json.loads((obs / "observation.json").read_text())
        assert m["status"] == o["status"] == "complete"
        assert m["config"] == json.loads((HERE / family["config"]).read_text())
        assert m["hashes_sha256"]["movie"] == family["parent_sha256"]
        assert m["hashes_sha256"]["config"] == family["config_sha256"]
        assert c.sha(run / "run.json") == o["source_run_sha256"]
        for name, digest in o["outputs_sha256"].items():
            assert c.sha(obs / name) == digest
        rr = traces(obs / "checkpoints.csv")
        ids = [t["id"] for t in m["config"]["trials"]]
        assert set(rr) == set(ids) | {"baseline"}
        assert rr["baseline"] == rr["inherited-noop"]
        native = {r["trial_id"]: r["ram_hex"] for r in csv.DictReader((run / "observations.csv").open())}
        observed = {r["trial_id"]: r["ram_hex"] for r in csv.DictReader((obs / "terminal.csv").open())}
        assert native == observed and native["baseline"] == native["inherited-noop"]
        for name, digest in family["candidate_sha256"].items():
            assert c.sha(run / "candidates" / (name + ".fm2")) == digest
        for name in ids:
            rows = rr[name]
            assert [r["frame"] for r in rows] == list(range(family["branch_frame"]+1, family["end_frame"]+1))
            r = rows[-1]
            screening.append(dict(parent=parent, id=name, x=c.xp(r), y=r["y"], state=r["state"],
                speed=c.signed(r["speed"]), camera=c.cam(r), offset=c.xp(r)-c.cam(r),
                zero_speed_frames=sum(x["speed"] == 0 for x in rows),
                movie_sha256=family["candidate_sha256"][name],
                terminal_ram_sha256=hashlib.sha256(bytes.fromhex(native[name])).hexdigest()))
        selected = "l6787-j6790-h1-s4-r6803" if index <= 3 else "a1-lr3589-n1"
        for r in rr[selected]:
            if r["frame"] <= (6805 if index <= 3 else 3610) or r["frame"] == family["end_frame"]:
                checkpoints.append(dict(parent=parent, id=selected, **r))
        best = max(ids, key=lambda n:c.xp(rr[n][-1]))
        last = rr[best][-1]
        result["families"][parent] = dict(explicit_entries=len(ids), search_commit=m["source"]["commit"],
            harness_manifest_sha256=c.sha(run / "run.json"), observer_manifest_sha256=c.sha(obs / "observation.json"),
            harness_tool_hashes=m["hashes_sha256"], observer_output_hashes=o["outputs_sha256"],
            best_exit=dict(id=best, x=c.xp(last), y=last["y"], speed=c.signed(last["speed"]), camera=c.cam(last)))
        if index == 4:
            assert c.sha(HERE / "candidates/clip-surviving-release.fm2") == family["candidate_sha256"][selected]
            r = rr[selected][-1]
            assert (c.xp(r), c.cam(r), r["speed"], r["y"]) == (2755.8125,2623,40,64)
    fdir = LOCAL / "fceux-coin-first-001"
    fmanifest = json.loads((fdir / "validation.json").read_text())
    assert fmanifest["status"] == "complete" and fmanifest["start_frame"] == 1 and fmanifest["end_frame"] == 6843
    assert fmanifest["hashes"]["movie"] == c.sha(HERE / "candidates/priornone-j6767-h2-inherit.fm2")
    for name,digest in fmanifest["output_sha256"].items():assert c.sha(fdir/name)==digest
    native = traces(LOCAL / "coin-observed-001/checkpoints.csv")["priornone-j6767-h2-inherit"]
    frows = {int(r["frame"]):{k:int(v) for k,v in r.items()} for r in csv.DictReader((fdir / "trace.csv").open())}
    aliases={"xpage":"x_page","xsub":"x_sub","yhigh":"y_high","yspeed":"y_speed","pointer":"area_pointer"}
    names={k:aliases.get(k,k) for k in native[0] if aliases.get(k,k) in frows[native[0]["frame"]] and k!="frame"}
    assert len(native)==79 and len(names)==27
    assert all(r[k]==frows[r["frame"]][other] for r in native for k,other in names.items())
    coins=[r for r in csv.DictReader((fdir / "coins.csv").open()) if r["frame"]=="6785"]
    assert len(coins)==2 and [r["phase"] for r in coins]==["before","after"]
    assert coins[0]["probe1"]=="194" and coins[1]["probe1"]=="0"
    assert all(r[k]=="82" for r in coins for k in ["probe2","probe5","probe6"])
    assert all(coins[1][k]=="0" for k in ["foot_after","side_after","land_after","impede_after"])
    assert (frows[6785]["speed"],frows[6785]["side_timer"],frows[6786]["speed"],frows[6786]["side_timer"])==(40,0,0,16)
    result["coin_fceux"]=dict(manifest=fmanifest, manifest_sha256=c.sha(fdir / "validation.json"),
        matching_frames=79,matching_common_fields=27,aliases=names,coins=coins,
        checkpoints=[frows[n] for n in range(6784,6790)])
    result["scope"]="No new section/full-run timing. Coin omission verified, but99 recoveries miss head-bonk geometry;1-2 passage restored with slower X and larger offset."
    return {"recovery-summary.json":(json.dumps(result,indent=2)+"\n").encode(),
            "recovery-screening.csv":c.csv_bytes(screening),"recovery-checkpoints.csv":c.csv_bytes(checkpoints)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--write",action="store_true");a=p.parse_args()
    for name,data in collect().items():
        f=HERE/"evidence"/name
        if a.write:
            with f.open("xb") as stream:stream.write(data)
        else:assert f.read_bytes()==data,name
    print("Verified124 recoveries and original-start coin omission:79frames x27 common fields.")


if __name__ == "__main__":main()
