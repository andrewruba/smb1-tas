#!/usr/bin/env python3
"""Extract and verify the original-start 1-1 flagpole comparison."""

import csv
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E322"
sys.path.insert(0, str(ROOT / "experiments/E272-no-walk-donor-eight-three"))
from survey import clock, digest, geometry, playing, rows, signed


PUBLIC_ID = "638765172873583884"
MOVIE_HASH = "ba82e889eb37f522a9c932a7a5dd91e13d4b21c8265d83a343f5f3b12c71990e"
SOURCE_HASH = "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137"
DEFINITION = "8ada90c"
SURFACE, UNDERGROUND = (0, 0, 1, 194, 0), (0, 1, 2, 192, 0)
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
SLOT = 1


def read_trace(path, limit, expected_digest):
    assert digest(path) == expected_digest, path
    states = dict(rows(path))
    assert list(states) == list(range(1, limit + 1))
    assert all(len(ram) == 2048 for ram in states.values())
    return states


def watched(frame, ram):
    return dict(frame=frame, x=256*ram[0x6D]+ram[0x86]+ram[0x400]/256,
                y=ram[0xCE], raw_x=signed(ram[0x57]), raw_y=signed(ram[0x9F]),
                state=ram[0x1D], engine=ram[0x0E], moving=ram[0x45],
                camera=256*ram[0x71A]+ram[0x71C], collision=ram[0x490],
                size=ram[0x754], status=ram[0x756], crouch=ram[0x714], bbox=ram[0x499])


def koopa(ram):
    if not ram[0x0F+SLOT] or ram[0x16+SLOT] != 0:
        return None
    return dict(x=256*ram[0x6E+SLOT]+ram[0x87+SLOT]+ram[0x401+SLOT]/256,
                y=ram[0xCF+SLOT], state=ram[0x1E+SLOT], direction=ram[0x46+SLOT],
                raw_x=signed(ram[0x58+SLOT]), raw_y=signed(ram[0xA0+SLOT]),
                contact=ram[0x491+SLOT] & 1, timer=ram[0x796+SLOT])


def timing(states):
    active = {frame: ram for frame, ram in states.items() if playing(ram) and geometry(ram) == SURFACE}
    start = next(frame for frame, ram in active.items() if ram[0x0E] == 8 and states[frame-1][0x0E] == 7)
    grab = next(frame for frame, ram in active.items()
                if ram[0x1D] == 3 and ram[0x0E] in (4, 5) and ram[0x70F] and not states[frame-1][0x70F])
    castle = next(frame for frame in active if frame > grab and active[frame][0x746] == 2)
    ending_timer = next(frame for frame, ram in active.items() if frame > castle and ram[0x746] == 4
                        and states[frame-1][0x746] == 3 and ram[0x16] == 0x31 and ram[0x796] == 6)
    section = next(frame for frame, ram in states.items() if frame > ending_timer and playing(ram)
                   and geometry(ram) == UNDERGROUND and ram[0x0E] == 8 and states[frame-1][0x0E] == 7)
    assert active[castle][0x490] & 1 == 0
    return dict(playable_1_1=start, flag=grab, flag_y=active[grab][0x70F],
                clock=clock(active[grab]), castle_task_2=castle, grab_to_task_2=castle-grab,
                fireworks=active[castle][0x6D7], six_tick_timer=ending_timer,
                playable_1_2=section, elapsed=section-start)


def previous(name, movie_hash):
    archive = LOCAL / "E060" / name
    receipt_path = archive / "run.json"
    receipt = json.loads(receipt_path.read_text())
    assert receipt["status"] == "complete" and receipt["original_start"]
    assert receipt["movie_sha256"] == digest(archive / "movie.fm2") == movie_hash
    trace = archive / "trace.csv"
    states = read_trace(trace, receipt["end_counter"], receipt["outputs_sha256"][trace.name])
    return dict(receipt_sha256=digest(receipt_path), movie_sha256=movie_hash,
                trace_sha256=digest(trace), timing=timing(states))


def mechanism(states, hooks_path):
    births_and_contacts = (1300, 1904, 1905, 2230, 2231, 5732, 5733)
    assert koopa(states[1299]) is None
    assert all(koopa(states[f]) is not None for f in range(1300, 5738))
    assert [(koopa(states[f])["x"], koopa(states[f])["y"]) for f in births_and_contacts] == [
        (1712.5, 184), (1410.5, 194), (1410.5, 194), (1410.5, 194), (1410.5, 194), (3161, 194), (3161, 194)]
    for frame in range(2231, 5733):
        enemy = koopa(states[frame])
        assert (enemy["x"], enemy["y"], enemy["state"], enemy["raw_x"]) == (1410.5 + (frame-2231)*0.5, 194, 0, 8)
    for frame in (1905, 5733):
        enemy = koopa(states[frame])
        assert (enemy["state"], enemy["contact"], enemy["timer"], signed(states[frame][0x9F])) == (4, 1, 16, -4)

    approach = [watched(f, states[f]) for f in range(5730, 5738)]
    assert all((sample["size"], sample["status"], sample["crouch"]) == (0, 2, 0) for sample in approach)
    assert [(s["x"], s["y"], s["collision"]) for s in approach[3:]] == [
        (3159, 173, 253), (3158.125, 169, 254), (3161.0625, 166, 255), (3162.0625, 166, 253), (3161.125, 166, 254)]
    assert states[5735][0xD4] == states[5737][0xD4] == 48

    selected = {5731: ("foot_check", "impede"), 5732: ("impede",),
                5733: ("impede", "flag_slide"), 5734: ("side_check", "impede"),
                5735: ("flag_contact", "flag_finish"), 5736: ("impede",), 5737: ("impede", "timer_fireworks")}
    hooks = []
    with hooks_path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            frame, site = int(row["frame"]), row["site"]
            if site in selected.get(frame, ()):
                hooks.append(dict(frame=frame, site=site, a=int(row["cpu_a"]),
                                  x=256*int(row["x_page"])+int(row["x"])+int(row["x_sub"])/256,
                                  y=int(row["y"]), raw_y=signed(int(row["y_speed"])),
                                  moving=int(row["moving"]), counter=int(row["s0"])))
    assert [(h["frame"], h["site"]) for h in hooks] == [(f, site) for f, names in selected.items() for site in names]
    assert hooks[0]["a"] == hooks[5]["a"] == 0x61
    shaft = hooks[7]
    assert (shaft["site"], shaft["a"], shaft["x"], shaft["y"], shaft["raw_y"]) == ("flag_contact", 0x25, 3158.0625, 166, -3)

    prior = [ram for f, ram in states.items() if 196 <= f < 5735]
    assert all(playing(ram) and geometry(ram) == SURFACE for ram in prior)
    low_floor = sum(ram[0x1D] == 0 and ram[0xB5] == 1 and ram[0xCE] >= 192 for ram in prior)
    assert low_floor == 0
    return dict(koopa_slot=SLOT, koopa_id=0, revival_to_restomp=5733-2231,
                rightward_motion_updates=5732-2231, surface_only_through_flag=True,
                grounded_at_or_below_y192=low_floor,
                checkpoints=[dict(player=watched(f, states[f]), koopa=koopa(states[f])) for f in births_and_contacts],
                final_approach=approach, instruction_hooks=hooks)


def report():
    raw = ROOT / f"local/reference/flamexx-{PUBLIC_ID}.download"
    movie = OUT / "flamexx.fm2"
    assert digest(raw) == digest(movie) == MOVIE_HASH
    fm2 = movie.read_bytes().splitlines()
    input_rows = [line.split(b"|") for line in fm2 if line.startswith(b"|")]
    assert len(input_rows) == 13249 and all(row[1] == b"0" and row[3:] == [b"", b"", b""] for row in input_rows)
    assert [i for i, row in enumerate(input_rows, 1) if row[2][4:5] == b"T"] == [35]
    folder = OUT / "fceux-001"
    receipt_path = folder / "validation.json"
    receipt = json.loads(receipt_path.read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert (receipt["status"], receipt["start_frame"], receipt["end_frame"]) == ("complete", 1, 8000)
    assert receipt["hashes"]["movie"] == MOVIE_HASH
    assert receipt["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert receipt["hashes"]["worker"] == digest(ROOT / "experiments/E028-transition-discovery/replay.lua")
    assert receipt["hashes"]["driver"] == digest(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py")
    assert digest(SOURCE) == SOURCE_HASH
    states = read_trace(folder / "trace.csv", 8000, receipt["trace_sha256"])
    base = previous("r000-001", runtime["baseline"]["movie_sha256"])
    other = previous("control197-001", "923d6a5d9725d4c349cd8ecd624aac791e8bfab33c09a9a7810694ad904b38a9")
    observed = timing(states)
    assert [result["playable_1_2"] for result in (base["timing"], other["timing"], observed)] == [2486, 5319, 6617]
    hooks = folder / "hooks.csv"
    return dict(definition_commit=DEFINITION, public_id=PUBLIC_ID, author="flamexx",
                input_rows=len(input_rows), from_power_on=True, unchanged_inputs=True,
                source_sha256=SOURCE_HASH, launch_hashes=receipt["hashes"], receipt_sha256=digest(receipt_path),
                trace_sha256=receipt["trace_sha256"], hooks_sha256=digest(hooks), observed_through=8000,
                r000=base, e060=other, flamexx=observed, geometry=mechanism(states, hooks))


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
