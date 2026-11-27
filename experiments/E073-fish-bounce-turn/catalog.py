#!/usr/bin/env python3
"""Rebuild the E073 birth, support and bounce evidence from fixed trial outputs."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E073"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as source:
        yield from csv.DictReader(source)


def load(path):
    return json.loads(path.read_text())


def check_pins(name):
    plan = load(HERE / name)
    for path, checksum in plan["sha256"].items():
        assert digest(ROOT / path) == checksum, path
    return plan


def completed(name):
    path = LOCAL / name
    report = load(path / "run.json")
    assert report["status"] == "complete", name
    assert report["counters"]["control_replays"] == 1, name
    for file, checksum in report["outputs_sha256"].items():
        assert digest(path / file) == checksum, (name, file)
    return path, report


def signed(value):
    return value if value < 128 else value - 256


def x_position(ram, slot=None):
    index = 0 if slot is None else slot + 1
    return 256 * ram[0x6D + index] + ram[0x86 + index] + (ram[0x400 + index] >> 4) / 16


def player(episode, frame, ram):
    return dict(episode=episode, frame=frame, x=x_position(ram), y=ram[0xCE],
                speed=signed(ram[0x57]), vertical_speed=signed(ram[0x9F]),
                state=ram[0x1D], camera=256 * ram[0x71A] + ram[0x71C],
                engine=ram[0x0E], pointer=ram[0x750], entrance=ram[0x751])


def fish(ram, slot):
    return dict(slot=slot, active=ram[0x0F + slot], id=ram[0x16 + slot],
                state=ram[0x1E + slot], x=x_position(ram, slot), y=ram[0xCF + slot],
                speed=signed(ram[0x58 + slot]), vertical_speed=signed(ram[0xA0 + slot]))


def spawn_observations():
    path, report = completed("fish-spawn-001")
    assert not list(rows(path / "milestones.csv"))
    observed = []
    previous = {}
    signatures = set()
    for row in rows(path / "trace.csv"):
        episode, frame = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if tuple(ram[a] for a in (0x75F, 0x75C, 0x770, 0x772, 0x74E, 0x0E, 0xB5)) != (7, 3, 1, 3, 3, 8, 1):
            continue
        for slot in range(4):
            actor = fish(ram, slot)
            if (actor["active"], actor["id"], actor["y"], actor["vertical_speed"],
                    ram[0xB6 + slot]) != (1, 20, 248, -5, 1):
                continue
            assert episode in previous and previous[episode][0] == frame - 1, (episode, frame)
            assert previous[episode][1][0x0F + slot] == 0, (episode, frame)
            p = player(episode, frame, ram)
            signatures.add((frame, slot, p["x"], int(actor["x"]), actor["speed"], p["speed"], ram[0x78F]))
            observed.append((p, actor))
        previous[episode] = (frame, ram)

    witnesses = [dict(player=p, fish=f) for p, f in observed
                 if p["episode"] in ("baseline", "both16435-h3")]
    return dict(counters=report["counters"], distinct_birth_signatures=len(signatures),
                observed_births=len(observed), selected_births=witnesses,
                slot_counts=dict(Counter(f["slot"] for _, f in observed)))


def stage(name, movies=None):
    path, report = completed(name)
    movies = movies or {}
    for episode, filename in movies.items():
        assert digest(HERE / "candidates" / filename) == report["candidate_sha256"][f"{episode}.fm2"]
    events = list(rows(path / "milestones.csv"))
    observed = []
    for event in events:
        episode = event["episode_id"]
        if episode in movies or event["milestone_id"] == "fish_stomp":
            ram = bytes.fromhex(event["ram_hex"])
            observed.append(dict(milestone=event["milestone_id"],
                                 player=player(episode, int(event["frame"]), ram), fish=fish(ram, 0)))
    return dict(counters=report["counters"], counts=dict(Counter(row["milestone_id"] for row in events)),
                witnessed=observed)


def collect():
    for name in ("definition.json", "definition-support.json", "definition-contact.json", "definition-corner.json"):
        check_pins(name)
    return dict(
        spawn=spawn_observations(),
        support=stage("fish-support-001", {
            "b16437-p1-j16454-h10": "near-fish-lip.fm2",
            "b16437-p1-j16461-h16": "near-fish-far-lip.fm2",
        }),
        near=stage("fish-contact-001"),
        far=stage("fish-corner-001"),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    dest = HERE / "evidence.json"
    payload = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        dest.write_text(payload)
    else:
        assert dest.read_text() == payload
    print("E073 compact birth, support and contact evidence matches the pinned trials.")
