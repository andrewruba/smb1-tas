#!/usr/bin/env python3
"""Compare neighboring short hops on the stock NES 8-4 turnaround."""

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E141"
FLOOR_AGES = {3: (23, 26, 23), 5: (26, 28, 26)}
SHARED = ROOT / "experiments/E139-eight-four-two-update-turn/turn.py"
spec = importlib.util.spec_from_file_location("two_update_turn", SHARED)
hop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hop)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hold", type=int, choices=FLOOR_AGES)
    parser.add_argument("stage", choices=("screen", "replay"))
    args = parser.parse_args()
    output = OUT / f"hold-{args.hold}"
    output.mkdir(parents=True, exist_ok=True)
    prefixes = hop.outbound()
    if args.stage == "screen":
        hop.screen(prefixes, output=output, hold=args.hold, floor_offsets=FLOOR_AGES[args.hold])
    else:
        report = json.loads((output / "turn-model.json").read_text())
        hop.run_batch("replay", hop.replay_config(prefixes, report), output=output)


if __name__ == "__main__":
    main()
