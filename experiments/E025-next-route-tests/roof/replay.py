#!/usr/bin/env python3
"""Original-start read-only FCEUX replay of an already-tested roof candidate.

Root serializes these launches. The original map observer remains immutable.
"""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SELECTED = {
    "no-ascent-rb": "5dfda8c918c57dd70d740b389a197d8b84b93e7721e6319d88eb5d52e880da9e",
    "corner-j7547-h2": "f23fcd497e5055add1860de350ab111c31f4671c967c5257d983e3b23e97b857",
    "runoff-l7630": "38d076bb0fcab67bf692bba179e8d348cb0526689c45a5dd66f52b2df953389e",
}


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("candidate", choices=SELECTED)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    out = a.out.resolve()
    assert out.parent == ROOT / "local/experiments/E025" and out.name.startswith("roof")
    movie = HERE / "candidates" / (a.candidate + ".fm2")
    assert sha(movie) == SELECTED[a.candidate]
    spec = importlib.util.spec_from_file_location("harness", ROOT / "scripts/try_inputs.py")
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    _, lines, _, inputs = h.read_movie(movie)
    assert inputs[0][0] in (1, 2) and not any(x.startswith(b"savestate ") for x in lines)
    tc = json.loads((ROOT / "toolchain.json").read_text())
    binary = Path(tc["fceux"]["binary_path"])
    rom = ROOT / tc["baseline"]["local_rom_path"]
    worker = HERE / "map.lua"
    assert sha(binary) == tc["fceux"]["binary_sha256"]
    assert sha(rom) == h.ROM_SHA256
    out.mkdir(parents=True, exist_ok=False)
    job = dict(first=7526, last=7665, out=str(out), rom=str(rom), inputs=inputs)
    (out / "job.lua").write_text("return " + h.lua_value(job) + "\n")
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(worker), str(rom)]
    manifest = dict(status="running", candidate=a.candidate, movie=str(movie), first=7526, last=7665,
                    original_start=True, new_input_trials=0, command=command, settings=dict(PAL=0, NewPPU=0),
                    hashes={k: sha(v) for k, v in dict(movie=movie, rom=rom, runner=binary, worker=worker,
                                                       driver=Path(__file__), job=out / "job.lua").items()})
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(command, env=dict(os.environ, E025_ROOF_JOB=str(out / "job.lua"),
                                            FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out / "qt-config")),
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=55)
        assert (out / "complete.txt").read_text() == "ok\n"
        manifest.update(status="complete", output_sha256={p.name: sha(p) for p in out.glob("*.csv")})
    except Exception as e:
        manifest.update(status="failed", error=str(e))
        raise
    finally:
        (out / "validation.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(dict(status="complete", candidate=a.candidate, new_input_trials=0)))


if __name__ == "__main__":
    main()
