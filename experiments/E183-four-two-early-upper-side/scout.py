#!/usr/bin/env python3
"""Compare stock NES shelf jump and upper-brick side contact inputs in 4-2."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E183"
SCOUT_END, END, FIRST_CONTACT = 6933, 6982, 6910
B, LB, RB, LRB = "......B.", ".L....B.", "R.....B.", "RL....B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}
PARENTS = {
    "running": (ROOT / "experiments/E179-four-two-stacked-strip-crest/candidates/west-camera-stop.fm2",
                "552d840fde29132df49c4693a22b5d430ba287213e08f0900a11a9c76d527612", 6903),
    "walking": (ROOT / "experiments/E130-four-two-shelf-descent/candidates/early-shelf-ground.fm2",
                "65669e2b491a168e0289148222e5e86699d0b5f7e17d3488f5490a672f17c5e6", 6896),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def event(name, first, last, fields):
    return dict(id=name, start_frame=first, end_frame=last, kind="diagnostic", when={**ROOM, **fields})


def job(branch, end, trials, events, first_trace):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials, milestones=events,
                references={}, continuations=[], trace_windows=[dict(start_frame=first_trace, end_frame=end)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def edits(pads, branch):
    frame = branch + 1
    result = []
    for buttons, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return result


def running_pads(branch):
    for last_a, first, length, coast in product(range(6907, 6910), range(6904, 6910), range(1, 7), range(3)):
        pads = dict.fromkeys(range(branch + 1, SCOUT_END + 1), RB)
        pads.update(dict.fromkeys(range(first, first + length), LB))
        pads.update(dict.fromkeys(range(first + length, first + length + coast), B))
        for frame in range(branch + 1, last_a + 1):
            pads[frame] = pads[frame][:-1] + "A"
        yield f"a{last_a}-b{first}x{length}-c{coast}", pads.values()


def walking_pads(branch):
    for prep, delay, hold, coast in product(range(6898, 6903), (1, 2), range(12, 23), (0, 2, 4)):
        pads = dict.fromkeys(range(branch + 1, SCOUT_END + 1), RB)
        launch = prep + delay
        pads[prep] = LRB
        pads.update(dict.fromkeys(range(prep + 1, launch + coast), B))
        for frame in range(launch, launch + hold):
            pads[frame] = pads[frame][:-1] + "A"
        yield f"p{prep}-d{delay}-a{hold}-c{coast}", pads.values()


def scout(approach):
    _, _, branch = PARENTS[approach]
    schedules = running_pads(branch) if approach == "running" else walking_pads(branch)
    distinct = {}
    for label, pads in schedules:
        distinct.setdefault(tuple(pads), label)
    trials = [dict(id=label, edits=edits(pads, branch)) for pads, label in distinct.items()]
    contact = {"0x006d": 3, "0x0086": {"min": 17, "max": 35}, "0x00ce": {"min": 53, "max": 71},
               "0x0057": 0, "0x0785": 16}
    foot = {**contact, "0x0086": {"min": 20, "max": 35}}
    events = [event("first-stop", FIRST_CONTACT, SCOUT_END, contact),
              event("foot-in-range", FIRST_CONTACT, SCOUT_END, foot),
              event("live-end", SCOUT_END, SCOUT_END, {})]
    return job(branch, SCOUT_END, trials, events, FIRST_CONTACT)


def recovery(branch, movie):
    inherited = [line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|")]
    trials = []
    for turn, restart, boost, bridge in product((1, 2, 4, 6), (7, 9, 11, 13, 15), (0, 18, 22), (6944, 6948, 6952)):
        pads = dict.fromkeys(range(branch + 1, END + 1), B)
        pads[branch + turn] = LB
        pads.update(dict.fromkeys(range(branch + restart, END + 1), RB))
        if boost:
            pads.update(dict.fromkeys(range(branch + boost, branch + boost + 4), LRB))
        for frame in range(branch + 1, SCOUT_END + 1):
            pads[frame] = pads[frame][:-1] + inherited[frame - 1][-1]
        pads[bridge] = pads[bridge][:-1] + "A"
        label = f"l{turn}-r{restart}-g{boost}-j{bridge}"
        trials.append(dict(id=label, edits=edits(pads.values(), branch)))
    upper_side = {"0x006d": 3, "0x0086": {"min": 30, "max": 45}, "0x00ce": {"min": 64, "max": 71},
                  "0x0057": 0, "0x0785": 16, "0x0490": 253}
    lower = {"0x006d": 3, "0x0086": {"min": 20, "max": 63}, "0x00ce": 112, "0x001d": 0}
    hold = {"0x006d": 3, "0x0086": {"min": 20, "max": 66}, "0x0785": 1}
    events = [event("upper-east-side", branch + 1, END, upper_side), event("lower-row", branch + 1, END, lower),
              event("last-hold", branch + 1, END, hold), event("live-end", END, END, {})]
    return job(branch, END, trials, events, branch)


def coords(row):
    x = 256 * int(row["x_page"]) + int(row["x"]) + int(row["x_sub"]) / 256
    camera = 256 * int(row["camera_page"]) + int(row["camera_x"])
    return x, camera


def selects(approach, *, deeper=False):
    folder = OUT / f"{approach}-001"
    run = json.loads((folder / "run.json").read_text())
    path = folder / "milestones.csv"
    assert run["status"] == "complete" and digest(path) == run["outputs_sha256"][path.name]
    groups = {}
    for row in rows(path):
        if row["episode_id"] == "baseline" or row["milestone_id"] != "foot-in-range":
            continue
        x, camera = coords(row)
        if camera > 683:
            continue
        key = int(row["frame"]), int(row["y"]), int(row["y_speed"]), int(row["y_fraction"]), int(row["y_dummy"]), camera
        saved = groups.get(key)
        if saved is None or coords(saved)[0] < x:
            groups[key] = row
    ordered = sorted(groups.values(), key=lambda row: (coords(row)[1], coords(row)[1] - coords(row)[0], int(row["frame"])))
    if deeper:
        ordered = [row for row in ordered if int(row["y"]) == 53 and coords(row)[1] <= 680]
        ordered = sorted(ordered, key=lambda row: coords(row)[0], reverse=True)[:1]
        assert len(ordered) == 1 and coords(ordered[0]) == (791.9375, 680)
        assert int(ordered[0]["frame"]) == 6924
    for row in ordered[:3]:
        filename = row["episode_id"] + ".fm2"
        movie = folder / "candidates" / filename
        assert digest(movie) == run["candidate_sha256"][filename]
        yield row, movie


def execute(name, movie, config):
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(path),
                    "--out", str(OUT / f"{name}-001"), "--timeout", "180"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "running", "walking", "recover", "recover-deep"))
    args = parser.parse_args()
    for movie, expected, _ in PARENTS.values():
        assert digest(movie) == expected
    if args.stage == "check":
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config

        for label, (movie, _, _) in PARENTS.items():
            _, _, _, inputs = h.read_movie(movie)
            print(label, validate_config(scout(label), inputs)["bounds"])
        print("recovery", validate_config(recovery(FIRST_CONTACT, movie), inputs)["bounds"])
        return

    OUT.mkdir(parents=True, exist_ok=True)
    if args.stage in ("recover", "recover-deep"):
        deeper = args.stage == "recover-deep"
        labels = ("walking",) if deeper else PARENTS
        for label in labels:
            for index, (row, movie) in enumerate(selects(label, deeper=deeper), start=1):
                branch = int(row["frame"])
                print(f"Recovering {label} {movie.stem}: {branch}, camera {coords(row)[1]}, Y{row['y']}", flush=True)
                name = "recovery-deep" if deeper else f"recovery-{label}-{index:02d}-{branch}"
                execute(name, movie, recovery(branch, movie))
    else:
        execute(args.stage, PARENTS[args.stage][0], scout(args.stage))


if __name__ == "__main__":
    main()
