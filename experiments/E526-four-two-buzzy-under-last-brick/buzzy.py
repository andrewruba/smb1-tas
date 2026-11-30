#!/usr/bin/env python3
"""Measure the first ordinary Buzzy under the last 4-2 brick."""

import argparse
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
EXP = HERE.parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E526"
START, END = 7093, 7137
SLOT = 3
WARM_NAME = "n7055-a29-t7094-a16"
LIFT_NAME = "root0-n7053-a31-t7094-a17"
SOURCE = EXP / "E512-four-two-faster-head-bump-takeoff/candidates/faster-gap123-source.fm2"
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"
sys.path.insert(0, str(EXP / "E320-four-two-fast-release-source"))
import carry

carry.OUT = OUT
spec = importlib.util.spec_from_file_location(
    "dry_run_jump", EXP / "E146-four-two-warp-opening-jumps/opening.py"
)
dry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dry)


def archive(experiment, name, first=START, last=END):
    folder = LOCAL / experiment / "tall"
    receipt = carry.load(folder / "run.json")
    toolchain = carry.load(ROOT / "toolchain.json")
    trace = folder / "trace.csv"
    movie = folder / "candidates" / f"{name}.fm2"
    assert receipt["status"] == "complete"
    assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["runner"] == carry.digest(ROOT / toolchain["nesl"]["executable_path"])
    assert receipt["outputs_sha256"]["trace.csv"] == carry.digest(trace)
    assert receipt["candidate_sha256"][movie.name] == carry.digest(movie)
    samples = {frame: ram for episode, frame, ram in carry.observed(folder)
               if episode == name and first <= frame <= last}
    assert list(samples) == list(range(first, last+1))
    return movie, samples, dict(tape=name, movie_sha256=carry.digest(movie),
                                trace_sha256=receipt["outputs_sha256"]["trace.csv"])


def tile(ram, x, y):
    bank = 0x5d0 if x >> 8 & 1 else 0x500
    return ram[bank + (x >> 4 & 15) + (y & 0xf0) - 32]


def ordinary_buzzy(ram):
    return (ram[0x0f+SLOT], ram[0x16+SLOT], ram[0x1e+SLOT],
            ram[0x049a+SLOT], ram[0xb6+SLOT]) == (1, 2, 0, 3, 1)


def boxes(ram):
    player = list(ram[0x4ac:0x4b0])
    offset = 0x4b0+4*SLOT
    actor = list(ram[offset:offset+4])
    return player, actor


def horizontal_contact(ram):
    if not carry.live(ram) or ram[0x09] & 1 or ram[0x03d8+SLOT] or not ordinary_buzzy(ram):
        return False
    player, actor = boxes(ram)
    assert ram[0x0499] == 1
    assert (actor[1], actor[3]) == (ram[0xcf+SLOT]+9, ram[0xcf+SLOT]+21)
    return max(player[0], actor[0]) <= min(player[2], actor[2])


def observation(frame, ram):
    player, actor = boxes(ram)
    return dict(frame=frame, x=carry.x16(ram)/16, y=ram[0xce], speed=ram[0x57],
                y_speed=carry.signed(ram[0x9f]), player_box=player, buzzy_box=actor,
                buzzy_x=256*ram[0x6e+SLOT]+ram[0x87+SLOT], buzzy_y=ram[0xcf+SLOT])


def on_cap(samples, frame):
    return all(carry.live(samples[f]) and samples[f][0x57] == 40
               and samples[f][0x750:0x752] == bytes((47, 0))
               and carry.x16(samples[f]) == carry.x16(samples[START])+40*(f-START)
               for f in range(START, frame+1))


def trace_summary(samples):
    contacts = [observation(f, ram) for f, ram in samples.items() if horizontal_contact(ram)]
    on_pace = [row for row in contacts if on_cap(samples, row["frame"])]
    bounce = [f for f, ram in samples.items()
              if ram[0x16+SLOT] == 2 and ram[0x1e+SLOT] == 4 and ram[0x9f] == 252]
    first_loss = next((f for f in samples if not on_cap(samples, f)), None)
    if first_loss is not None:
        ram = samples[first_loss]
        event = dict(frame=first_loss, x=carry.x16(ram)/16, y=ram[0xce], engine=ram[0x0e],
                     speed=ram[0x57], timer=ram[0x785], collision=ram[0x490])
        if ram[0x0e] == 11:
            assert ram[0x756] == 0 and ram[0x9f] == 252
            assert ram[0x18] == 13 and ram[0x493] & 1
            event.update(player_box=boxes(ram)[0], piranha_box=list(ram[0x4b8:0x4bc]))
        first_loss = event
    return dict(horizontal=contacts, capped_contact_updates=[p["frame"] for p in on_pace],
                lowest_capped_box_edge=max((p["player_box"][3] for p in on_pace), default=None),
                first_cap_loss=first_loss,
                stomp_updates=bounce, cap_through_end=on_cap(samples, END))


def geometry(samples):
    assert (carry.x16(samples[START]), samples[START][0xce], samples[START][0x1d],
            samples[START][0x57], samples[START][0x700], samples[START][0x0d]) == (19265, 112, 0, 40, 40, 64)
    assert all(ordinary_buzzy(samples[f]) and samples[f][0xcf+SLOT] == 184
               and samples[f][0x0791] == 0 for f in range(START, END+1))
    pipe = [(0x12, 0x13)] + [(0x14, 0x15)]*6
    for frame in range(7105, 7136):
        ram = samples[frame]
        assert [(tile(ram, 1248, y), tile(ram, 1264, y)) for y in range(96, 193, 16)] == pipe
        assert (tile(ram, 1280, 144), tile(ram, 1296, 144)) == (0x52, 0x5c)
        assert all(tile(ram, 1232, y) == 0 for y in range(64, 144, 16))
    positions = {f: (carry.x16(samples[START])+40*(f-START))//16 for f in range(START, END+1)}
    pipe_feet = [f for f, x in positions.items() if any(1248 <= x+dx < 1280 for dx in (3, 12))]
    brick_feet = [f for f, x in positions.items() if any(1280 <= x+dx < 1312 for dx in (3, 12))]
    first_right_side = next(f for f, x in positions.items() if x+13 >= 1248)
    assert (first_right_side, pipe_feet[0], pipe_feet[-1], brick_feet[0], brick_feet[-1]) == (
        7106, 7106, 7122, 7119, 7134)
    return dict(pipe_feet=[pipe_feet[0], pipe_feet[-1]], brick_feet=[brick_feet[0], brick_feet[-1]],
                first_right_probe=first_right_side, first_pipe_y=96, brick_y=144,
                theoretical_max_capped_brick_box_bottom=148, ordinary_buzzy_box_top=193)


def dry_clearance(samples):
    summaries = []
    for launch, hold in product((7094, 7095), range(1, 33)):
        y, speed, force, fraction, ascent, descent, state = dry.leap(40)
        motion = (112, speed, force, fraction, ascent, descent, state)
        frames = {}
        for f in range(launch, 7107):
            motion = dry.fall(motion, f < launch+hold)
            frames[f] = motion[0]
            x = carry.x16(samples[f])//16
            assert tile(samples[f], x+8, motion[0]+18) == 0
        summaries.append((launch, hold, frames))
    # Feet start at the Y144 shelf. The stock short arc is still above
    # that shelf through the right side's first possible tall-pipe hit.
    assert max(y for _, _, frames in summaries for y in frames.values()) < 112
    # Check the stock running curve through the first tall side probe.
    observed = [row for launch, hold, row in summaries if (launch, hold) == (7094, 16)][0]
    assert all(samples[f][0xce] == y for f, y in observed.items())
    return dict(dry_release_histories=len(summaries), checked_warm_frames=len(observed),
                maximum_provisional_y_at_first_probe=max(row[7106] for _, _, row in summaries),
                maximum_y_while_over_tall_pipe=71)


def compare_pin(movie, samples):
    for platform in ("minimal", "offscreen"):
        folder = OUT / f"fceux-{platform}"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                            "--out", str(folder), "--start", str(START), "--end", str(END)],
                           cwd=ROOT, env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"),
                           check=False, stdout=sys.stderr)
        if (folder / "complete.txt").is_file():
            replay, trace = carry.pin_samples(movie, folder)
            assert replay == samples
            return dict(movie_sha256=carry.digest(movie), trace_sha256=trace, matching_samples=len(replay))
    raise RuntimeError(f"No complete pinned replay for {movie.name}")


def run(play):
    movie, warm, warm_receipt = archive("E512", WARM_NAME)
    _, lift, lift_receipt = archive("E522", LIFT_NAME)
    e512, source_trace = carry.pin_samples(SOURCE, LOCAL / "E512/fceux-faster-gap123-source")
    stock = {f: e512[f] for f in range(START, END+1)}
    route_geometry = geometry(warm)
    assert all(tile(lift[f], 1280, 144) == 0x52 and tile(stock[f], 1296, 144) == 0x5c
               for f in range(7105, 7135))
    proof = dry_clearance(warm)
    schedules = [(f"j{date}-a{hold}", carry.route(START, END, [(date, hold)]))
                 for date, hold in product((7094, 7095), range(5, 9))]
    job = carry.job_for(movie, START, END, schedules, ((START, END),))
    assert len(job["trials"]) == 8 and job["limits"]["max_emulated_frames"] <= 7550
    data, receipt = carry.batch("short", movie, job, play)
    assert data.pop("baseline") == warm
    original = carry.fm2.read_movie(movie)[3]
    observations = {}
    for name, samples in data.items():
        candidate = OUT / "short/candidates" / f"{name}.fm2"
        assert receipt["candidates"][candidate.name] == carry.digest(candidate)
        changed = carry.fm2.read_movie(candidate)[3]
        assert changed[:START] == original[:START] and changed[END:] == original[END:]
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(original, changed, strict=True))
        observations[name] = trace_summary(samples)
    chosen = max(observations, key=lambda name: (
        observations[name]["lowest_capped_box_edge"] or -1,
        (observations[name]["first_cap_loss"] or {"frame": END+1})["frame"],
        name))
    selected = OUT / "short/candidates" / f"{chosen}.fm2"
    pinned = compare_pin(selected, data[chosen]) if play else None
    if not play:
        folder = next(f for f in (OUT / "fceux-minimal", OUT / "fceux-offscreen") if
                      (f / "complete.txt").is_file())
        samples, sha = carry.pin_samples(selected, folder)
        assert samples == data[chosen]
        pinned = dict(movie_sha256=carry.digest(selected), trace_sha256=sha, matching_samples=len(samples))
    controls = dict(original=dict(movie_sha256=carry.digest(SOURCE), trace_sha256=source_trace,
                                  **trace_summary(stock)),
                    warm=warm_receipt | trace_summary(warm), lift=lift_receipt | trace_summary(lift))
    return dict(bounds=route_geometry | proof, controls=controls, advances=receipt["advances"],
                native_trace_sha256=receipt["trace_sha256"], outcomes=observations,
                pinned=dict(tape=chosen, **pinned))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    print(json.dumps(run(parser.parse_args().play), indent=2))
