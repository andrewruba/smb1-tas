#!/usr/bin/env python3
"""Check all projected edge phases against the 7166 source entry."""

import argparse
import json

from source_edge import (BODY, CLEAR, LAUNCH, OBSERVED, OUT, PIPE, ROOM_END, archive, at, carry, dry,
                         edge_phases, pipe_entry, recover, retain, room, source)


DEADLINE = 7166


def check_edges(phases, resolve):
    active = {}
    for body, (coast, prefix) in phases.items():
        pose = recover(recover(body, BODY + 1, resolve), CLEAR, resolve)
        active.setdefault(pose, (coast, prefix, body, b""))
    first = len(active)
    moves, sizes = 0, {}
    for date in range(CLEAR + 1, DEADLINE + 1):
        next_layer, winners = {}, []
        for pose, (coast, prefix, body, trail) in active.items():
            ground = pose.vertical[-1] == 0
            if pose.x + 40 >= pipe_entry.LEFT_MOUTH:
                for inputs, pad in dry.choices(ground, True):
                    after, whole, pipe = pipe_entry.advance(pose, inputs, date, resolve)
                    moves += 1
                    if pipe and whole == 0 and after.camera <= pipe_entry.CAMERA:
                        winners.append((after.camera, -after.x, coast, prefix, trail + bytes((pad,)), after, body))
            if date == DEADLINE:
                continue
            for inputs, pad in dry.choices(ground, False):
                after, _, _ = pipe_entry.advance(pose, inputs, date, resolve)
                moves += 1
                if after.camera <= pipe_entry.CAMERA and pipe_entry.enough_pace(after, date, DEADLINE):
                    next_layer.setdefault(after, (coast, prefix, body, trail + bytes((pad,))))
        assert moves <= 2_000_000 and len(next_layer) <= 150_000
        sizes[date] = dict(states=len(next_layer), entries=len(winners))
        if winners:
            _, _, coast, prefix, trail, pose, body = min(winners)
            return dict(initial=first, moves=moves, sizes=sizes), (date, coast, prefix, trail, pose, body)
        active = next_layer
    return dict(initial=first, moves=moves, sizes=sizes), None


def verify(movie, tape, result, play):
    date, coast, prefix, trail, pose, body = result
    room.OUT = OUT
    buttons = room.pads(movie)
    count = int(coast[-2:])
    edits = {f: buttons[f].replace("R", ".") for f in range(LAUNCH + 1, LAUNCH + 1 + count)}
    edits.update(enumerate(dry.masks(prefix), OBSERVED + 1))
    edits.update({7146: ".......A", 7147: "......B."})
    edits.update(enumerate(dry.masks(trail), CLEAR + 1))
    recipe = tuple(edits.get(f, buttons[f]) for f in range(LAUNCH + 1, date + 1))
    name = "earlier-edge-source-entry"
    tapes, receipt = room.batch("whole-edge-entry", movie, LAUNCH, ROOM_END, {name: recipe}, tape, 8500, play)
    _, rows, proof = retain(name, movie, name, receipt, tapes[name], OBSERVED, ROOM_END, play)
    assert dry.observed(rows[BODY]) == body and rows[date][0x6ff] == 0
    assert dry.observed(rows[date]) == pose
    for f in range(date, date + 49):
        r = rows[f]
        assert r[0x0e] == 3 and r[0x750:0x752] == PIPE and carry.camera(r) == pose.camera
    ready = next(f for f in range(date + 49, ROOM_END + 1) if room.ready(rows[f]) and carry.camera(rows[f]) == 0)
    return dict(proof, latch=at(date, rows[date]), ready=at(ready, rows[ready]), native=source.trimmed(receipt))


def run(play):
    movie, tapes, resolve, _ = archive()
    phases, _ = edge_phases(tapes, resolve)
    result, candidate = check_edges(phases, resolve)
    pinned = verify(movie, tapes["coast00"], candidate, play) if candidate else None
    return dict(body_phases=len(phases), **result, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
