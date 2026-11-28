#!/usr/bin/env python3
"""Check the four-update stock NES 8-4 fish-room hop."""

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E140"
SHARED = ROOT / "experiments/E139-eight-four-two-update-turn/turn.py"
spec = importlib.util.spec_from_file_location("two_update_turn", SHARED)
hop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hop)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "replay"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    prefixes = hop.outbound()
    if args.stage == "screen":
        hop.screen(prefixes, output=OUT, hold=4, floor_offsets=(24, 27, 25))
    else:
        report = json.loads((OUT / "turn-model.json").read_text())
        hop.run_batch("replay", hop.replay_config(prefixes, report), output=OUT)


if __name__ == "__main__":
    main()
