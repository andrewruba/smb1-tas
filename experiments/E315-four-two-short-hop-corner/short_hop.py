#!/usr/bin/env python3
"""Compare independent controller inputs around the short 4-2 roof hop."""

import argparse
from collections import defaultdict
import json
from pathlib import Path
import re
import sys
from typing import NamedTuple


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E313-four-two-postlock-falling-jump"))
import descent


stairs, roof = descent.stairs, descent.roof
BRANCH, END = descent.BRANCH, descent.END
ARCHIVE = ROOT / "local/experiments/E122/agent-roof-early-hop"
OUT = ROOT / "local/experiments/E315"
CONFIG_HASH = "fa48329573f960934f315ba5998d72bcdd954de8ea6d2d6042c6a76b387e76ca"
MILESTONE_HASHES = (
    "6fdfb7fc8886ac8f013bc4b0442b011667d9b6a1629a9c6e134eb8f14e8611ce",
    "8c06736b0e1b247f509373ab3aafe03e3d215241202f79907ace4a4a321f4d7d",
    "2c2a87aa7d0bf3a9557326d620d3cdb6098df8e318675d49966396b9516d02b7",
)
MAX_ADVANCES, MAX_VARIANTS = 13_000_000, 282_880
RECORDED_GROUPS = ("support", "bypass", "clearance", "lip")


class History(NamedTuple):
    archived: str
    launch: int
    hold: int
    window: int = 0
    corner: tuple = ()

    def label(self):
        if not self.corner:
            return self.archived
        return f"{self.archived}-w{self.window}-" + "".join(map(str, self.corner))


def pad_bits(text):
    return sum(1 << bit for bit, character in enumerate(text) if character not in ". ")


def read_archive():
    config_path = ARCHIVE / "defined.json"
    assert roof.digest(config_path) == CONFIG_HASH
    config = stairs.read_json(config_path)
    assert config["branch_frame"] == BRANCH and config["end_frame"] == 7661
    assert len(config["trials"]) == 2210
    parent = stairs.movie_pads(roof.MOVIE)
    bases = {}
    for trial in config["trials"]:
        label = trial["id"]
        match = re.fullmatch(r"j(\d+)-h(\d+)-l(\d+)-r[01]", label)
        launch, hold, brake = map(int, match.groups())
        assert 7597 <= launch <= 7606 and 1 <= hold <= 10 and 7618 <= brake <= 7630
        pads = bytearray(pad_bits(parent[f - 1]) if f <= 7661 else descent.LEFT
                         for f in range(BRANCH + 1, END + 1))
        for edit in trial["edits"]:
            first, length = edit["frame"], edit["length"]
            mask = pad_bits(edit["buttons"])
            pads[first - BRANCH - 1:first - BRANCH - 1 + length] = bytes([mask] * length)
        held = [frame for frame, pad in enumerate(pads, BRANCH + 1) if pad & descent.A]
        assert held == list(range(launch, launch + hold)), (label, held)
        bases[label] = History(label, launch, hold), bytes(pads)

    recorded = defaultdict(dict)
    for index, expected in enumerate(MILESTONE_HASHES, 1):
        folder = ARCHIVE / f"batch-{index}-001"
        report = stairs.read_json(folder / "run.json")
        milestone_path = folder / "milestones.csv"
        assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
        assert roof.digest(milestone_path) == report["outputs_sha256"][milestone_path.name] == expected
        for row in stairs.rows(milestone_path):
            name = row["episode_id"]
            if name != "baseline":
                assert name in bases
                frame = int(row["frame"])
                snapshot = bytes.fromhex(row["ram_hex"])
                assert descent.warp_locked(snapshot)
                overwritten = recorded[name].setdefault(frame, stairs.pose(snapshot))
                assert overwritten == stairs.pose(snapshot)
    return bases, recorded


def corner_pads(archive, history):
    pads = bytearray(archive[history.archived][1])
    for frame, direction in enumerate(history.corner, history.window):
        index = frame - BRANCH - 1
        pads[index] = (pads[index] & descent.A) | descent.B | direction
    return bytes(pads)


def collect(groups, history, samples):
    descent.measure(groups, history, samples)
    for frame in range(7626, 7632):
        previous, pose = samples[frame - BRANCH - 2:frame - BRANCH]
        if previous.x < 957 * 16 <= pose.x and pose.state and pose.vy > 0:
            groups["lip"].setdefault((frame, pose), (history, None, None))
            break


def screen(root, archive, recorded):
    groups = {name: {} for name in (*descent.GROUPS, "lip")}
    prefixes = {}
    control_checks = eligible_windows = base_advances = 0
    for name, (history, pads) in archive.items():
        samples = descent.poses(root, pads)
        base_advances += len(samples)
        for frame, known in recorded.get(name, {}).items():
            actual = samples[frame - BRANCH - 1]
            assert actual == known, (name, frame, actual, known)
            control_checks += 1
        collect(groups, history, samples)
        reland = next((frame for frame, pose in enumerate(samples, BRANCH + 1)
                       if frame > history.launch and pose.state == 0 and pose.y == 32), None)
        for threshold in descent.windows(history.launch, history.hold):
            frame = threshold - 1
            if not 7624 <= frame <= 7631 or (reland is not None and reland < frame):
                continue
            offset = frame - BRANCH - 1
            previous = samples[offset - 1]
            if previous.state and previous.vy > 0 and 944 * 16 <= previous.x <= 976 * 16 and previous.y <= 60:
                eligible_windows += 1
                keep_a = bytes(pad & descent.A for pad in pads[offset:offset + 3])
                tail = pads[offset + 3:]
                key = frame, previous, keep_a, tail
                prefixes.setdefault(key, (history, samples[:offset]))
    assert len(archive) == 2210
    original_supports = {"distinct": len(groups["support"]),
                         "best": descent.ranking(groups["support"], "support")[0]}

    advances, variants = base_advances, 0
    for (frame, before, a_bits, tail), (history, prefix) in prefixes.items():
        for directions in descent.CORNER_PADS:
            pads = bytes(descent.B | direction | a for direction, a in zip(directions, a_bits)) + tail
            advances += len(pads)
            variants += 1
            assert advances <= MAX_ADVANCES and variants <= MAX_VARIANTS
            changed = history._replace(window=frame, corner=directions)
            samples = descent.poses(before, pads)
            collect(groups, changed, prefix + samples)

    cards = {}
    for name in RECORDED_GROUPS:
        group = groups[name]
        if name == "lip":
            useful = {key: value for key, value in group.items() if 32 <= key[1].y < 56}
            ranking = descent.ranking(useful or group, "near_lip")
        else:
            ranking = descent.ranking(group, name)
        cards[name] = {"distinct": len(group), "leaders": ranking[:4]}
    qualifying = sum(descent.endpoint(frame, pose) <= roof.MOUTH
                     for name in ("support", "bypass") for frame, pose in groups[name])
    return {"archive_config_sha256": CONFIG_HASH, "archive_milestone_sha256": MILESTONE_HASHES,
            "base_histories": len(archive), "base_supports": original_supports,
            "archived_milestones_matched": control_checks, "eligible_windows": eligible_windows,
            "distinct_windows": len(prefixes), "changed_window_histories": variants,
            "modeled_advances": advances, "qualifying_states": qualifying, "groups": cards}


def selected(report):
    leaders = {}
    for name in RECORDED_GROUPS:
        for item in report["groups"][name]["leaders"]:
            leaders.setdefault(item["id"], item)
    assert len(leaders) <= 16
    return leaders


def native(report, root, branch_ram, archive):
    leaders = selected(report)
    original = stairs.movie_pads(roof.MOVIE)
    pads = {}
    trials = []
    for label, item in leaders.items():
        description = item["history"]
        history = History(**(description | {"corner": tuple(description["corner"])}))
        pads[label] = corner_pads(archive, history)
        trials.append(stairs.edited_trial(label, dict(enumerate(pads[label], BRANCH + 1)), original))
    stairs.OUT = OUT
    actual = stairs.run_native("leaders", roof.MOVIE, BRANCH, END, trials, 9000)
    trace_path = OUT / "leaders-001" / "trace.csv"
    pinned_control, _ = stairs.pinned(roof.CONTROL, roof.MOVIE, BRANCH, END)
    assert stairs.trace(trace_path, BRANCH, END, "baseline") == pinned_control
    for label, inputs in pads.items():
        assert actual[label][BRANCH] == branch_ram
        for frame, pose in enumerate(descent.poses(root, inputs), BRANCH + 1):
            observed = actual[label][frame]
            assert descent.warp_locked(observed) and pose == stairs.pose(observed), (label, frame)
    receipt = stairs.read_json(OUT / "leaders-001" / "run.json")
    return actual, {"checked_histories": len(actual), "compared_movement_updates": len(actual) * (END - BRANCH),
                    "pinned_control_ram_samples": len(pinned_control),
                    "native_trace_sha256": receipt["outputs_sha256"]["trace.csv"], "counters": receipt["counters"]}


def catalog(data, root, branch_ram, archive):
    actual, verified = native(data, root, branch_ram, archive)
    observations = {}
    pins = {"support": "support", "lip": "falling-lip"}
    for group, suffix in pins.items():
        folder = OUT / f"fceux-{suffix}-001"
        if not folder.exists():
            continue
        leader = data["groups"][group]["leaders"][0]
        name = leader["id"]
        movie = OUT / "leaders-001" / "candidates" / f"{name}.fm2"
        trace, trace_hash = stairs.pinned(folder, movie, BRANCH, END)
        assert trace == actual[name]
        assert roof.digest(HERE / "candidates" / f"{suffix}.fm2") == roof.digest(movie)
        checkpoints = (7625, 7627, 7655) if group == "support" else (7626, 7636, 7652)
        observations[group] = {"id": name, "movie_sha256": roof.digest(movie), "trace_sha256": trace_hash,
                               "matched_ram_samples": len(trace),
                               "checkpoints": [descent.describe(frame, stairs.pose(trace[frame]))
                                               for frame in checkpoints]}
    summary = data | {"native": verified, "pinned": observations}
    summary["groups"] = {name: group | {"leaders": group["leaders"][:1]} for name, group in data["groups"].items()}
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "native", "report"))
    args = parser.parse_args()
    root, branch_ram, source = descent.source()
    archive, recorded = read_archive()
    path = OUT / "screen.json"
    if args.stage == "check":
        data = source | {"archived_histories": len(archive), "archived_milestones": sum(map(len, recorded.values()))}
    elif args.stage == "screen":
        data = source | screen(root, archive, recorded)
        OUT.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2) + "\n")
    else:
        saved = stairs.read_json(path)
        data = native(saved, root, branch_ram, archive)[1] if args.stage == "native" else catalog(
            saved, root, branch_ram, archive)
    print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
