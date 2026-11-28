#!/usr/bin/env python3
"""Verify the selected clip exit and include the completed arithmetic bound."""

import csv
import json
from pathlib import Path

from scout import OUT, digest


HERE = Path(__file__).resolve().parent
EPISODE = "input-322-a1"
MOVIE = HERE / "candidates/farther-upper-support.fm2"
NATIVE = OUT / "wider-6798-001"
PINNED = OUT / "fceux-farther-upper-support-001"


def observations(trace, episode=None):
    with trace.open(newline="") as stream:
        return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                if episode is None or row["episode_id"] == episode}


def main():
    modeled = OUT / "bound.json"
    bound = json.loads(modeled.read_text())
    model_root = next(state for state in bound["starts"] if state["episode"] == EPISODE
                      and state["batch"] == "wider-6798")
    native = json.loads((NATIVE / "run.json").read_text())
    result_path = PINNED / "validation.json"
    result = json.loads(result_path.read_text())
    assert result["status"] == "complete"
    assert digest(MOVIE) == result["hashes"]["movie"] == model_root["movie_sha256"]
    observed, fceux = NATIVE / "trace.csv", PINNED / "trace.csv"
    assert digest(observed) == native["outputs_sha256"]["trace.csv"]
    assert digest(fceux) == result["trace_sha256"]
    native_states = observations(observed, EPISODE)
    verified_states = observations(fceux)
    assert native_states == verified_states and len(verified_states) == 25
    output = dict(bound=bound, bound_sha256=digest(modeled),
                  replay=dict(full_ram_matches=len(verified_states), movie_sha256=digest(MOVIE),
                              native_trace_sha256=digest(observed), fceux_trace_sha256=digest(fceux),
                              validation_sha256=digest(result_path)))
    print(json.dumps(output, indent=2))


if __name__ == "__main__":
    main()
