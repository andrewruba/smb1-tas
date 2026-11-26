#!/usr/bin/env python3
"""Audit E026's two original pilots and create/check compact evidence."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E026"
SELECTED = {"coin": ["priornone-j6767-h2-inherit", "priornone-j6768-h4-inherit", "priornone-j6769-h1-inherit"],
            "clip": ["j3560-h4-p4-phase0"]}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def xp(row):
    return row["xpage"] * 256 + row["x"] + row["xsub"] / 256


def cam(row):
    return row["camera_page"] * 256 + row["camera_x"]


def signed(value):
    return value if value < 128 else value - 256


def csv_bytes(rows):
    out = io.StringIO()
    w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return out.getvalue().encode()


def collect():
    plan = json.loads((HERE / "plan.json").read_text())
    summary = dict(experiment="E026", scope="Initial73 coin +91 clip entries; later recoveries separate.",
                   explicit_entries=164, changed_entries=162, explicit_controls=2,
                   automatic_harness_controls=4, unchanged_observer_entries=164,
                   automatic_observer_controls=4, pilots={},
                   source_sha256=sha(ROOT / "external/smb1-disassembly/src/prg.asm"),
                   catalog_sha256=sha(Path(__file__)))
    screening, checkpoints = [], []
    for arm in ("coin", "clip"):
        run, obs = LOCAL / (arm + "-001"), LOCAL / (arm + "-observed-001")
        m = json.loads((run / "run.json").read_text())
        o = json.loads((obs / "observation.json").read_text())
        assert m["status"] == o["status"] == "complete"
        assert m["config"] == json.loads((HERE / "configs" / (arm + ".json")).read_text())
        assert m["hashes_sha256"]["config"] == plan["pilots"][arm]["config_sha256"]
        assert sha(run / "run.json") == o["source_run_sha256"]
        for name, digest in o["outputs_sha256"].items():
            assert sha(obs / name) == digest
        rows = collections.defaultdict(list)
        for r in csv.DictReader((obs / "checkpoints.csv").open()):
            name = r.pop("trial_id")
            rows[name].append({k: int(v) for k, v in r.items()})
        ids = [t["id"] for t in m["config"]["trials"]]
        assert set(rows) == set(ids) | {"baseline"}
        assert rows["baseline"] == rows["inherited-noop"]
        for values in rows.values():
            assert [r["frame"] for r in values] == list(range(o["branch_frame"] + 1, o["end_frame"] + 1))
        terminal = {r["trial_id"]: r["ram_hex"] for r in csv.DictReader((obs / "terminal.csv").open())}
        native = {r["trial_id"]: r["ram_hex"] for r in csv.DictReader((run / "observations.csv").open())}
        assert terminal == native
        assert terminal["baseline"] == terminal["inherited-noop"]
        for name, digest in plan["pilots"][arm]["candidate_sha256"].items():
            assert sha(run / "candidates" / (name + ".fm2")) == digest
        base = rows["baseline"][-1]
        for name in ids:
            rr = rows[name]
            collision = next((r for r in rr if r["side_timer"] == 16), None)
            coin = next((r for r in rr if r["corner_coin"] == 0), None) if arm == "coin" else None
            last = rr[-1]
            screening.append(dict(arm=arm, id=name, final_x=xp(last), x_delta=xp(last)-xp(base),
                final_y=last["y"], final_state=last["state"], final_speed=signed(last["speed"]),
                camera=cam(last), camera_delta=cam(last)-cam(base), offset=xp(last)-cam(last),
                first_side_timer16=collision["frame"] if collision else "",
                corner_coin_frame=coin["frame"] if coin else "",
                speed_at_coin=signed(coin["speed"]) if coin else "",
                timer_at_coin=coin["side_timer"] if coin else "",
                zero_speed_frames=sum(r["speed"] == 0 for r in rr),
                movie_sha256=plan["pilots"][arm]["candidate_sha256"][name],
                terminal_ram_sha256=hashlib.sha256(bytes.fromhex(terminal[name])).hexdigest()))
        for name in ["baseline"] + SELECTED[arm]:
            if name != "baseline":
                assert sha(HERE / "candidates" / (name + ".fm2")) == plan["pilots"][arm]["candidate_sha256"][name]
            for r in rows[name]:
                window = 6782 <= r["frame"] <= 6804 if arm == "coin" else 3570 <= r["frame"] <= 3595
                if window or r["frame"] == o["end_frame"]:
                    checkpoints.append(dict(arm=arm, id=name, **r))
        summary["pilots"][arm] = dict(explicit_entries=len(ids), distinct_movies=plan["pilots"][arm]["distinct_movies"],
            branch_frame=o["branch_frame"], end_frame=o["end_frame"], search_commit=m["source"]["commit"],
            harness_manifest_sha256=sha(run / "run.json"), observer_manifest_sha256=sha(obs / "observation.json"),
            exact_harness_tool_hashes=m["hashes_sha256"], observer_tool_hashes={k: v for k, v in o.items() if k.endswith("sha256")},
            baseline_exit=dict(x=xp(base), y=base["y"], speed=signed(base["speed"]), camera=cam(base)),
            changed_exit_x_best=max(xp(rows[n][-1]) for n in ids if n != "inherited-noop"),
            selected=SELECTED[arm])
    summary["findings"] = [
        "Coin seed priornone-j6767-h2-inherit collects6785 at speed40 and no side timer; first reset moves6786. The inherited reversal then fails to flip moving direction, losing the later clip.",
        "Clip seed j3560-h4-p4-phase0 grounds3577/3581/3585. Its old LR release changes moving direction during the final head-bonk cycle and loses the route.",
        "These are contact states; all changed inherited continuations trail at the local horizons. No new section or full-run timing is measured."]
    return {"initial-summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "initial-screening.csv": csv_bytes(screening), "initial-checkpoints.csv": csv_bytes(checkpoints)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    out = HERE / "evidence"
    out.mkdir(exist_ok=True)
    products = collect()
    for name, data in products.items():
        f = out / name
        if a.write:
            with f.open("xb") as stream:
                stream.write(data)
        else:
            assert f.read_bytes() == data, name
    print("Verified164 initial entries, exact exports/terminal RAM and repeated baseline observations.")


if __name__ == "__main__":
    main()
