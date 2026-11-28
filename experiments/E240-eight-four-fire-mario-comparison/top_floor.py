#!/usr/bin/env python3
"""Check the grounded Down deadline from the exact two measured pipe poses."""

import argparse
import json
from pathlib import Path
import sys

from catalog import NEAR_MISS, capture, room, sample, signed, world_x
from observe import OUT, ROOT, SOURCES, checked, digest, load
import observe_long


sys.path.insert(0, str(ROOT / "experiments/E108-eight-four-final-acceleration-bound"))
import model as movement


BUTTONS = "RLDUTSBA"
CASES = {"fire": (65465, 65474, 65645), "small": (16178, 16183, 16354)}
DOWN = (4, 12, 68, 76)
MAX_STATES, MAX_TRANSITIONS = 180_000, 4_000_000


def mask(text):
    return sum(1 << index for index, (value, button) in enumerate(zip(text, BUTTONS)) if value == button)


def pose(ram):
    x = round(world_x(ram) * 16)
    motion = (signed(ram[0x57]), ram[0x705], ram[0x700], ram[0x33], ram[0x45], bool(ram[0x703]), ram[0x783])
    assert (ram[0x1D], ram[0xCE], ram[0x490], ram[0x704]) == (0, 64, 255, 0)
    return x, motion


def root(name):
    runtime = load(ROOT / "toolchain.json")
    if name == "fire":
        path = OUT / "source/3665M.fm2"
        movie, _ = checked("3665M")
        assert path.read_bytes() == movie and digest(path) == SOURCES["3665M"]["movie_sha256"]
        folder = OUT / "3665M-001"
    else:
        path = ROOT / "experiments/E129-eight-four-raised-side-clearance/candidates/three-update-arc.fm2"
        folder = NEAR_MISS
    _, trace = capture(folder, digest(path), runtime)
    start, deadline, _ = CASES[name]
    stock = [row.split("|")[2] for row in path.read_text().splitlines() if row.startswith("|")]
    for f in range(start + 1, deadline + 2):
        old_x, old_state = pose(trace[f - 1])
        new_x, new_state = pose(trace[f])
        pad = mask(stock[f - 1])
        assert pad == trace[f][0x6FC] and not pad & 128
        expected = movement.step(old_state, *movement.input_class(pad, True, True))
        assert new_state == expected and new_x == old_x + expected[0], (name, f, new_state, expected)
    return dict(movie=path, start=pose(trace[start]), active=stock, controls=deadline + 1 - start)


def scan(name, source):
    start, deadline, _ = CASES[name]
    x, motion = source["start"]
    frontier = {motion: (x, 0, ())}
    transitions = 0
    for frame in range(start + 1, deadline + 1):
        following = {}
        options = DOWN if frame == deadline else movement.RAW_MASKS
        inherited = mask(source["active"][frame - 1])
        for state, (x, fidelity, inputs) in frontier.items():
            for pad in options:
                transitions += 1
                after = movement.step(state, *movement.input_class(pad, True, True))
                position = x + after[0]
                if not 2420 * 16 <= position < 2445 * 16:
                    continue
                record = position, fidelity - int(pad != inherited), (*inputs, pad)
                if record > following.get(after, (0, 0, ())):
                    following[after] = record
        assert len(following) <= MAX_STATES and transitions <= MAX_TRANSITIONS
        frontier = following
    state, (x, fidelity, selected) = max(frontier.items(), key=lambda item: item[1])
    return dict(room=name, verified_updates=source["controls"], transitions=transitions,
                x=x / 16, speed=state[0], changed_rows=-fidelity,
                masks=list(selected), qualifying=x >= 2436 * 16)


def edited_bytes(source, selected, branch):
    movie = source["movie"].read_bytes().splitlines(keepends=True)
    frames = [index for index, row in enumerate(movie) if row.startswith(b"|")]
    for index, raw in zip(frames[branch:branch + len(selected)], selected, strict=True):
        fields = movie[index].split(b"|")
        fields[2] = "".join(button if raw & (1 << bit) else "." for bit, button in enumerate(BUTTONS)).encode()
        movie[index] = b"|".join(fields)
    return b"".join(movie)


def observed():
    results = {case: load(OUT / f"top-{case}.json") for case in CASES}
    for case, result in results.items():
        assert result == scan(case, root(case))
    start, deadline, finish = CASES["fire"]
    movie = OUT / "source/top-fire.fm2"
    assert movie.read_bytes() == edited_bytes(root("fire"), results["fire"]["masks"], start)
    receipt, trace = capture(OUT / "top-fire-001", digest(movie), load(ROOT / "toolchain.json"),
                              observe_long.WORKER, Path(observe_long.__file__))
    attempt = sample(deadline, trace[deadline])
    assert attempt["engine"] == 8 and attempt["effective_down"] and attempt["x"] == results["fire"]["x"]
    assert trace[deadline + 1][0x0E] == 3
    assert next(frame for frame, ram in trace.items() if room(ram, 3, 3128)) == finish
    evidence = dict(attempt=attempt, later_latch=sample(deadline + 1, trace[deadline + 1]),
                    fish_room=finish, movie_sha256=digest(movie), trace_sha256=receipt["trace_sha256"])
    print(json.dumps(dict(model=results, pinned=evidence), indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "model", "play", "report"))
    parser.add_argument("case", nargs="?", choices=tuple(CASES))
    args = parser.parse_args()
    if (args.case is None) != (args.action == "report"):
        parser.error("Use report without a case, or specify fire or small")
    if args.action == "report":
        observed()
        return
    source = root(args.case)
    if args.action == "check":
        print(dict(case=args.case, grounded_start=source["start"], verified_updates=source["controls"]))
        return
    path = OUT / f"top-{args.case}.json"
    if args.action == "model":
        result = scan(args.case, source)
        with path.open("x") as stream:
            json.dump(result, stream, indent=2)
        print(result)
        return
    result = load(path)
    assert result == scan(args.case, source)
    assert args.case == "fire" or result["qualifying"], "A small-Mario probe requires a projected lead"
    movie = OUT / "source" / f"top-{args.case}.fm2"
    start, _, room_end = CASES[args.case]
    with movie.open("xb") as stream:
        stream.write(edited_bytes(source, result["masks"], start))
    observe_long.run(movie, OUT / f"top-{args.case}-001", start, room_end + 16)


if __name__ == "__main__":
    main()
