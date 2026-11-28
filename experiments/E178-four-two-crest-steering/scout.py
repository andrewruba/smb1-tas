#!/usr/bin/env python3
"""Compare horizontal NES inputs across the running jump into the 4-2 strip."""

import argparse
import csv
from dataclasses import dataclass
from hashlib import file_digest, sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E178"
E130 = ROOT / "experiments/E130-four-two-shelf-descent"
RISING_PASS = ROOT / "experiments/E151-four-two-second-strip-underpass/candidates/rising-pass.fm2"
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs_v2 import h, validate_config  # noqa: E402

sys.path.insert(0, str(E130))
from edge import MOVIE, config as edge_config  # noqa: E402

sys.path.remove(str(E130))
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}
SCOUT_END, END = 6943, 6982
B, LB, RB, LRB = "......B.", ".L....B.", "R.....B.", "RL....B."
DIRECTIONS = B, LB, RB, LRB


@dataclass(frozen=True)
class Root:
    label: str
    start: int
    movie_sha256: str
    launch: int = 0
    trial: str = ""


ROOTS = (
    Root("early", 6936, "e64269cb11e2c13844062752bd7a15b6e2a5d29377ea741921769c4b5cfbe766",
         6923, "face-left-h11-coast5-brake0"),
    Root("west", 6937, "50b926e233675b20306c620b52f61637c9574490004ab6f150aa0d7b586c473e",
         6924, "face-left-h11-coast4-brake6"),
    Root("high", 6937, "ee7a03f848d9026fdedd80a8f26a1a97dfd0e90d0c43a980683bd396d8f1bcb0",
         6924, "face-left-h12-coast4-brake6"),
    Root("deep", 6938, "74e284ef8b45898a58538e5c5f09cdf2baf5a68649e7f342a2fa265aefe4a251"),
)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def source(root):
    if root.launch:
        _, lines, indices, _ = h.read_movie(MOVIE)
        trial = next(trial for trial in edge_config(root.launch)["trials"] if trial["id"] == root.trial)
        movie = h.edited_movie(lines, indices, trial)
    else:
        movie = RISING_PASS.read_bytes()
    assert sha256(movie).hexdigest() == root.movie_sha256, root.label
    return movie


def event(id_, first, last, detail):
    return dict(id=id_, kind="diagnostic", start_frame=first, end_frame=last, when={**ROOM, **detail})


def job(branch, end, trials, events, trace_start):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=trace_start, end_frame=end)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def edits(pads):
    return [dict(frame=frame, length=1, buttons=mask) for frame, mask in sorted(pads.items())]


def scout(root, movie):
    pads = [line.split(b"|")[2].decode("ascii") for line in movie.splitlines() if line.startswith(b"|")]
    original = tuple(pads[root.start - 1:root.start + 3])
    trials = []
    for choices in product(range(len(DIRECTIONS)), repeat=4):
        masks = tuple(DIRECTIONS[index][:-1] + pad[-1] for index, pad in zip(choices, original, strict=True))
        if masks != original:
            trials.append(dict(id="crest-" + "".join(map(str, choices)),
                               edits=edits(dict(enumerate(masks, start=root.start)))))
    assert len(trials) == 255
    return job(root.start - 1, SCOUT_END, trials, [event("live-end", SCOUT_END, SCOUT_END, {})], root.start - 1)


def recovery(branch):
    trials = []
    for directions, restart, boost in product(product(DIRECTIONS, repeat=3), (6, 8, 10), (False, True)):
        pads = dict.fromkeys(range(branch + 1, END + 1), B)
        pads.update(dict(enumerate(directions, start=branch + 1)))
        pads.update(dict.fromkeys(range(branch + restart, END + 1), RB))
        if boost:
            pads.update(dict.fromkeys(range(6960, 6964), LRB))
        label = "".join(str(DIRECTIONS.index(mask)) for mask in directions)
        trials.append(dict(id=f"b{label}-r{restart}-g{int(boost)}", edits=edits(pads)))
    events = [event("last-hold", branch + 1, END, {"0x0785": 1}),
              event("lower-floor", branch + 1, END, {"0x001d": 0, "0x00ce": 176}),
              event("live-end", END, END, {})]
    return job(branch, END, trials, events, branch)


def coords(ram):
    assert ram[0x400] % 16 == 0
    return (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16, ram[0x71A] * 256 + ram[0x71C]


def relevant_contact(ram):
    x, camera = coords(ram)
    return (852 * 16 <= x < 864 * 16 and camera <= 746 and 117 <= ram[0xCE] <= 127 and
            ram[0x9F] < 128 and ram[0x57] == 0 and ram[0x785] == 16 and
            all(ram[int(key, 16)] == value for key, value in ROOM.items()))


def contact_key(frame, ram):
    fields = (0xCE, 0x9F, 0x416, 0x433, 0x70A, 0x33, 0x45, 0x490, 0x700, 0x703, 0x705, 0x783)
    return (frame, *coords(ram), *(ram[index] for index in fields))


def saved_contacts(root):
    folder = OUT / f"scout-{root.label}-001"
    report = json.loads((folder / "run.json").read_text())
    path = folder / "trace.csv"
    assert report["status"] == "complete" and digest(path) == report["outputs_sha256"][path.name]
    saved, baseline = {}, set()
    for row in rows(path):
        ram = bytes.fromhex(row["ram_hex"])
        if not relevant_contact(ram):
            continue
        frame, episode = int(row["frame"]), row["episode_id"]
        key = contact_key(frame, ram)
        if episode == "baseline":
            baseline.add(key)
        else:
            x, camera = coords(ram)
            saved.setdefault(key, (root.label, frame, x, camera, ram[0x45] == 2, folder, episode, report))
    return {key: item for key, item in saved.items() if key not in baseline}


def selected_contacts():
    all_contacts, selected = {}, {}
    for root in ROOTS:
        contacts = saved_contacts(root)
        all_contacts.update(contacts)
        if contacts:
            key = max(contacts, key=lambda key: (contacts[key][4], key[1] - 16 * key[2], key[1], -key[0]))
            selected[key] = contacts[key]
    ordered = sorted((key for key in all_contacts if key not in selected),
                     key=lambda key: (key[0], -all_contacts[key][4], -(key[1] - 16 * key[2]), -key[1]))
    for key in ordered[:2]:
        selected[key] = all_contacts[key]
    return list(selected.values())


def execute(name, movie_path, cfg):
    config_path = OUT / f"{name}.json"
    with config_path.open("x") as stream:
        json.dump(cfg, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie_path),
                    "--config", str(config_path), "--out", str(OUT / f"{name}-001"), "--timeout", "150"],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "scout", "recover"))
    parser.add_argument("--root", choices=tuple(root.label for root in ROOTS))
    args = parser.parse_args()
    if args.stage == "check":
        _, _, _, inputs = h.read_movie(MOVIE)
        for root in ROOTS:
            print(root.label, validate_config(scout(root, source(root)), inputs)["bounds"])
        for frame in (6935, SCOUT_END):
            print("recovery", frame, validate_config(recovery(frame), inputs)["bounds"])
        return

    OUT.mkdir(parents=True, exist_ok=True)
    if args.stage == "scout":
        for root in ROOTS:
            if args.root is None or root.label == args.root:
                movie = source(root)
                path = OUT / f"{root.label}-parent.fm2"
                with path.open("xb") as stream:
                    stream.write(movie)
                execute(f"scout-{root.label}", path, scout(root, movie))
        return

    for index, (label, frame, x, camera, east, folder, episode, report) in enumerate(selected_contacts(), start=1):
        filename = f"{episode}.fm2"
        path = folder / "candidates" / filename
        assert digest(path) == report["candidate_sha256"][filename]
        print(f"Recovering {label}/{episode} at {frame}, X={x / 16}, camera={camera}, moving west={east}", flush=True)
        execute(f"recovery-{index:02d}-{label}-{frame}-{episode}", path, recovery(frame))


if __name__ == "__main__":
    main()
