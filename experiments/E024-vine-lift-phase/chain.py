#!/usr/bin/env python3
"""E024 finite lift-phase recurrence; controller input only, unverified candidates."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("harness", ROOT / "scripts/try_inputs.py")
h = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(h)
PARENT = ROOT / "local/experiments/E024/return-64-001/candidates/l09-a16-r32-rb.fm2"
PARENT_SHA = "7f7751122752bd406f89f8971afd6b662dd54d14b8086441b523dd019af70785"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def config():
    branch, rounds = 8080, 8
    return dict(
        branch=branch, rounds=rounds, wait_min=1, wait_max=288,
        landing_horizon=96, return_horizon=160, confirmation_frames=2,
        targets=[64, 80, 96], leads=list(range(1, 13)), holds=[8, 16, 24, 32, 40],
        horizontals=[128, 130], neutral=0, lr=192,
        world=3, level=1, area_type=2, branch_y=34, branch_camera=979,
        branch_scroll=1, branch_timer=24, branch_state=3, branch_facing=1,
        last=branch + rounds * (288 + 1 + 96 + 162),
        max_wait_entries=rounds * 288, max_return_entries=rounds * 3 * 600,
        landing_selection="distinct nearest Y64/80/96 in target order; then earliest landing frame, wait",
        return_selection="saved scroll ascending, earliest confirmed frame, abs(Y-48), wait, mask-byte path, ID",
        wait_guard="normal vine X1017, facing1, Y/camera/saved scroll unchanged on every neutral frame",
        correction="large page>8 then same-area next frame, camera<=integer X<=camera+2, positive camera delta",
        return_guard="same area and engine; reject large placement; temporary Y-high0 allowed before goal",
        goal="normal vine X1017 facing1 saved scroll1..3 Y32..255 high1; two neutral frames preserve Y/camera/scroll and end timer0",
        stop="first round without selected valid lift landing or confirmed normal return; otherwise eight rounds",
        failure_selection="closest first lift landing to Y80; if none, first wait trial through its bounded end",
        automatic_controls=2,
    )


def compress_edits(branch, masks):
    edits = []
    for i, mask in enumerate(masks, 1):
        buttons = "".join(c if mask & (1 << (7 - k)) else "." for k, c in enumerate(h.BUTTONS))
        if edits and edits[-1]["buttons"] == buttons:
            edits[-1]["length"] += 1
        else:
            edits.append(dict(frame=branch + i, length=1, buttons=buttons))
    return edits


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    c = config()
    rom = ROOT / "roms/Super Mario Bros. (Japan, USA).nes"
    runner = ROOT / "external/nesl/build/nesl"
    worker = Path(__file__).with_suffix(".lua")
    assert sha(PARENT) == PARENT_SHA and sha(rom) == h.ROM_SHA256
    _, lines, indices, inputs = h.read_movie(PARENT)
    assert len(inputs) >= c["last"]
    assert all(row[0] == 0 for row in inputs[c["branch"]:c["last"]])
    out = a.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / "config.json").write_text(json.dumps(c, indent=2) + "\n")
    (out / "job.lua").write_text("return " + h.lua_value(dict(c, rom=str(rom), out=str(out), inputs=inputs)) + "\n")
    manifest = dict(status="running", movie=str(PARENT), config=c,
                    git=h.git_provenance(), automatic_controls=2,
                    hashes={name: sha(path) for name, path in dict(
                        movie=PARENT, rom=rom, runner=runner, driver=Path(__file__), worker=worker,
                        config=out / "config.json", job=out / "job.lua").items()})
    try:
        with (out / "run.log").open("w") as f:
            subprocess.run([str(runner), str(worker)],
                           env=dict(os.environ, SMB1_E024_CHAIN_JOB=str(out / "job.lua")),
                           stdout=f, stderr=subprocess.STDOUT, check=True, timeout=240)
        assert (out / "complete.txt").read_text() == "ok\n"
        result = json.loads((out / "rounds.json").read_text())
        assert result["restoration_control_passed"] is True
        assert result["wait_entries"] <= c["max_wait_entries"]
        assert result["return_entries"] <= c["max_return_entries"]
        artifacts = []
        for item in result["artifacts"]:
            path = out / (item["stem"] + ".path.hex")
            masks = bytes.fromhex(path.read_text())
            assert len(masks) == item["frame"] - c["branch"]
            assert set(masks) <= {0, 1, 128, 129, 130, 131, 192}
            assert len(bytes.fromhex((out / (item["stem"] + ".ram.hex")).read_text())) == 2048
            movie = out / (item["stem"] + ".fm2")
            movie.write_bytes(h.edited_movie(lines, indices, dict(edits=compress_edits(c["branch"], masks))))
            _, _, _, candidate_inputs = h.read_movie(movie)
            assert candidate_inputs[:c["branch"]] == inputs[:c["branch"]]
            assert all(row[0] == old[0] and row[2] == old[2]
                       for row, old in zip(candidate_inputs, inputs))
            artifacts.append(dict(item, movie_sha256=sha(movie),
                                  masks_sha256=hashlib.sha256(masks).hexdigest(),
                                  ram_sha256=hashlib.sha256(bytes.fromhex(
                                      (out / (item["stem"] + ".ram.hex")).read_text())).hexdigest()))
        # Full per-entry RAM stays in ignored local output. The compact table
        # retains its exact hash and the controller suffix for independent audit.
        with (out / "returns.raw.csv").open() as source, (out / "returns.csv").open("w", newline="") as target:
            reader = csv.DictReader(source)
            fields = [k for k in reader.fieldnames if k != "ram_hex"] + ["ram_sha256", "input_sha256"]
            writer = csv.DictWriter(target, fieldnames=fields, lineterminator="\n")
            writer.writeheader()
            count = 0
            for row in reader:
                ram_bytes = bytes.fromhex(row.pop("ram_hex"))
                assert len(ram_bytes) == 2048
                row["ram_sha256"] = hashlib.sha256(ram_bytes).hexdigest()
                row["input_sha256"] = hashlib.sha256(bytes.fromhex(row["input_hex"])).hexdigest()
                writer.writerow(row)
                count += 1
        assert count == result["return_entries"]
        manifest.update(status="complete", result=result, artifacts=artifacts,
                        outputs_sha256={p.name: sha(p) for p in out.iterdir()
                                        if p.suffix in (".csv", ".hex", ".fm2") or p.name == "rounds.json"})
    except Exception as e:
        manifest.update(status="failed", error=str(e))
        raise
    finally:
        (out / "run.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: result[k] for k in ("rounds_completed", "wait_entries", "return_entries", "stop_reason", "final_frame", "final_camera")}))


if __name__ == "__main__":
    main()
