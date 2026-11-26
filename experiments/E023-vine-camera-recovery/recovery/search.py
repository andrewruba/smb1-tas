#!/usr/bin/env python3
"""Bounded controller-only beam from E023's two measured high footholds."""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
spec = importlib.util.spec_from_file_location("h", ROOT / "scripts/try_inputs.py")
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
SEEDS = {
    "fast": (7629, "d12-j36-h40-rb", "1d7674a4eb0302401b74f553d31e7cab3a1178fd08717a56a757e1fd9d44e07a"),
    "slow": (7642, "d12-j36-h40-r", "5a19c27cc8c4e3ae669dcc70337a75dcecd88f01662a7c1afc9fca54775dd96d"),
}
ACTIONS = ["........", "R.......", "R.....B.", "R......A", "R.....BA",
           ".L......", ".L....B.", ".L.....A", ".L....BA", ".......A",
           "......B.", "RL......", "RL....B.", "RL.....A", "RL....BA", "...U...."]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    branch, name, movie_hash = SEEDS[args.seed]
    movie = ROOT / "local/experiments/E023/early-001/candidates" / (name + ".fm2")
    rom = ROOT / "roms/Super Mario Bros. (Japan, USA).nes"
    runner = ROOT / "external/nesl/build/nesl"
    worker = Path(__file__).with_suffix(".lua")
    assert sha(movie) == movie_hash
    assert sha(rom) == h.ROM_SHA256
    _, lines, indices, inputs = h.read_movie(movie)
    last = branch + 384
    assert len(inputs) >= last
    assert all(row[0] == 0 for row in inputs[branch:last]), "reset in search suffix"
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    config = dict(seed=args.seed, branch=branch, last=last, layers=192, chunk=2,
                  width=96, per_bucket=2, world=3, level=1, area_type=2,
                  max_expansions=294912, action_buttons=ACTIONS,
                  actions=[h.button_mask(value) for value in ACTIONS],
                  deduplication="full 2KiB RAM only; heuristic, not complete emulator-state identity",
                  goal="large page>8 then next-frame camera-left correction with camera increase; same area engine8 y_high1",
                  selection="earliest goal frame, highest immediate camera delta, highest camera, lexicographic mask-byte path",
                  score="pending=100000; vine state3 facing1 integerX1017 scroll1..3=10000; else -0.6*abs(X-1014)-1.5*abs(Y-48)+12 if grounded Y<=112+signedVX/32",
                  bucket="floor(X/8),floor(Y/8),state,facing,sign(vx),Aheld,climbTimerZero")
    config_bytes = (json.dumps(config, indent=2) + "\n").encode()
    (out / "config.json").write_bytes(config_bytes)
    job = dict(config, rom=str(rom), out=str(out), inputs=inputs)
    (out / "job.lua").write_text("return " + h.lua_value(job) + "\n")
    meta = dict(status="running", seed=args.seed, movie=str(movie), config=config,
                automatic_controls=2, expansions_are_not_grid_trials=True,
                hashes={key: sha(path) for key, path in dict(
                    movie=movie, rom=rom, runner=runner, worker=worker,
                    driver=Path(__file__), config=out / "config.json", job=out / "job.lua").items()},
                git=h.git_provenance())
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run([str(runner), str(worker)],
                           env=dict(os.environ, SMB1_E023_RECOVERY_JOB=str(out / "job.lua")),
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
        assert (out / "complete.txt").read_text() == "ok\n"
        result = json.loads((out / "result.json").read_text())
        assert result["expanded"] <= config["max_expansions"]
        assert result["restoration_control_passed"] is True
        masks = [int(value) for value in (out / "path.txt").read_text().split()]
        assert len(masks) == result["last_frame"] - branch
        assert all(mask in config["actions"] for mask in masks)
        edits = [dict(frame=branch + index + 1, length=1,
                      buttons="".join(char if mask & (1 << (7 - offset)) else "."
                                      for offset, char in enumerate(h.BUTTONS)))
                 for index, mask in enumerate(masks)]
        candidate = out / "candidate.fm2"
        candidate.write_bytes(h.edited_movie(lines, indices, dict(edits=edits)))
        meta.update(status="complete", result=result, candidate_sha256=sha(candidate),
                    outputs_sha256={path.name: sha(path) for path in out.iterdir()
                                    if path.suffix in (".csv", ".hex") or path.name in ("result.json", "path.txt")})
    except Exception as error:
        meta.update(status="failed", error=str(error))
        raise
    finally:
        (out / "search.json").write_text(json.dumps(meta, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
