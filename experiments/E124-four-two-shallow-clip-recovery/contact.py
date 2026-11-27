#!/usr/bin/env python3
"""Compare shallow and deep World 4-2 clip contacts from the same launch."""

from itertools import product
import json
import subprocess
import sys

from recover import DIRS, OUT, PARENT, ROOM, ROOT, seed_movie


BRANCH, END = 6772, 6802


def input_rows(movie):
    return [line.decode().split("|")[2] for line in movie.splitlines() if line.startswith(b"|")]


def config():
    parent = input_rows(PARENT.read_bytes())
    shapes = {"leading": parent}
    for label in ("phase3", "wider"):
        shapes[label] = input_rows((PARENT.parent / f"{label}-approach.fm2").read_bytes())
    shapes.update({f"shallow{seed}": input_rows(seed_movie(seed)) for seed in ("24", "80")})
    assert all(pads[:BRANCH] == parent[:BRANCH] for pads in shapes.values())
    distinct = {}
    for shape, hold, turn, length in product(shapes, (8, 9, 10, 11), range(6786, 6792), (1, 2)):
        pads = [pad[:2] + "....B." for pad in shapes[shape][BRANCH:6786]]
        pads.extend([DIRS["R"]] * (END - BRANCH - len(pads)))
        index = turn - BRANCH - 1
        pads[index:] = [DIRS["L"]] * length + [DIRS["N"]] * (END - BRANCH - index - length)
        pads[:hold] = [pad[:-1] + "A" for pad in pads[:hold]]
        distinct.setdefault(tuple(pads), f"{shape}-h{hold}-t{turn}-l{length}")
    trials = [dict(id=name, edits=[dict(frame=f, length=1, buttons=pad)
                                 for f, pad in enumerate(pads, BRANCH + 1)]) for pads, name in distinct.items()]
    assert len(trials) == 240
    floor = {**ROOM, "0x006d": 1, "0x0086": {"min": 211, "max": 229}, "0x00ce": 128, "0x001d": 0}
    event = dict(id="clip-floor", kind="diagnostic", start_frame=6788, end_frame=END, when=floor)
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, references={}, continuations=[],
                milestones=[event], trace_windows=[dict(start_frame=6785, end_frame=END)], trials=trials,
                limits=dict(max_episodes=241, max_emulated_frames=BRANCH + 242 * (END - BRANCH)))


def main():
    config_path = OUT / "contacts.json"
    with config_path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT), "--config", str(config_path),
                    "--out", str(OUT / "contacts-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
