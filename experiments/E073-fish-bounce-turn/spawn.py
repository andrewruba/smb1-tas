#!/usr/bin/env python3
"""Define a fixed camera approach test for a competitive early Cheep Cheep."""
import argparse
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E073/generated/fish-spawn.json"
BRANCH, END = 16425, 16472
RUN = "R.....B."
ACTIVE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3,
          "0x0750": 101, "0x0751": 12, "0x000e": 8, "0x00b5": 1}


def config():
    trials = []
    approaches = [("left", ".L....B.", range(1, 11)), ("both", "RL....B.", range(1, 11)),
                  ("coast", "......B.", range(1, 7))]
    for name, mask, lengths in approaches:
        for start, span in product(range(16426, 16436), lengths):
            edits = []
            if start > BRANCH + 1:
                edits.append(dict(frame=BRANCH + 1, length=start - BRANCH - 1, buttons=RUN))
            edits.extend([
                dict(frame=start, length=span, buttons=mask),
                dict(frame=start + span, length=END - start - span + 1, buttons=RUN),
            ])
            trials.append(dict(id=f"{name}{start}-h{span}", edits=edits))
    trials.append(dict(id="continuous-run", edits=[
        dict(frame=BRANCH + 1, length=END - BRANCH, buttons=RUN)]))
    assert len(trials) == 261

    births = [dict(id=f"cheep_birth_{slot}", kind="diagnostic", start_frame=16434, end_frame=16463,
                   when={**ACTIVE, f"0x{0x0F + slot:04x}": 1, f"0x{0x16 + slot:04x}": 20,
                         f"0x{0xA0 + slot:04x}": 251, f"0x{0xB6 + slot:04x}": 1,
                         f"0x{0xCF + slot:04x}": 248},
                   previous={f"0x{0x0F + slot:04x}": 0}) for slot in range(4)]
    finish = dict(id="late_run_state", kind="diagnostic", start_frame=16456, end_frame=16463,
                  when={**ACTIVE, "0x006d": 13, "0x0086": {"min": 60, "max": 90},
                        "0x00ce": 128, "0x001d": 0, "0x0057": 40})
    events = births + [finish]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=16436, end_frame=16463)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 30))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = json.dumps(config(), indent=2) + "\n"
    if args.check:
        assert OUT.read_text() == content
    else:
        OUT.parent.mkdir(exist_ok=True, parents=True)
        with OUT.open("x") as stream:
            stream.write(content)
    print("261 fixed Cheep Cheep approach histories")
