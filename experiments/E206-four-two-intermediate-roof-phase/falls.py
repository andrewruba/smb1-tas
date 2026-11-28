#!/usr/bin/env python3
"""Compare archived landing phases in the original NES 4-2 warp room."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E162-four-two-roof-landing-phase"))
from turn import ARCHIVE, BRANCH, MOVIE, MOVIE_SHA, SCOUT, SETUP, WARP, corner, digest, edits, roof, rows


OUT = ROOT / "local/experiments/E206"
END = 7662
FRACTIONS = (0, 112, 136, 144, 192, 200, 216, 240, 248)
CONTROL_FRACTIONS = (0, 248)
AT_SETUP = (40, 148, 40, 1, 1, True, 10)
MAX_STATES, MAX_TRANSITIONS = 300_000, 5_000_000


def roots():
    found, matched = {}, set()
    for row in rows(SCOUT, "milestones.csv"):
        if row["milestone_id"] != "release-phase" or row["episode_id"] == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        fraction = ram[0x416]
        if fraction in FRACTIONS and roof.ram_state(ram) == AT_SETUP:
            assert (roof.position(ram), ram[0xCE], ram[0x70A], ram[0x06D6]) == (15073, 32, 144, 6)
            found.setdefault(fraction, row["episode_id"])
    assert set(found) == set(FRACTIONS)
    for row in rows(ARCHIVE, "trace.csv"):
        if int(row["frame"]) != SETUP:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if roof.ram_state(ram) == AT_SETUP and row["episode_id"] != "baseline":
            assert (roof.position(ram), ram[0xCE], ram[0x70A], ram[0x06D6]) == (15073, 32, 144, 6)
            matched.add(row["episode_id"])
    departures = [(episode, frame, state) for episode, frame, state in corner.observed() if episode in matched]
    assert departures and len(departures) <= 24, len(departures)
    assert all(state[2:] == (2, 32, 0, 0, 248, 255) for _, _, state in departures)
    return found, departures


def signature(fraction):
    # With the same vertical start and no new jump, only these geometry
    # decisions observe Y before the flight ends at the first support.
    y, speed, gravity_remainder = 32, 0, 0
    checks = []
    while y <= 132:
        whole, fraction = divmod(fraction + gravity_remainder, 256)
        y += speed + whole
        gain, gravity_remainder = divmod(gravity_remainder + 144, 256)
        speed += gain
        if speed >= 4 and gravity_remainder >= 128:
            speed, gravity_remainder = 4, 0
        checks.append(((y + 32) // 16, (y + 24) // 16, y % 16 < 5, y < 56, y <= 132))
    return tuple(checks)


def screen_phase(fraction, departures, tiles):
    by_frame = defaultdict(list)
    for episode, frame, state in departures:
        by_frame[frame].append((episode, (*state[:6], fraction, state[7])))
    active, preferred = {}, {}
    transitions, supports, peak, qualifiers = 0, 0, 0, 0
    for frame in range(min(by_frame), END):
        for episode, state in by_frame[frame]:
            active.setdefault((state, False), (episode, frame, b""))
        following = {}
        for (state, touched), (episode, branch, pads) in active.items():
            for raw in range(4) if state[3] < 56 else (2,):
                transitions += 1
                after = corner.step(state, raw, tiles, 144)
                if after is None:
                    continue
                corrected = touched or after[-1] != 255
                sequence = pads + bytes((raw,))
                if after[2]:
                    following.setdefault((after, corrected), (episode, branch, sequence))
                elif after[3] == 128 and after[0] >= 916 * 16:
                    supports += 1
                    bound = roof.optimistic_x(frame + 1, after[0], after[1][0])
                    qualifiers += bound <= roof.MOUTH
                    ranking = (bound, frame + 1, after[0], after[1])
                    if corrected not in preferred or ranking < preferred[corrected][0]:
                        preferred[corrected] = (ranking, dict(
                            fraction=fraction, contact=corrected, bound=bound, support=frame + 1,
                            x=after[0], state=list(after[1]), episode=episode,
                            branch=branch, inputs=list(sequence),
                        ))
        active = following
        peak = max(peak, len(active))
        assert peak <= MAX_STATES and transitions <= MAX_TRANSITIONS, (fraction, frame, peak, transitions)
    return dict(transitions=transitions, peak=peak, support_observations=supports, qualifiers=qualifiers,
                leaders=[leader for _, leader in preferred.values()])


def screen():
    clean, tiles, trace_hash = roof.control()
    validation = corner.validate(tiles, clean)
    seeds, departures = roots()
    groups = defaultdict(list)
    for fraction in FRACTIONS:
        groups[signature(fraction)].append(fraction)
    summaries = {}
    for group in groups.values():
        if set(group).isdisjoint(CONTROL_FRACTIONS):
            summaries[group[0]] = screen_phase(group[0], departures, tiles)
    return dict(trace_sha256=trace_hash, validation=validation, seeds=seeds,
                departures=len(departures), collision_profiles=list(groups.values()), model=summaries)


def replay(report):
    scout = json.loads((SCOUT / "run.json").read_text())
    archive = json.loads((ARCHIVE / "run.json").read_text())
    leaders = [lead for result in report["model"].values() for lead in result["leaders"]]
    selected = []
    for contact in (False, True):
        choices = [lead for lead in leaders if lead["contact"] == contact]
        if choices:
            selected.append(min(choices, key=lambda lead: (lead["bound"], lead["support"], lead["x"])))
    if not selected:
        print("All measured intermediate fractions share an already observed profile.")
        return
    trials = []
    for index, lead in enumerate(selected, 1):
        seed = report["seeds"][str(lead["fraction"])]
        phase = SCOUT / "candidates" / f"{seed}.fm2"
        turn = ARCHIVE / "candidates" / f'{lead["episode"]}.fm2'
        assert digest(phase) == scout["candidate_sha256"][phase.name]
        assert digest(turn) == archive["candidate_sha256"][turn.name]
        buttons = corner.pads_from_movie(phase)[BRANCH:SETUP]
        buttons.extend(corner.pads_from_movie(turn)[SETUP:lead["branch"]])
        buttons.extend(roof.mask(pad) for pad in lead["inputs"])
        buttons.extend([".L......"] * (END - lead["support"]))
        assert len(buttons) == END - BRANCH
        trials.append(dict(id=f"phase-drop-{index}", edits=edits(buttons, BRANCH)))
    milestones = [
        dict(id="setup", kind="diagnostic", start_frame=SETUP, end_frame=SETUP,
             when={**WARP, "0x06d6": 6, "0x001d": 0, "0x00ce": 32}),
        dict(id="support", kind="diagnostic", start_frame=7650, end_frame=END,
             when={**WARP, "0x06d6": 6, "0x001d": 0, "0x00ce": 128}),
    ]
    job = dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, references={},
               continuations=[], milestones=milestones, trace_windows=[dict(start_frame=SETUP, end_frame=END)],
               limits=dict(max_episodes=len(trials) + 1,
                           max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))
    config = OUT / "replay.json"
    config.write_text(json.dumps(job, indent=2) + "\n")
    (OUT / "selected.json").write_text(json.dumps(selected, indent=2) + "\n")
    assert digest(MOVIE) == MOVIE_SHA
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(MOVIE),
                    "--config", str(config), "--out", str(OUT / "replay-001")], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("check", "screen", "replay"))
    args = parser.parse_args()
    if args.step == "check":
        seeds, departures = roots()
        print(f"{len(seeds)} measured fractions and {len(departures)} matched departures")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    model = OUT / "model.json"
    if args.step == "screen":
        model.write_text(json.dumps(screen(), indent=2) + "\n")
    else:
        replay(json.loads(model.read_text()))


if __name__ == "__main__":
    main()
