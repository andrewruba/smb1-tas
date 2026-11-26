#!/usr/bin/env python3
"""Read-only replay of the pinned E017 roof parent; no candidate inputs."""
import argparse
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
PARENT_SHA = "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=("native", "fceux"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    assert out.parent == ROOT / "local/experiments/E025" and out.name.startswith("roof")
    spec = importlib.util.spec_from_file_location("harness", ROOT / "scripts/try_inputs.py")
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    assert sha(PARENT) == PARENT_SHA
    _, lines, _, inputs = harness.read_movie(PARENT)
    assert inputs[0][0] in (1, 2) and not any(x.startswith(b"savestate ") for x in lines)
    tc = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / tc["baseline"]["local_rom_path"]
    assert sha(rom) == harness.ROM_SHA256
    worker = HERE / "map.lua"
    binary = ROOT / "external/nesl/build/nesl" if args.engine == "native" else Path(tc["fceux"]["binary_path"])
    expected = "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71" if args.engine == "native" else tc["fceux"]["binary_sha256"]
    assert sha(binary) == expected
    out.mkdir(parents=True, exist_ok=False)
    job = dict(first=7526, last=7665, out=str(out), rom=str(rom), inputs=inputs)
    (out / "job.lua").write_text("return " + harness.lua_value(job) + "\n")
    if args.engine == "native":
        command = [str(binary), str(worker), str(rom)]
        extra = {}
    else:
        config = out / "config"
        config.mkdir()
        (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
        qt = out / "qt-config/TasEmulators.org"
        qt.mkdir(parents=True)
        (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
        command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
                   "--playmov", str(PARENT), "--loadlua", str(worker), str(rom)]
        extra = dict(FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out / "qt-config"))
    manifest = dict(status="running", engine=args.engine, movie=str(PARENT), first=7526, last=7665,
                    unchanged_observations=1, new_input_trials=0,
                    restoration_controls=1 if args.engine == "native" else 0,
                    hashes={k: sha(p) for k, p in dict(movie=PARENT, rom=rom, runner=binary, driver=Path(__file__),
                                                      worker=worker, job=out / "job.lua").items()},
                    command=command, git=harness.git_provenance())
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(command, env=dict(os.environ, E025_ROOF_JOB=str(out / "job.lua"), **extra),
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=55)
        assert (out / "complete.txt").read_text() == "ok\n"
        manifest.update(status="complete", output_sha256={p.name: sha(p) for p in out.glob("*.csv")})
    except Exception as error:
        manifest.update(status="failed", error=str(error))
        raise
    finally:
        (out / "observation.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps(dict(status="complete", engine=args.engine, observations=1, new_input_trials=0)))


if __name__ == "__main__":
    main()
