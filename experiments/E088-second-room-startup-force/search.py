#!/usr/bin/env python3
"""Run the bounded short-hop screen and reuse E037's exact beam worker."""
import argparse
from itertools import product
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E088"
E037 = ROOT / "experiments/E037-startup-input-beam"
PARENT = ROOT / "experiments/E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2"
R000 = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
E037_DRIVER = runpy.run_path(str(E037 / "search.py"))
HARNESS = E037_DRIVER["h"]
sha = E037_DRIVER["sha"]
PINS = {
    PARENT: "0d24eade017b1957a273c94f8c0c7e20fd8ccb439f06d2421016364c114d325a",
    R000: "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b",
    E037 / "search.py": "6f8abf5aa66504009cb9dc98a4b955b80e64a5809342edcc70b55dacee3a66b1",
    E037 / "search.lua": "fe516f6f76f8009e62fd9fa1240475a8f1fc01f494255f20aba6f4635ca9a87c",
    E037 / "plan.json": "4394f1177856aeb120f59089465c5be4a8b17cde03e3b62d1064ed8dfd5a2301",
}
BEAM = dict(branch=15917, last=15976, maximum_expansions=483328)
FIXED_BRANCH = 15932
END = 16420
PLAY = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
FISH = {**PLAY, "0x000e": 8, "0x0750": 101, "0x0751": 12, "0x006d": 12}
PIPE = {**PLAY, "0x000e": 3, "0x0750": 101, "0x0751": 12, "0x006d": 9,
        "0x0086": {"min": 132, "max": 140}, "0x00ce": 64}


def buttons(mask):
    return "".join(button if mask & (128 >> index) else "."
                   for index, button in enumerate(HARNESS.BUTTONS))


def milestone(id, start, end, when, kind="diagnostic"):
    return dict(id=id, kind=kind, start_frame=start, end_frame=end, when=when)


def fixed_plan(inputs):
    first, last = FIXED_BRANCH + 1, 15949
    inherited = tuple(row[1] for row in inputs[first - 1:last])
    before_land = [(0, 0)] + list(product(range(15935, 15940), (0, 128, 64)))
    facing = [(0, 0)] + list(product(range(15941, 15944), (64, 192)))
    trials = []
    seen = {inherited}
    for (air_frame, air_mask), landing, (prep_frame, prep_mask) in product(
            before_land, (130, 128, 129, 192), facing):
        pads = dict(zip(range(first, last + 1), inherited))
        if air_frame:
            pads[air_frame] = air_mask
        pads[15940] = landing
        for frame in range(15941, last + 1):
            pads[frame] = 128
        if prep_frame:
            pads[prep_frame] = prep_mask
        key = tuple(pads.values())
        if key in seen:
            continue
        seen.add(key)
        edits = [dict(frame=frame, length=1, buttons=buttons(pads[frame]))
                 for frame, original in zip(pads, inherited) if pads[frame] != original]
        label = f"air{air_frame}-{air_mask}-land{landing}-prep{prep_frame}-{prep_mask}"
        trials.append(dict(id=label, edits=edits))
    next_pipe = {**PLAY, "0x000e": 8, "0x006d": 7, "0x0086": {"min": 148, "max": 188},
                 "0x00ce": 128, "0x001d": 0}
    return dict(
        schema_version=2, branch_frame=FIXED_BRANCH, end_frame=END, trials=trials,
        milestones=[milestone("next_pipe", 15960, 15990, next_pipe),
                    milestone("raised_pipe", 16170, 16186, PIPE),
                    milestone("fish_room", 16340, END, FISH, "section")],
        trace_windows=[dict(start_frame=start, end_frame=end) for start, end in
                       ((15938, 15950), (15954, 15954), (15971, 15971), (15976, 15976),
                        (16070, 16070), (16163, 16164), (16182, 16185))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=FIXED_BRANCH + (len(trials) + 2) * (END - FIXED_BRANCH)),
    )


def run_beam(plan, lines, indices, inputs, runner, rom):
    out = OUT / "beam-001"
    out.mkdir(parents=True, exist_ok=False)
    worker = E037 / "search.lua"
    job = dict(rom=str(rom), out=str(out), inputs=inputs, **BEAM,
               actions=plan["actions"], width=256, per_bucket=plan["per_bucket"],
               speed_weight=plan["speed_weight"], keep=plan["keep_final"],
               bucket_addresses=list(plan["bucket_fields"].values()))
    job_path = out / "job.lua"
    job_path.write_text("return " + HARNESS.lua_value(job) + "\n")
    source = HARNESS.git_provenance()
    with (out / "runner.log").open("w") as stream:
        subprocess.run([str(runner), str(worker)], cwd=ROOT,
                       env=dict(os.environ, SMB1_E037_JOB=str(job_path)),
                       stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=900)
    expanded, baseline, best = (out / "complete.txt").read_text().splitlines()
    assert int(expanded) <= BEAM["maximum_expansions"] and not source["dirty"]
    candidates = E037_DRIVER["export_paths"](out, BEAM, lines, indices, plan["actions"])
    evidence = dict(status="complete", source=source, expansions=int(expanded),
                    baseline_x=float(baseline), best_x=float(best), candidate_sha256=candidates,
                    hashes={file.name: sha(file) for file in (job_path, PARENT, rom, runner, worker)},
                    outputs_sha256={file.name: sha(file) for file in out.glob("*.csv")})
    (out / "search.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(f"{expanded} beam expansions. Final X {best}, reference X {baseline}.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--fixed", action="store_true")
    mode.add_argument("--beam", action="store_true")
    args = parser.parse_args()
    for path, digest in PINS.items():
        assert sha(path) == digest
    _, lines, indices, inputs = HARNESS.read_movie(PARENT)
    _, _, _, reference = HARNESS.read_movie(R000)
    assert inputs[:16070] == reference[:16070]
    plan = json.loads((E037 / "plan.json").read_text())
    assert (BEAM["last"] - BEAM["branch"]) * 256 * len(plan["actions"]) == BEAM["maximum_expansions"]
    assert all(row[0] == 0 and row[1] in plan["actions"] for row in inputs[BEAM["branch"]:END])
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    runner = ROOT / toolchain["nesl"]["executable_path"]
    assert sha(rom) == HARNESS.ROM_SHA256 == toolchain["baseline"]["rom_file_sha256"]
    assert sha(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    fixed = fixed_plan(inputs)
    assert len(fixed["trials"]) <= 448
    if args.check:
        print(f"{len(fixed['trials'])} fixed changes, limits {fixed['limits']}; beam ceiling {BEAM['maximum_expansions']}")
    elif args.fixed:
        OUT.mkdir(parents=True, exist_ok=True)
        config = OUT / "fixed.json"
        with config.open("x") as stream:
            stream.write(json.dumps(fixed, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                        "--config", str(config), "--out", str(OUT / "fixed-001"),
                        "--timeout", "240"], cwd=ROOT, check=True)
    else:
        run_beam(plan, lines, indices, inputs, runner, rom)


if __name__ == "__main__":
    main()
