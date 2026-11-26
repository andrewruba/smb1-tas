#!/usr/bin/env python3
"""Check the original-start FCEUX reproduction of E026's repaired 1-2 clip."""
import argparse
import csv
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("recovery", HERE / "catalog_recovery.py")
r = importlib.util.module_from_spec(spec)
spec.loader.exec_module(r)


def collect():
    native = [x for x in r.traces(r.LOCAL / "clip-observed-001/checkpoints.csv")["j3560-h4-p4-phase0"]
              if x["frame"] <= 3585]
    native += r.traces(r.LOCAL / "followup-4-observed-001/checkpoints.csv")["a1-lr3589-n1"]
    fdir = r.LOCAL / "fceux-clip-release-001"
    manifest = json.loads((fdir / "validation.json").read_text())
    assert manifest["status"] == "complete" and manifest["start_frame"] == 1 and manifest["end_frame"] == 3635
    assert manifest["hashes"]["movie"] == r.c.sha(HERE / "candidates/clip-surviving-release.fm2")
    for name, digest in manifest["output_sha256"].items():
        assert r.c.sha(fdir / name) == digest
    frows = {int(x["frame"]): {k: int(v) for k, v in x.items()}
             for x in csv.DictReader((fdir / "trace.csv").open())}
    alias = {"xpage": "x_page", "xsub": "x_sub", "yhigh": "y_high", "yspeed": "y_speed", "pointer": "area_pointer"}
    names = {k: alias.get(k, k) for k in native[0]
             if alias.get(k, k) in frows[native[0]["frame"]] and k != "frame"}
    assert [x["frame"] for x in native] == list(range(3560, 3636)) and len(names) == 27
    assert all(x[k] == frows[x["frame"]][v] for x in native for k, v in names.items())
    terminal = native[-1]
    assert (r.c.xp(terminal), r.c.cam(terminal), terminal["y"], terminal["speed"]) == (2755.8125, 2623, 64, 40)
    summary = dict(experiment="E026", movie="candidates/clip-surviving-release.fm2",
        catalog_sha256=r.c.sha(Path(__file__)), manifest=manifest, manifest_sha256=r.c.sha(fdir / "validation.json"),
        matching_frames=len(native), matching_common_fields=len(names), aliases=names,
        native_observer_manifests={str(p.relative_to(r.c.ROOT)): r.c.sha(p) for p in [
            r.LOCAL / "clip-observed-001/observation.json", r.LOCAL / "followup-4-observed-001/observation.json"]},
        endpoint=dict(frame=3635, x=2755.8125, camera=2623, offset=132.8125, y=64, speed=40,
                      x_vs_r000=-1.625, camera_vs_r000=-6, offset_vs_r000=4.375),
        scope="Original-start local state reproduction only. No next-section or full-run timing claim.")
    checkpoints = [dict(native=x, fceux=frows[x["frame"]]) for x in native if x["frame"] <= 3605 or x["frame"] == 3635]
    summary["checkpoints"] = checkpoints
    return (json.dumps(summary, indent=2) + "\n").encode()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    args = p.parse_args()
    data = collect()
    path = HERE / "evidence/clip-fceux-summary.json"
    if args.write:
        with path.open("xb") as stream:
            stream.write(data)
    else:
        assert path.read_bytes() == data
    print("Verified clip FCEUX reproduction: 76 frames x 27 common fields; local X -1.625, camera offset +4.375.")


if __name__ == "__main__":
    main()
