#!/usr/bin/env python3
"""Test a fresh jump from the water-pipe lip into the relocated fish."""
import argparse
from itertools import product
import json

from spawn import ACTIVE, ROOT, RUN
from support import BOTH, JUMP, grouped

OUT = ROOT / "local/experiments/E073/generated/fish-contact.json"
BRANCH, END = 16476, 16530
LEFT = ".L....B."
TURNING = dict(ACTIVE)
del TURNING["0x0750"]
del TURNING["0x0751"]
BRAKES = [("run", None, 0)]
BRAKES += [(f"left{frame}", frame, 0) for frame in (16491, 16494, 16497, 16500, 16503)]
BRAKES += [(f"both{frame}", frame, 3) for frame in (16493, 16496)]


def config():
    trials = []
    for launch, hold, (turn, brake, both_frames), prep in product(
            range(16477, 16482), (1, 3, 5, 7, 9, 11, 14, 18, 23), BRAKES, (False, True)):
        if prep and launch - 1 == BRANCH:
            continue
        inputs = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        if prep:
            inputs[launch - 1] = LEFT
        if brake is not None:
            for frame in range(brake, END + 1):
                inputs[frame] = BOTH if frame < brake + both_frames else LEFT
        for frame in range(launch, launch + hold):
            inputs[frame] = inputs[frame][:-1] + "A"
        trials.append(dict(id=f"j{launch}-h{hold}-{turn}-prep{int(prep)}", edits=grouped(inputs)))
    assert len(trials) == 648
    events = [
        dict(id="jump_from_lip", kind="diagnostic", start_frame=16477, end_frame=16482,
             when={**TURNING, "0x001d": 1, "0x00ce": 75},
             previous={"0x006d": 13, "0x0086": {"min": 52, "max": 67}, "0x001d": 0, "0x00ce": 80}),
        dict(id="fish_stomp", kind="diagnostic", start_frame=16484, end_frame=16524,
             when={**TURNING, "0x000f": 1, "0x0016": 20, "0x001e": 32, "0x009f": 253},
             previous={"0x000f": 1, "0x0016": 20, "0x001e": 0}),
        dict(id="water_destination", kind="diagnostic", start_frame=16492, end_frame=END,
             when={**TURNING, "0x0750": 2, "0x0751": 0}),
        dict(id="loaded_leftward", kind="diagnostic", start_frame=16495, end_frame=END,
             when={**TURNING, "0x0750": 2, "0x0751": 0, "0x0057": {"min": 216, "max": 255}}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=16495, end_frame=16513),
                               dict(start_frame=16526, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 25))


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
    print("648 fixed lip-to-fish histories")
