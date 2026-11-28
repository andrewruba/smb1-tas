#!/usr/bin/env python3
"""Change A release timing in stock NES Super Mario Bros. 4-2."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E166"
BRANCH, END = 6921, 6982
SEEDS = {
    "held": ("E151-four-two-second-strip-underpass/candidates/held-camera.fm2",
             "bd97b596d38140a9a183eb19c728cce6768bc6146a22d88ca0856266ea8595ea", 6925),
    "earlier": ("E154-four-two-early-inward-strip/candidates/earlier-launch.fm2",
                "45e5f016fcf73728ba3afa89a09d9ad23e22e489180fe3bfd7c76e37235b5493", 6924),
}
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}
STRIP = {"0x006d": 3, "0x0086": {"min": 83, "max": 103}}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_seed(name):
    relative, checksum, launch = SEEDS[name]
    movie = ROOT / "experiments" / relative
    assert digest(movie) == checksum
    pads = [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]
    first_release = next(frame for frame in range(launch + 1, launch + 16) if pads[frame - 1][-1] != "A")
    assert pads[launch - 2][-1] != "A" and pads[launch - 1][-1] == "A"
    return movie, pads, launch, first_release


def edits(pads):
    frame = BRANCH + 1
    for mask, group in groupby(pads):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=mask)
        frame += length


def event(name, first, last, observed):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when={**ROOM, **observed})


def build(pads, launch, first_release, late=False):
    gaps = (list(product((9, 10), (1, 2))) if late
            else [(0, 0), *product(range(1, 9), (1, 2))])
    original = tuple(pads[BRANCH:END])
    unique = {}
    for (start, length), extra, coast in product(gaps, range(6 if late else 4), range(10)):
        if late and launch + start + length >= first_release + extra:
            continue
        changed = list(original)
        for frame in range(launch + 1, first_release + extra):
            pressed = not (launch + start <= frame < launch + start + length)
            changed[frame - BRANCH - 1] = pads[frame - 1][:-1] + ("A" if pressed else ".")
        if coast:
            index = launch + coast - BRANCH - 1
            changed[index] = ".." + changed[index][2:]
        changed = tuple(changed)
        if changed != original:
            unique.setdefault(changed, f"r{start}-n{length}-a{extra}-b{coast}")
    trials = [dict(id=label, edits=list(edits(changed))) for changed, label in unique.items()]
    events = [event("stop", 6936, 6954, {**STRIP, "0x0057": 0, "0x0785": 16}),
              event("lower-floor", 6944, 6970, {"0x001d": 0, "0x00ce": 176}),
              event("live-end", END, END, {})]
    ceiling = BRANCH + (len(trials) + 2) * (END - BRANCH)
    assert len(trials) <= (240 if late else 680) and ceiling <= 48_523
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, trace_windows=[dict(start_frame=6936, end_frame=6975),
                                                 dict(start_frame=END, end_frame=END)],
                references={}, continuations=[], limits=dict(max_episodes=len(trials) + 1,
                                                             max_emulated_frames=ceiling))


def execute(name, check, late):
    movie, pads, launch, release = read_seed(name)
    payload = json.dumps(build(pads, launch, release, late), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    if check:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "inputs.json"
            path.write_text(payload)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    if late:
        name = f"{name}-late"
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        stream.write(payload)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"{name}-001"),
                    "--timeout", "240"], cwd=ROOT, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", nargs="?", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--late", action="store_true")
    args = parser.parse_args()
    if not args.check and args.seed is None:
        parser.error("select a seed or use --check")
    for name in (args.seed,) if args.seed else SEEDS:
        execute(name, args.check, args.late)
