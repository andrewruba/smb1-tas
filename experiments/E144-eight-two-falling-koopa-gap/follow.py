#!/usr/bin/env python3
"""Follow the demoted stock NES Koopa into the 8-2 gap."""

from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E144"
MOVIE = ROOT / "experiments/E015-bill-route-rebuild/double-stomp/candidates/slot0-completed.fm2"
MOVIE_SHA = "9c742106b2cc283b8870dfc6af09e759819b25697f7a2ca4f8e20cbc7fd3590c"
BRANCH, END = 12253, 12348
RUN, LEFT, BOTH, IDLE = "R.....B.", ".L......", "RL......", "........"
AREA = {"0x075f": 7, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x00b5": 1, "0x006d": 12}
PRESENT = {**AREA, "0x000f": 1, "0x0016": 0}


def trial(id_, prep, hold, brake, release, final=RUN):
    pads = {frame: RUN if frame < 12290 else IDLE for frame in range(BRANCH + 1, END + 1)}
    pads[12257] = prep
    pads.update(dict.fromkeys(range(brake, release + 1), LEFT))
    pads.update(dict.fromkeys(range(release + 1, END + 1), final))
    for frame in range(12258, 12258 + hold):
        pads[frame] = pads[frame][:-1] + "A"
    edits, frame = [], BRANCH + 1
    for buttons, group in groupby(pads.values()):
        length = sum(1 for _ in group)
        edits.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return dict(id=id_, edits=edits)


def event(id_, first, last, when, previous=None):
    result = dict(id=id_, kind="diagnostic", start_frame=first, end_frame=last, when=when)
    if previous:
        result["previous"] = previous
    return result


def config():
    trials = [trial(f"{label}-h{hold}-b{brake}-r{release}", prep, hold, brake, release)
              for (label, prep), hold, brake, release in product(
                  (("right", RUN), ("left", LEFT), ("both", BOTH)), range(30, 34),
                  (12287, *range(12289, 12296)), (12304, 12307, 12310, 12313, 12314, 12316, 12319))]
    trials.extend(trial(f"coast-{brake}", LEFT, 32, brake, release, IDLE)
                  for brake, release in ((12291, 12314), (12293, 12311)))
    assert len(trials) == 674
    gap = {**AREA, "0x0086": {"min": 155, "max": 164}}
    bounce = {**PRESENT, "0x001d": 1, "0x009f": {"min": 248, "max": 255}}
    events = [
        event("demotion", 12282, 12306, PRESENT, {"0x0016": 14}),
        event("west-gap", 12308, 12341, {**gap, "0x00ce": {"min": 160, "max": 206}}),
        event("second-bounce", 12299, END, bounce, {"0x009f": {"min": 0, "max": 127}, "0x0016": 0}),
        event("deep-bounce", 12310, END, {**bounce, "0x00ce": {"min": 180, "max": 210}},
              {"0x009f": {"min": 0, "max": 127}, "0x0016": 0}),
        event("low-ledge", 12310, END,
              {**AREA, "0x001d": 0, "0x00ce": 192, "0x0086": {"min": 163, "max": 190}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12290, end_frame=12295),
                               dict(start_frame=12307, end_frame=12343)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == MOVIE_SHA
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "falling-koopa.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "falling-koopa-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
