#!/usr/bin/env python3
"""Measure the source hold with the blocked takeoff cache preserved."""

import argparse
import json
import shutil

from pipe_entry import AIR, FLOOR, replay, screen, verified_motion, verified_start
from refresh import END, HERE, OUT, PADS, arc, at, carry, room, safe, source


TAKEOFF, BLOCKED = 7146, 7147
NAME = "cache-source-hold"
EARLY_AIR, EARLY_ENTRY = 7154, 7166


def keep(movie, trial, chosen, tape, receipt, play):
    room.OUT = source.OUT = OUT
    held = room.candidate(trial, receipt)
    output = HERE / "candidates" / f"{NAME}.fm2"
    if play and not output.exists():
        shutil.copyfile(held, output)
    assert carry.digest(held) == carry.digest(output)
    before, after = (carry.fm2.read_movie(p)[3] for p in (movie, output))
    assert before[:TAKEOFF] == after[:TAKEOFF] and before[BLOCKED:] == after[BLOCKED:]
    assert before[TAKEOFF][0::2] == after[TAKEOFF][0::2]
    observed, proof = source.pin(output, NAME, TAKEOFF, END, play)
    assert observed == tape
    return dict(case=trial, movie=output.relative_to(HERE).as_posix(), matched=len(observed), **chosen, **proof)


def run(play):
    movie, rows, _, _ = verified_start()
    room.OUT = OUT
    plans = {f"pad{i}": (pad,) for i, pad in enumerate(PADS)}
    tapes, receipt = room.batch("blocked-cache", movie, TAKEOFF, END, plans, rows, 8000, play)
    scores = {}
    for label, tape in tapes.items():
        assert tape[TAKEOFF] == rows[TAKEOFF]
        r = tape[FLOOR]
        assert safe(r) and arc.footing(r, 128, 1344, 1376)
        scores[label] = dict(blocked=at(BLOCKED, tape[BLOCKED]), east=at(BLOCKED + 1, tape[BLOCKED + 1]),
                             held=at(FLOOR - 1, tape[FLOOR - 1]), shallow=at(FLOOR, r))
    winning = max(scores, key=lambda n: (scores[n]["held"]["separation"],
                                        scores[n]["shallow"]["x"], scores[n]["blocked"]["cache"], n))
    choice, tape = scores[winning], tapes[winning]
    assert tape[BLOCKED][0x490] == 255
    model = verified_motion(tape, BLOCKED)
    entries = []
    comparisons = {}
    for date in (AIR, FLOOR):
        result, comparisons[date] = screen(tape[date], date, model)
        if result:
            entries.append((result[0], result[2].camera, -result[2].x, date, result))
    for date in (EARLY_AIR, BLOCKED):
        earlier, comparisons[date] = screen(tape[date], date, model, deadline=EARLY_ENTRY, prune=True)
        if earlier:
            entries.append((earlier[0], earlier[2].camera, -earlier[2].x, date, earlier))
    pin = None
    if entries and (best := min(entries))[0] < 7167:
        trial = room.candidate(winning, receipt)
        pin = replay(trial, tape, best[3], best[4], play, "cache-source-entry", "cache-legal-entry")
    elif choice["shallow"]["x"] > 1344 or choice["held"]["separation"] > 132:
        pin = keep(movie, winning, choice, tape, receipt, play)
    return dict(native=source.trimmed(receipt), checks=scores, winner=winning, model=comparisons, pinned=pin)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
