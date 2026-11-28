#!/usr/bin/env python3
"""Find actual X1152 pipe-body supports on the faster World 4-2 line."""

from itertools import groupby, product
import json
import subprocess
import sys

from scout import HERE, LB, OUT, RB, ROOM, ROOT, digest


MOVIE = HERE / "candidates/fast-far-floor.fm2"
MOVIE_SHA = "f3f6c1d6afbf1dcf2f3d26a758bab75f4c371ccfb1ae241f8bd479731f1f3552"
BRANCH, END = 7038, 7068
B = "......B."


def spans(pads):
    frame = next(iter(pads))
    for buttons, group in groupby(pads.values()):
        count = sum(1 for _ in group)
        yield dict(frame=frame, length=count, buttons=buttons)
        frame += count


def config():
    histories = []
    for launch, prep, hold, left, brake in product(range(7042, 7046), range(1, 4), range(4, 7),
                                                     (-1, 0, 1), range(7054, 7059)):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        pads.update(dict.fromkeys(range(launch - prep, launch), LB))
        if left >= 0:
            pads[launch + left] = LB
        for frame in range(launch, launch + hold):
            pads[frame] = pads[frame][:-1] + "A"
        pads.update(dict.fromkeys(range(brake, brake + 2), LB))
        pads.update(dict.fromkeys(range(brake + 2, END + 1), B))
        name = f"j{launch}-p{prep}-h{hold}-l{left + 1}-b{brake}"
        histories.append(dict(id=name, edits=list(spans(pads))))
    pipe = {**ROOM, "0x006d": 4, "0x0086": {"min": 111, "max": 157}, "0x0750": 47, "0x0751": 0}
    gates = (("foot-stop", 7050, 7062, {**pipe, "0x00ce": {"min": 133, "max": 135},
                                        "0x0057": 0, "0x0785": 16}),
             ("body-support", 7054, END, {**pipe, "0x00ce": 144, "0x001d": 0, "0x0785": 16}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=histories, references={},
                continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates],
                trace_windows=[dict(start_frame=BRANCH, end_frame=BRANCH), dict(start_frame=7050, end_frame=END)],
                limits=dict(max_episodes=len(histories) + 1,
                            max_emulated_frames=BRANCH + (len(histories) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA
    path = OUT / "pipe-contact.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "pipe-contact-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
