#!/usr/bin/env python3
"""Try to reach the exit's foot and side collision probes on one update."""

import json
from itertools import groupby, product

from approach import OUT, RUN
from low import config as low_config


BRANCH, END = 3540, 3635
OUTPUT = OUT.with_name("seam.json")
JUMPS = ((3541, 20), (3541, 21), (3542, 19), (3542, 20), (3543, 18), (3543, 19),
         (3544, 18), (3544, 19), (3545, 17), (3546, 16), (3547, 16), (3548, 15))


def config():
    trials = []
    for (takeoff, hold), brake, length, resume in product(
        JUMPS, range(3563, 3569), (3, 4, 5), (0, 3577, 3582)
    ):
        masks = []
        for frame in range(BRANCH + 1, END + 1):
            mask = RUN
            if brake <= frame < brake + length:
                mask = ".L....B."
            if resume and 3572 <= frame < resume:
                mask = "RL......" if frame == 3572 else "........"
            if takeoff <= frame < takeoff + hold:
                mask = mask[:-1] + "A"
            masks.append(mask)
        edits = []
        frame = BRANCH + 1
        for mask, group in groupby(masks):
            count = len(list(group))
            edits.append(dict(frame=frame, length=count, buttons=mask))
            frame += count
        name = f"seam-{takeoff}-{hold:02d}-{brake}-{length}-{resume}"
        trials.append(dict(id=name, edits=edits))
    assert len(trials) == 648
    milestones = low_config()["milestones"]
    for event in milestones:
        event["end_frame"] = END
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=3569, end_frame=3593),
                               dict(start_frame=END, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in milestones],
                                   max_snapshots=(len(trials) + 1) * 20))


if __name__ == "__main__":
    with OUTPUT.open("x") as output:
        output.write(json.dumps(config(), indent=2) + "\n")
    print("648 trials, 624 distinct changed histories")
