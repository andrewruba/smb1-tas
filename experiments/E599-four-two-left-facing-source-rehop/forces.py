#!/usr/bin/env python3
"""Check each capped force phase in the early source rehop."""

import argparse
import json

from facing import (BODY, DUE, END, HERE, ORIGIN, OUT, arc, at, carry, dry,
                    parent, pin, room, score, source)


LAUNCH = 7055
COAST_FIRST = LAUNCH + 1


def phase_trials(movie, reference, resolve, play):
    room.OUT = OUT
    base = room.pads(movie)
    schedules = {f"coast{n:02}": tuple(base[f].replace("R", ".") if f < COAST_FIRST + n else base[f]
                                    for f in range(COAST_FIRST, BODY + 1)) for n in range(32)}
    tapes, receipt = room.batch("air-force", movie, LAUNCH, BODY, schedules, reference, 10500, play)
    assert len(tapes) == 32
    controls = tapes["coast00"]
    states, measured, moves = {}, {}, 0
    for name, rows in tapes.items():
        n = int(name[-2:])
        for f in range(LAUNCH, ORIGIN + 1):
            this, check = dry.observed(rows[f]), dry.observed(controls[f])
            assert (this.x, this.camera, this.vertical) == (check.x, check.camera, check.vertical)
            assert this.motion[0] == 40 and this.motion[3] == 2
            assert rows[f][0x750:0x752] == bytes((47, 0))
        start = dry.observed(rows[ORIGIN])
        assert start.motion[1] == (controls[ORIGIN][0x705] + 56 * n) % 256
        assert dry.recovery.terrain(rows[ORIGIN]) == dry.recovery.terrain(controls[ORIGIN])
        assert all(abs(carry.x16(rows[f]) // 16 - x) > 17
                   for f in range(ORIGIN, BODY + 1) for _, _, x, _ in arc.inventories(rows[f]))
        assert rows[ORIGIN][0x490] == 255 and rows[ORIGIN][0x785] == 0
        picks, detail = parent.search(rows, resolve)
        moves += detail["moves"]
        measured[name] = {"start_force": start.motion[1], "body_states": detail["distinct_body"],
                          "moves": detail["moves"]}
        for pose, history in picks:
            states.setdefault(pose, (name, history))
    assert moves <= 150_000 and len({row["start_force"] for row in measured.values()}) == 32
    return base, states, dict(source.trimmed(receipt), actual_phases=measured, moves=moves, selected=len(states))


def recover(movie, baseline, base, states, resolve, play):
    room.OUT = OUT
    # Test leading X phases with distinct physical force. Include the two
    # strongest high-force states separately if they cost one sixteenth.
    main = sorted(states, key=lambda p: (-p.x, -p.motion[1], -p.motion[2], states[p]))
    high = sorted((p for p in states if p.x >= main[0].x - 1),
                  key=lambda p: (-p.motion[1], -p.x, -p.motion[2], states[p]))
    choices = list(dict.fromkeys(main[:4] + high[:2]))
    schedules, expected = {}, {}
    for i, pose in enumerate(choices, 1):
        phase, history = states[pose]
        n = int(phase[-2:])
        changed = dict(enumerate(dry.masks(history), ORIGIN + 1))
        changed.update({f: base[f].replace("R", ".") for f in range(COAST_FIRST, COAST_FIRST + n)})
        approach = tuple(changed.get(f, base[f]) for f in range(COAST_FIRST, BODY + 1))
        name = f"force{i:02}"
        schedules[name] = approach + (".L.....A",) + (carry.RIGHT,) * (END - BODY - 1)
        expected[name] = (pose, phase, history)
    rows, receipt = room.batch("retuned-rehop", movie, LAUNCH, END, schedules, baseline, 8500, play)
    report = {}
    for name, tape in rows.items():
        pose, phase, history = expected[name]
        assert dry.observed(tape[BODY]) == pose and tape[BODY][0x785] == 16
        for f, pad in enumerate(history, ORIGIN + 1):
            move = parent.step(dry.observed(tape[f - 1]), pad, resolve)
            assert (move.pose, move.scroll, move.sides) == (
                dry.observed(tape[f]), tape[f][0x6ff], tape[f][0x490])
        report[name] = dict(coast=phase, held=at(DUE, tape[DUE]), **score(tape))
    return rows, receipt, report


def run(play):
    _, _, resolve, _ = parent.checked_controls()
    local = carry.load(HERE / "evidence.json")["pinned"]
    room.OUT = OUT
    prior = OUT / "shore-facing"
    preparation = carry.load(prior / "run.json")
    movie = prior / "candidates" / f"{local['prepared']}.fm2"
    assert preparation["status"] == "complete"
    assert carry.digest(movie) == preparation["candidate_sha256"][movie.name]
    assert carry.digest(prior / "trace.csv") == preparation["outputs_sha256"]["trace.csv"]
    reference = {f: ram for name, f, ram in carry.observed(prior) if name == local["prepared"]}
    assert all(f in reference for f in range(LAUNCH, BODY + 1))
    base, shapes, phases = phase_trials(movie, reference, resolve, play)
    rows, receipt, outcomes = recover(movie, reference, base, shapes, resolve, play)
    candidates = [name for name, row in outcomes.items() if row["shallow"] and
                  (row["shallow"]["frame"], -row["shallow"]["x"]) <
                  (local["shallow"]["frame"], -local["shallow"]["x"])]
    best = min(candidates, key=lambda n: (outcomes[n]["shallow"]["frame"], -outcomes[n]["shallow"]["x"], n),
               default=None)
    witness = pin(best, outcomes, rows, receipt, movie, play, "left-facing-force-rehop") if best else None
    return dict(parent_movie_sha256=carry.digest(movie), phases=phases,
                recovery=dict(source.trimmed(receipt), outcomes=outcomes), pinned=witness)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.play), indent=2))
