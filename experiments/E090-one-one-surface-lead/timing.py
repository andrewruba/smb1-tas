#!/usr/bin/env python3
"""Time actual low flag grabs through the first playable frame of 1-2."""
import csv
from hashlib import sha256
import json

from contact import COMMON, LAST, SURFACES
from pulse import SEEDS
from scout import HERE, ONE_ONE, OUT, PARENT, config, event, movie_masks, run


END = 2520
LIMIT = 128
FIELDS = (0x03, 0x1d, 0x33, 0x45, 0x57, 0x86, 0x9f, 0xce, 0x400, 0x416,
          0x433, 0x479, 0x490, 0x700, 0x702, 0x703, 0x705, 0x709, 0x70a, 0x70f,
          0x71a, 0x71c, 0x723, 0x77f, 0x785, 0x7f8, 0x7f9, 0x7fa)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def button_string(mask):
    return "".join(letter if mask & (128 >> index) else "."
                   for index, letter in enumerate("RLDUTSBA"))


def direct_grabs():
    for surface in SURFACES:
        folder = OUT / f"contact-{surface}-001"
        info = json.loads((folder / "run.json").read_text())
        path = folder / "grabs.csv"
        assert info["status"] == "complete" and digest(path) == info["files_sha256"][path.name]
        for row in rows(path):
            movie = OUT / "stair-001/candidates" / f"{row['seed']}.fm2"
            assert digest(movie) == info["seeds"][row["seed"]]["movie_sha256"]
            frame = int(row["frame"])
            original = movie_masks(movie)
            masks = [button_string(mask) for mask in bytes.fromhex(row["masks_hex"])]
            assert len(masks) == frame - 1278
            original[1278:frame] = masks
            yield frame, bytes.fromhex(row["ram_hex"]), original, (row["seed"], row["masks_hex"])
    for seed in SEEDS:
        folder = OUT / f"ground-{seed}-001"
        info = json.loads((folder / "run.json").read_text())
        path = folder / "milestones.csv"
        assert info["status"] == "complete" and digest(path) == info["outputs_sha256"][path.name]
        for row in rows(path):
            if row["milestone_id"] != "direct_flag" or row["episode_id"] == "baseline":
                continue
            name = row["episode_id"]
            movie = folder / "candidates" / f"{name}.fm2"
            assert digest(movie) == info["candidate_sha256"][movie.name]
            yield int(row["frame"]), bytes.fromhex(row["ram_hex"]), movie_masks(movie), (seed, name)


def plan():
    groups = {}
    for frame, ram, pads, origin in direct_grabs():
        assert (ram[0x0e], ram[0x1d]) == (5, 3)
        signature = (frame, bytes(ram[address] for address in FIELDS))
        groups.setdefault(signature, (frame, ram, pads, origin))
    ranked = sorted(groups.values(), key=lambda item: (
        not 165 <= item[1][0xce] <= 167, item[0] + item[1][0x7fa],
        item[1][0x45] != 1, -item[1][0x400], item[3]))
    parent = movie_masks(PARENT)
    trials = []
    selection = {}

    def add(label, pads):
        assert len(pads) == len(parent)
        edits = [dict(frame=index, length=1, buttons=new)
                 for index, (old, new) in enumerate(zip(parent, pads, strict=True), 1) if old != new]
        assert all(COMMON < edit["frame"] <= max(LAST, 1296) for edit in edits)
        trials.append(dict(id=label, edits=edits))

    add("fast-surface-control", movie_masks(HERE / "candidates/faster-surface-start.fm2"))
    _, _, movie, _ = SEEDS["stock-floor"]
    add("previous-walk-control", movie_masks(movie))
    for index, (frame, ram, pads, origin) in enumerate(ranked[:LIMIT], 1):
        label = f"contact-{index:03d}"
        add(label, pads)
        selection[label] = dict(origin=origin, grab=frame, moving=ram[0x45], y=ram[0xce],
                                fraction=ram[0x400] / 256, ram_sha256=sha256(ram).hexdigest())
    events = [
        event("direct_flag", 1279, 1296, {**ONE_ONE, "0x000e": 5, "0x001d": 3}),
        event("castle", 1280, 1550, {**ONE_ONE, "0x000e": 5, "0x0746": 2}),
        event("timer_write", 1500, 1900, {**ONE_ONE, "0x000e": 5, "0x0746": 4, "0x0796": 6}),
        event("one_two", 2340, END, {**ONE_ONE, "0x075c": 1, "0x074e": 2, "0x0750": 192,
                                     "0x000e": 8, "0x006d": 0}, "section"),
    ]
    return config(COMMON, END, trials, events), dict(groups=len(groups), selected=selection)


if __name__ == "__main__":
    job, selection = plan()
    with (OUT / "timing-selection.json").open("x") as stream:
        stream.write(json.dumps(selection, indent=2) + "\n")
    run("timing", PARENT, job)
