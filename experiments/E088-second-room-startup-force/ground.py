#!/usr/bin/env python3
"""Reuse the checked E017 ground arithmetic on three exact E088 tails."""
import csv
from itertools import product
import json
from pathlib import Path
import runpy
import sys

from search import OUT, ROOT, sha


MODEL = ROOT / "experiments/E017-acceleration-physics/wall/ground_model.py"
SEEDS = ("early-near", "e044-near", "e044-surplus")
NAMES = {"xpage": "x_page", "xsub": "x_sub", "speed": "x_speed", "force": "x_force",
         "absolute": "x_absolute", "max_right": "cap_right", "friction_hi": "friction_high",
         "friction_lo": "friction_low"}


def model():
    sys.path.insert(0, str(MODEL.parent))
    try:
        return runpy.run_path(str(MODEL))
    finally:
        sys.path.pop(0)


def check_seed(seed, code):
    directory = OUT / f"fceux-{seed}-001"
    info = json.loads((directory / "validation.json").read_text())
    trace = directory / "trace.csv"
    movie = Path(info["movie"])
    assert sha(trace) == info["trace_sha256"] and sha(movie) == info["hashes"]["movie"]
    pads = [line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|")]
    with trace.open() as stream:
        rows = list(csv.DictReader(stream))
    assert [int(row["frame"]) for row in rows] == list(range(16178, 16184))
    states = [code["fromrow"]({**row, **{key: row[value] for key, value in NAMES.items()}})
              for row in rows]
    step, masks = code["step"], code["MASKS"]
    for index, frame in enumerate(range(16179, 16184)):
        assert step(states[index], pads[frame - 1]) == states[index + 1], (seed, frame)
    ranked = []
    for sequence in product(masks, repeat=4):
        state = states[0]
        for mask in (*sequence, "..D....."):
            state = step(state, mask)
        ranked.append((state["x256"], sequence))
    best, sequence = max(ranked)
    return dict(movie_sha256=info["hashes"]["movie"], trace_sha256=info["trace_sha256"],
                model_validation_updates=5, model_cases=len(ranked),
                seed=states[0], observed_down_x=states[-1]["x256"] / 256,
                best_down_x=best / 256, best_preceding_masks=sequence,
                alignments=sum(x >= 2436 * 256 for x, _ in ranked))


if __name__ == "__main__":
    code = model()
    print(json.dumps(dict(model_sha256=sha(MODEL), results={key: check_seed(key, code) for key in SEEDS}),
                     indent=2))
