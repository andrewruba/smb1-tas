#!/usr/bin/env python3
"""Read-only original-start FCEUX observations for E025 fresh-lead gates.

Run one case at a time. No changed input movies are generated or replayed.
"""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
CASES = {
    "r000": ("movies/reference/happylee-smb-warps-1715M.fm2", 17868,
             "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"),
    "slot3": ("experiments/E016-bill-synchronization/upstream/candidates/upstream-slot3-lower-tie.fm2", 13400,
              "76008de0b647fb1b23c07d26a7a4f0ccede98e51020b12abf34a977a1e13c93d"),
    "direct": ("experiments/E016-bill-synchronization/pace-control/candidates/direct-ordinary-no-fireworks.fm2", 13400,
               "f77e118c0e7719c1eea319a319cc66ef437b3ea4386b5e67d20aaf51d8191398"),
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    relative_movie, end, expected = CASES[args.case]
    movie = ROOT / relative_movie
    assert sha(movie) == expected
    spec = importlib.util.spec_from_file_location("e025_fresh_harness", ROOT / "scripts/try_inputs.py")
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    _, _, _, inputs = harness.read_movie(movie)
    assert inputs[0][0] in (1, 2) and len(inputs) >= end
    tc = json.loads((ROOT / "toolchain.json").read_text())
    binary = Path(tc["fceux"]["binary_path"])
    rom = ROOT / tc["baseline"]["local_rom_path"]
    worker = HERE / "observe.lua"
    assert sha(binary) == tc["fceux"]["binary_sha256"]
    assert sha(rom) == harness.ROM_SHA256
    out = args.out.resolve()
    assert out.parent == ROOT / "local/experiments/E025" and out.name.startswith("fresh")
    out.mkdir(parents=True, exist_ok=False)
    config = out / "config"
    config.mkdir()
    (config / "fceux.cfg").write_text("SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n")
    qt = out / "qt-config/TasEmulators.org"
    qt.mkdir(parents=True)
    (qt / "fceux.ini").write_text("[Application]\nLanguage=en\nNativeSettingsMigrated=true\n")
    command = [str(binary), "--sound", "0", "--pal", "0", "--newppu", "0", "--no-config", "1",
               "--playmov", str(movie), "--loadlua", str(worker), str(rom)]
    manifest = dict(status="running", case=args.case, start_frame=1, end_frame=end,
                    movie=str(movie), command=command, settings=dict(PAL=0, NewPPU=0),
                    input_interventions=0, playback="Unchanged original-start FM2; read-only observers; no savestate.",
                    hashes={name: sha(path) for name, path in dict(
                        movie=movie, rom=rom, emulator=binary, driver=Path(__file__), worker=worker,
                        game_source=ROOT / "external/smb1-disassembly/src/prg.asm",
                        game_listing=ROOT / "local/reference/smb1-disassembly/smb1.lst").items()},
                    git=harness.git_provenance())
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run(command, env=dict(os.environ, SMB1_E025_FRESH_OUT=str(out),
                SMB1_E025_FRESH_END=str(end), SMB1_E025_FRESH_COINS="1" if args.case == "r000" else "0",
                FCEUX_CONFIG_DIR=str(config), XDG_CONFIG_HOME=str(out / "qt-config")),
                stdout=log, stderr=subprocess.STDOUT, check=True, timeout=180)
        assert (out / "complete.txt").read_text() == "ok\n"
        with (out / "trace.csv").open() as stream:
            rows = list(csv.DictReader(stream))
        assert [int(r["frame"]) for r in rows] == list(range(1, end + 1))
        manifest.update(status="complete", output_sha256={p.name: sha(p) for p in sorted(out.glob("*.csv"))},
                        internal_axe_frame=next((int(r["frame"]) for r in rows
                            if (r["world"], r["level"], r["mode"]) == ("7", "3", "2")), None))
        if args.case == "r000":
            assert manifest["internal_axe_frame"] == 17867
    except Exception as error:
        manifest.update(status="failed", error=str(error))
        raise
    finally:
        (out / "validation.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print(json.dumps({k: manifest[k] for k in ("case", "status", "start_frame", "end_frame", "internal_axe_frame")}))


if __name__ == "__main__":
    main()
