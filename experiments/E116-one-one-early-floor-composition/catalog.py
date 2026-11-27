#!/usr/bin/env python3
"""Check the saved 1-1 floor and flag observations and selected replays."""

from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path

from scout import END, OUT, SURFACE


HERE = Path(__file__).resolve().parent
FIRST = 1279
WITNESS = "j1230-h2-right1281-left-left"
REPLAYS = {"early-floor": "stock", "faster-approach": "combined-force"}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def x(ram):
    return ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256


def signed(value):
    return value if value < 128 else value - 256


def point(frame, ram):
    return dict(frame=frame, x=x(ram), y=ram[0xCE], raw_x=signed(ram[0x57]),
                x_force=ram[0x705], cached_x=ram[0x700], raw_y=signed(ram[0x9F]),
                moving=ram[0x45], facing=ram[0x33], state=ram[0x1D],
                collision=ram[0x490], engine=ram[0x0E])


def verify(label, manifest, native):
    path = OUT / f"fceux-{label}-001"
    pinned = json.loads((path / "validation.json").read_text())
    digest_movie = manifest["candidate_sha256"][f"{WITNESS}.fm2"]
    assert pinned["status"] == "complete" and pinned["hashes"]["movie"] == digest_movie
    assert digest(HERE / "candidates" / f"{label}.fm2") == digest_movie
    assert digest(path / "trace.csv") == pinned["trace_sha256"]
    fceux = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path / "trace.csv")}
    assert list(fceux) == list(range(FIRST, END + 1))
    assert fceux == native
    return dict(hashes=pinned["hashes"], trace_sha256=pinned["trace_sha256"],
                matching_internal_ram_frames=len(native),
                checkpoints=[point(frame, fceux[frame]) for frame in range(1280, 1288)])


def main():
    batches, replays = {}, {}
    for family in SURFACE:
        folder = OUT / f"{family}-001"
        run = json.loads((folder / "run.json").read_text())
        assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
        for name in ("trace.csv", "milestones.csv"):
            assert digest(folder / name) == run["outputs_sha256"][name]
        counts = Counter()
        best_floor, best_rise = None, None
        for row in rows(folder / "milestones.csv"):
            name, frame, event = row["episode_id"], int(row["frame"]), row["milestone_id"]
            if name == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if event == "flag":
                counts[f"{event}/{frame}/Y{ram[0xCE]}/engine{ram[0x0E]}"] += 1
            else:
                counts[f"{event}/{frame}"] += 1
            if event == "floor" and (best_floor is None or x(ram) > best_floor["x"]):
                best_floor = dict(trial=name, **point(frame, ram))
        retained = {}
        for row in rows(folder / "trace.csv"):
            name, frame = row["episode_id"], int(row["frame"])
            if name == "baseline":
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if name == WITNESS:
                retained[frame] = ram
            if (frame == 1287 and ram[0x0E] == 8 and ram[0xCE] == 164 and ram[0x9F] >= 128
                    and (best_rise is None or x(ram) > best_rise["x"])):
                best_rise = dict(trial=name, **point(frame, ram))
        batches[family] = dict(source=run["source"], counters=run["counters"],
                               milestones=dict(sorted(counts.items())), best_floor=best_floor,
                               best_unattached_rising_y164_on_1287=best_rise,
                               trace_sha256=run["outputs_sha256"]["trace.csv"])
        for label, source in REPLAYS.items():
            if family == source:
                replays[label] = verify(label, run, retained)
    assert all("/engine5" not in key and not key.startswith("immediate_tail/")
               for batch in batches.values() for key in batch["milestones"])
    return dict(batches=batches, replays=replays, timing_candidates=0)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
