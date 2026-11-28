#!/usr/bin/env python3
"""Compare controller recovery from the stock NES loaded east floor."""

import argparse
import csv
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E142"
E039 = ROOT / "local/experiments/E039/joint-001/useful.csv"
E106 = ROOT / "local/experiments/E106/replay-001"
FIRST, LAST = 16507, 16519
WEST, EAST = 3422 * 16, 3506 * 16 + 15
SOURCE_PIVOT = 16449
SHARED = ROOT / "experiments/E139-eight-four-two-update-turn/turn.py"
spec = importlib.util.spec_from_file_location("two_update_turn", SHARED)
hop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hop)
MASKS = (*range(8), *range(64, 72))
GROUND = tuple((raw, hop.input_class(raw, True, True)) for raw in MASKS)
LOADED = {**hop.FLOOR, "0x0750": 2, "0x0751": 0, "0x0785": 0, "0x0723": 0}
ANCHOR_BATCH = "anchors-decoded"


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def archived_pad(raw):
    return "".join(button if raw & (0x80 >> index) else "."
                   for index, button in enumerate("RLDUTSBA"))


def beam_prefixes():
    assert hop.digest(E039) == "0cdff32edb3f36d5d78bd78e4ddb4eb8540ef01e16dfec3d4917652b7c802e94"
    frames = {frame: {} for frame in range(FIRST, LAST + 1)}
    columns = ("x", "signed_speed", "force", "cached_speed", "facing", "moving")
    required = dict(state="0", engine="8", y="128", collision="255", side_timer="0", pointer="2", entrance="0")
    for row in rows(E039):
        frame = int(row["frame"])
        if frame in frames and all(row[key] == value for key, value in required.items()):
            frames[frame].setdefault(tuple(row[c] for c in columns), row)
    for frame, states in frames.items():
        ranked = sorted(states.values(), key=lambda row: (
            float(row["x"]) * 16 + hop.remaining_motion(int(row["signed_speed"]), frame),
            int(row["signed_speed"]), row["masks_hex"]))
        for index, row in enumerate(ranked[:12], 1):
            masks = bytes.fromhex(row["masks_hex"])
            assert len(masks) == frame - SOURCE_PIVOT
            pads = {f: archived_pad(raw) for f, raw in enumerate(masks, SOURCE_PIVOT + 1)}
            yield f"beam-f{frame}-{index:02d}", frame, pads


def input_rows(path):
    return [row.split("|")[2] for row in path.read_text().splitlines() if row.startswith("|")]


def recross_prefixes():
    manifest = E106 / "run.json"
    assert hop.digest(manifest) == "3795f9b7429d5bd780c8bc580edcb9fd03600b062a29f4904c20a777c7520f72"
    run = json.loads(manifest.read_text())
    path = E106 / "milestones.csv"
    assert run["status"] == "complete" and hop.digest(path) == run["outputs_sha256"][path.name]
    original = input_rows(hop.PARENT)
    for row in rows(path):
        label = row["episode_id"]
        if not label.endswith("-ground") or row["milestone_id"] != "water_loaded":
            continue
        frame = int(row["frame"])
        assert FIRST <= frame <= LAST and row["state"] == "0" and row["y"] == "128"
        movie = E106 / "candidates" / f"{label}.fm2"
        assert hop.digest(movie) == run["candidate_sha256"][movie.name]
        recorded = input_rows(movie)
        pads = {i: recorded[i - 1] for i in range(hop.BRANCH + 1, frame + 1)
                if recorded[i - 1] != original[i - 1]}
        yield f"recross-{label}", frame, pads


def prefixes():
    assert hop.digest(hop.PARENT) == hop.PARENT_HASH
    result = {name: (frame, pads) for name, frame, pads in (*beam_prefixes(), *recross_prefixes())}
    assert len(result) <= 180
    return result


def batch(trials, end):
    events = [dict(id="loaded-ground", kind="diagnostic", start_frame=FIRST, end_frame=end, when=LOADED)]
    return hop.config(trials, events, FIRST, end)


def anchors(records):
    folder = OUT / f"{ANCHOR_BATCH}-001"
    run = json.loads((folder / "run.json").read_text())
    path = folder / "trace.csv"
    assert run["status"] == "complete" and hop.digest(path) == run["outputs_sha256"][path.name]
    for row in rows(path):
        label, frame = row["episode_id"], int(row["frame"])
        if label not in records or frame != records[label][0]:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        assert all(ram[int(address, 16)] == value for address, value in LOADED.items())
        assert WEST <= hop.x_ticks(ram) <= EAST
        yield label, frame, ram


def search(records):
    observed = list(anchors(records))
    assert len(observed) == len(records)
    starts = {frame: [] for frame in range(FIRST, LAST + 1)}
    for label, frame, ram in observed:
        starts[frame].append((hop.ram_state(ram), hop.x_ticks(ram), label))
    active, transitions, west, peak = {}, 0, None, 0
    for frame in range(FIRST, hop.END):
        for movement, x, label in starts.get(frame, ()):
            if movement not in active or x < active[movement][0]:
                active[movement] = x, label, b""
        following = {}
        relax = {speed: hop.remaining_motion(speed, frame + 1) for speed in range(-40, 41)}
        for movement, (x, label, pads) in active.items():
            for raw, arguments in GROUND:
                moved = hop.advance(movement, arguments)
                pos = x + moved[0]
                transitions += 1
                if pos < WEST:
                    if west is None:
                        west = dict(frame=frame + 1, x_ticks=pos, root=label, pads=[*pads, raw])
                    continue
                if pos > EAST or pos + relax[moved[0]] > hop.MOUTH + hop.MARGIN:
                    continue
                previous = following.get(moved)
                if previous is None or pos < previous[0]:
                    following[moved] = pos, label, pads + bytes((raw,))
        active = following
        peak = max(peak, len(active))
        assert transitions <= 30_000_000 and peak <= 1_000_000, (frame, transitions, peak)
    ranked = sorted((x + hop.remaining_motion(m[0], hop.END), x, m, label, path)
                    for m, (x, label, path) in active.items())
    leaders = {}
    for projected, x, m, label, path in ranked:
        leaders.setdefault((x, m[0], m[1], m[3]), dict(bound_ticks=projected, x_ticks=x,
                                                       motion=list(m), root=label, pads=list(path)))
        if len(leaders) == 16:
            break
    return dict(anchors=len(observed), transitions=transitions, peak=peak, states=len(active),
                running=sum(m[0] <= -25 for m in active),
                qualifying=sum(projected <= hop.MOUTH for projected, *_ in ranked),
                first_west=west, leaders=list(leaders.values()))


def replay(records, report):
    witnesses = [(f"ground-{index:02d}", leader) for index, leader in enumerate(report["leaders"], 1)]
    if report["first_west"] is not None:
        witnesses.append(("west-contact", report["first_west"]))
    trials = []
    for name, witness in witnesses:
        frame, inherited = records[witness["root"]]
        pads = inherited.copy()
        pads.update((f, hop.mask(raw)) for f, raw in enumerate(witness["pads"], frame + 1))
        trials.append(dict(id=name, edits=hop.spans(pads)))
    hop.run_batch("replay", batch(trials, hop.END), output=OUT)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("anchors", "screen", "replay"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    records = prefixes()
    path = OUT / "ground-model.json"
    if args.stage == "anchors":
        trials = [dict(id=name, edits=hop.spans(pads)) for name, (_, pads) in records.items()]
        hop.run_batch(ANCHOR_BATCH, batch(trials, LAST), output=OUT)
    elif args.stage == "screen":
        report = search(records)
        with path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({name: value for name, value in report.items() if name != "leaders"}, flush=True)
    else:
        replay(records, json.loads(path.read_text()))


if __name__ == "__main__":
    main()
