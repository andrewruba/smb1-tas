#!/usr/bin/env python3
"""Combine a new stock NES warp-roof landing phase with measured turns."""

import argparse
from functools import cache
import importlib.util
import json
import subprocess
import sys

from scout import BRANCH, MOVIE, MOVIE_SHA, OUT, ROOT, WARP, digest, edits


ARCHIVE = ROOT / "local/experiments/E132/phase-001"
SCOUT = OUT / "scout-001"
SEED = "j7542-a1"
LANDED, SETUP, END = 7558, 7620, 7662
MAX_TRANSITIONS, MAX_STATES = 12_000_000, 1_000_000
spec = importlib.util.spec_from_file_location(
    "corner_e145", ROOT / "experiments/E145-four-two-roof-corner-contact/corner.py")
corner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(corner)
roof = corner.roof


def rows(folder, name):
    report = json.loads((folder / "run.json").read_text())
    path = folder / name
    assert report["status"] == "complete" and report["outputs_sha256"][name] == digest(path)
    with path.open(newline="") as stream:
        yield from corner.csv.DictReader(stream)


@cache
def cap_paths(wide):
    row = next(r for r in rows(SCOUT, "milestones.csv")
               if r["episode_id"] == SEED and r["milestone_id"] == "first-roof")
    ram = bytes.fromhex(row["ram_hex"])
    assert int(row["frame"]) == LANDED and (ram[0x416], ram[0x70A], ram[0x490]) == (0, 144, 255)
    assert (roof.position(ram), ram[0xCE], ram[0x1D], ram[0x57]) == (787 * 16 + 1, 32, 0, 40)
    h = roof.ram_state(ram)
    # Coasting while airborne keeps raw 40 but omits the addition of 228.
    coasts = range(16) if wide else (0,)
    frontier = {(h[0], (h[1] + 28 * coast) & 255, *h[2:]): (coast, b"") for coast in coasts}
    for _ in range(LANDED + 1, SETUP + 1):
        following = {}
        for h, (coast, path) in frontier.items():
            for raw in (64, 65):
                nxt = roof.advance(h, roof.input_class(raw, True, True))
                if nxt[0] == 40:
                    following.setdefault(nxt, (coast, path + bytes((raw,))))
        frontier = following
    return frontier


@cache
def parents(wide):
    available = cap_paths(wide)
    result = {}
    for row in rows(ARCHIVE, "trace.csv"):
        if int(row["frame"]) != SETUP:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        h = roof.ram_state(ram)
        assert roof.position(ram) == 942 * 16 + 1 and ram[0xCE] == 32
        assert ram[0x06D6] == 6 and ram[0x416] == 248
        if h in available:
            result[row["episode_id"]] = (h, available[h])
    return result


def assert_same_collision_bands(tiles):
    for d in (0, 48):
        state = (958 * 16, (0, 0, 0, 3, 1, True, 0), 2, 32, 0, 0, d, 255)
        profile = []
        for _ in range(29):
            state = corner.step(state, 0, tiles, 144)
            assert state is not None
            _, _, grounded, y, _, _, _, _ = state
            profile.append((grounded, min(y // 16, 8), y + 24 >> 4, y % 16 < 5))
        if d == 0:
            reference = profile
        else:
            assert profile == reference


def screen(wide):
    stock, tiles, trace_hash = roof.control()
    checks = corner.validate(tiles, stock)
    assert_same_collision_bands(tiles)
    matched = parents(wide)
    starts = [(label, f, (*state[:6], 0, state[-1])) for label, f, state in corner.observed()
              if label in matched]
    by_frame = {}
    for label, frame, state in starts:
        by_frame.setdefault(frame, []).append((label, state))
    assert by_frame
    active, supports = {}, {}
    transitions = peak = recontacts = 0
    for frame in range(min(by_frame), END):
        for label, state in by_frame.get(frame, ()):
            active.setdefault((state, False), (label, frame, b""))
        following = {}
        for (state, contact), (label, origin, path) in active.items():
            for raw in range(4) if state[3] < 56 else (2,):
                transitions += 1
                after = corner.step(state, raw, tiles, 144)
                if after is None:
                    continue
                touched = contact or after[-1] != 255
                witness = (label, origin, path + bytes((raw,)))
                if after[2] != 0:
                    following.setdefault((after, touched), witness)
                elif after[3] == 128 and after[0] >= 916 * 16:
                    supports.setdefault((frame + 1, after, touched), witness)
                elif after[3] == 32:
                    recontacts += 1
        active = following
        peak = max(peak, len(active))
        assert peak <= MAX_STATES and transitions <= MAX_TRANSITIONS, (frame, peak, transitions)
    ranked = sorted((roof.optimistic_x(f, state[0], state[1][0]), f, state, contact, witness)
                    for (f, state, contact), witness in supports.items())
    leaders = []
    for desired, count in ((False, 8), (True, 12)):
        selected = {}
        for bound, frame, state, contact, (label, origin, path) in ranked:
            if contact != desired:
                continue
            key = (frame, state[0], state[1][0], state[1][1])
            selected.setdefault(key, dict(bound_ticks=bound, frame=frame, x_ticks=state[0],
                                          motion=list(state[1]), contact=contact, source=label,
                                          release=origin, pads=list(path)))
            if len(selected) == count:
                break
        leaders.extend(selected.values())
    return dict(validation=checks, control_trace_sha256=trace_hash,
                cap_states=len(cap_paths(wide)), starts=len(starts), advances=transitions,
                peak=peak, supports=len(supports), roof_recontacts=recontacts,
                qualifying=sum(bound <= roof.MOUTH for bound, *_ in ranked), leaders=leaders)


def replay(report, wide):
    scout = json.loads((SCOUT / "run.json").read_text())
    seed = SCOUT / "candidates" / f"{SEED}.fm2"
    assert digest(seed) == scout["candidate_sha256"][seed.name]
    frozen = corner.pads_from_movie(seed)[BRANCH:LANDED]
    source = json.loads((ARCHIVE / "run.json").read_text())
    trials = []
    for index, lead in enumerate(report["leaders"], 1):
        label = lead["source"]
        path = ARCHIVE / "candidates" / f"{label}.fm2"
        assert digest(path) == source["candidate_sha256"][path.name]
        coast, recovery = parents(wide)[label][1]
        pads = list(frozen)
        for frame in range(7543, 7543 + coast):
            pads[frame - BRANCH - 1] = "......B."
        pads += [roof.mask(pad) for pad in recovery]
        pads += corner.pads_from_movie(path)[SETUP:lead["release"]]
        pads += [roof.mask(pad) for pad in lead["pads"]]
        pads += [".L......"] * (END - lead["frame"])
        assert len(pads) == END - BRANCH
        trials.append(dict(id=f"low-{index:02d}", edits=edits(pads, BRANCH)))
    milestones = [
        dict(id="setup", kind="diagnostic", start_frame=SETUP, end_frame=SETUP,
             when={**WARP, "0x06d6": 6, "0x001d": 0, "0x00ce": 32}),
        dict(id="support", kind="diagnostic", start_frame=7650, end_frame=END,
             when={**WARP, "0x06d6": 6, "0x001d": 0, "0x00ce": 128}),
    ]
    job = dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
               milestones=milestones, references={}, continuations=[],
               trace_windows=[dict(start_frame=SETUP, end_frame=END)],
               limits=dict(max_episodes=len(trials) + 1,
                           max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))
    name = "wide" if wide else "turn"
    cfg = OUT / f"{name}.json"
    with cfg.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    assert digest(MOVIE) == MOVIE_SHA
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(cfg), "--out", str(OUT / f"{name}-001"), "--timeout", "200"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "replay"))
    parser.add_argument("--wide", action="store_true")
    args = parser.parse_args()
    path = OUT / ("wide-model.json" if args.wide else "turn-model.json")
    if args.stage == "screen":
        report = screen(args.wide)
        with path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in report.items() if key != "leaders"})
    else:
        replay(json.loads(path.read_text()), args.wide)
