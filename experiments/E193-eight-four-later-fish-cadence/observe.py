#!/usr/bin/env python3
"""Check a short flying-fish timer in the original NES fish room."""

import argparse
import csv
from hashlib import file_digest, sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "local/experiments/E193"
SCOUT = ROOT / "local/experiments/E105/scout-001"
ACTOR_TRACE = ROOT / "local/experiments/E025/fresh-r000-001/trace.csv"
RNG_TRACE = ROOT / "local/experiments/E105/approach-001/trace.csv"
PARENT_ID = "both-16427-h4-p4"
PARENT = SCOUT / f"candidates/{PARENT_ID}.fm2"
BRANCH, ATTEMPT, END = 16473, 16489, 16527
TIMER_TABLE = (16, 96, 32, 72)
PINS = {
    PARENT: "3e5f187c5edd6d9241c711b305a60c77ed7cfb9b07eda6cb7348693a6ce4f7cf",
    SCOUT / "run.json": "f0858180808480f5ae811b9f2c6ad5063e88a13c07bcb92454bed9464b875c79",
    SCOUT / "trace.csv": "a99db23fe899f58088f884a12f3cf2fbbdb8c131a8636d102c52b9759463e0cd",
    ACTOR_TRACE: "558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c",
    RNG_TRACE: "be5430d4fc01f27e376bc7a909ea84d4c280ab4852924ee811eef41e4efc7a6b",
    ROOT / "external/smb1-disassembly/src/prg.asm":
        "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137",
    ROOT / "experiments/E105-eight-four-nearer-fish/verify.py":
        "a1905eba4bbc852a62ca13b54aa6c2bf7ed57cbcad0d62a8af21867264066945",
    ROOT / "experiments/E028-transition-discovery/replay.lua":
        "15994dbe8f71ec2d37d5b63555b983bf54e8e9759a4425f300b8a75b62fe385d",
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def saved_rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def x(ram, slot=None):
    offset = 0 if slot is None else slot + 1
    return 256 * ram[0x6D + offset] + ram[0x86 + offset] + ram[0x400 + offset] / 256


def signed(value):
    return value if value < 128 else value - 256


def camera(ram):
    return ram[0x71A] * 256 + ram[0x71C]


def fish_birth(ram, slot):
    return (ram[0x0F + slot], ram[0x16 + slot], ram[0xCF + slot], ram[0xA0 + slot]) == (1, 20, 248, 251)


def plant_left_edge(cam):
    page, low = divmod(cam, 256)
    plus = low + 56 + 1  # The successful Piranha ID comparison leaves carry set.
    low = (plus & 255) - 72 - int(plus < 256)
    return 256 * page + low  # The ADC carry affects the next SBC but never increments the page.


def state(frame, ram):
    return dict(frame=frame, engine=ram[0x0E], x=x(ram), y=ram[0xCE], speed=signed(ram[0x57]),
                camera=camera(ram), timer=ram[0x78F], parser_task=ram[0x071F],
                slots=[dict(slot=slot, active=ram[0x0F + slot], actor=ram[0x16 + slot],
                            state=ram[0x1E + slot], x=x(ram, slot), y=ram[0xCF + slot],
                            speed=signed(ram[0x58 + slot]), y_speed=signed(ram[0xA0 + slot]))
                       for slot in range(6)])


def observations():
    for source, expected in PINS.items():
        assert digest(source) == expected, source
    manifest = json.loads((SCOUT / "run.json").read_text())
    assert manifest["status"] == "complete" and digest(PARENT) == manifest["candidate_sha256"][PARENT.name]
    short = {}
    for row in saved_rows(SCOUT / "trace.csv"):
        if int(row["frame"]) == BRANCH:
            ram = bytes.fromhex(row["ram_hex"])
            if fish_birth(ram, 3) and ram[0x78F] == 16:
                short[row["episode_id"]] = ram
    selected = short[PARENT_ID]
    assert len(short) == 9 and x(selected) == max(map(x, short.values())) == 3351.4375
    assert (selected[0x57], selected[0x1D], selected[0xCE], camera(selected)) == (40, 0, 128, 3239)
    assert list(selected[0x0F:0x15]) == [1, 1, 1, 1, 0, 0]
    assert list(selected[0x16:0x1A]) == [20, 13, 13, 20]
    actor_rows = {int(row["frame"]): row for row in saved_rows(ACTOR_TRACE)
                  if 16490 <= int(row["frame"]) <= 16497}
    prior, after = actor_rows[16496], actor_rows[16497]
    assert (int(prior["enemy_flag1"]), int(after["enemy_flag1"])) == (1, 0)
    assert int(after["camera_page"]) * 256 + int(after["camera_x"]) == 3328
    first_erase = next(cam for cam in range(camera(selected), 3340) if plant_left_edge(cam) > x(selected, 1))
    maximum_camera = int(x(selected) + 2.5 * (ATTEMPT - BRANCH) + 1) - 80
    assert (first_erase, maximum_camera) == (3328, 3312)

    reference = next(bytes.fromhex(row["ram_hex"]) for row in saved_rows(RNG_TRACE)
                     if row["episode_id"] == "baseline" and int(row["frame"]) == ATTEMPT)
    fourth_timer = TIMER_TABLE[reference[0x07AC] & 3]
    assert fourth_timer == 96
    return selected, dict(measured_short_cadence=len(short), branch=state(BRANCH, selected),
                          first_timer_zero_update=ATTEMPT, generous_camera_by_attempt=maximum_camera,
                          earliest_camera_to_erase_left_plant=first_erase,
                          reference_plant_erasure_frame=16497, rejected_slot_4_reload_if_attempted=fourth_timer)


def movie_bytes():
    raw = PARENT.read_bytes()
    assert raw.startswith(b"version 3") and b"\nsavestate " not in raw
    frame, replay = 0, []
    for line in raw.splitlines(keepends=True):
        if line.startswith(b"|"):
            frame += 1
            if BRANCH < frame <= END:
                parts = line.split(b"|")
                parts[2] = b"R.....BA" if frame <= 16496 else b"R.....B."
                line = b"|".join(parts)
        replay.append(line)
    assert frame >= END
    return b"".join(replay)


def collect(selected, predicted, movie):
    out = OUT / "fceux-cadence-001"
    validation = json.loads((out / "validation.json").read_text())
    trace = out / "trace.csv"
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(trace)
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["movie"] == sha256(movie).hexdigest()
    assert (HERE / "candidates/cadence.fm2").read_bytes() == movie
    rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in saved_rows(trace)}
    assert list(rows) == list(range(BRANCH, END + 1)) and rows[BRANCH] == selected
    births, reloads = [], []
    for frame in range(BRANCH + 1, END + 1):
        before, after = rows[frame - 1], rows[frame]
        births.extend(dict(frame=frame, slot=slot, x=x(after, slot), y=after[0xCF + slot])
                      for slot in range(6) if fish_birth(after, slot) and not fish_birth(before, slot))
        if after[0x78F] > before[0x78F]:
            reloads.append(dict(previous=state(frame - 1, before), after=state(frame, after),
                                slot4_rng=after[0x07AC] & 3))
    assert not births and len(reloads) == 1
    reload = reloads[0]
    assert (reload["after"]["frame"], reload["previous"]["timer"], reload["after"]["timer"]) == (
        ATTEMPT, 1, predicted["rejected_slot_4_reload_if_attempted"])
    for reading in (reload["previous"], reload["after"]):
        assert [actor["active"] for actor in reading["slots"]] == [1, 1, 1, 1, 0, 0]
    first_plant_absence = next(frame for frame, ram in rows.items() if not ram[0x10])
    assert (first_plant_absence, camera(rows[first_plant_absence]), rows[first_plant_absence][0x78F]) == (
        16509, 3329, 76)
    return dict(input_sha256={str(path.relative_to(ROOT)): sha for path, sha in PINS.items()},
                prediction=predicted, confirmation=dict(movie_sha256=sha256(movie).hexdigest(),
                    fceux_trace_sha256=digest(trace), frames=len(rows), matches_native_branch=True,
                    fresh_fish=births, timer_reloads=reloads,
                    first_left_plant_absent=state(first_plant_absence, rows[first_plant_absence]),
                    end=state(END, rows[END])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "prepare", "catalog"))
    args = parser.parse_args()
    selected, predicted = observations()
    movie = movie_bytes()
    if args.stage == "check":
        print(json.dumps(dict(prediction=predicted, movie_sha256=sha256(movie).hexdigest()), indent=2))
    elif args.stage == "prepare":
        OUT.mkdir(parents=True, exist_ok=True)
        with (OUT / "cadence.fm2").open("xb") as stream:
            stream.write(movie)
    else:
        print(json.dumps(collect(selected, predicted, movie), indent=2))


if __name__ == "__main__":
    main()
