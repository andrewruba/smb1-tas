#!/usr/bin/env python3
"""Read the full pinned playback of the existing no-castle-walk donor."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby
import json
from math import ceil
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
PRIOR = LOCAL / "E060/control197-001"
DEFAULT = LOCAL / "E272/donor-001"
MOVIE = PRIOR / "movie.fm2"
MOVIE_HASH = "923d6a5d9725d4c349cd8ecd624aac791e8bfab33c09a9a7810694ad904b38a9"
PLAY_GEOMETRY = (7, 2, 1, 33, 8)
NEXT_GEOMETRY = (7, 3, 3, 101, 8)
FIRST, LAST, PRIOR_LAST = 196, 29500, 6000
R000 = LOCAL / "E025/fresh-r000-001"
R000_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield int(row["frame"]), bytes.fromhex(row["ram_hex"])


def signed(value):
    return (value + 128) % 256 - 128


def geometry(ram):
    return tuple(ram[i] for i in (0x75F, 0x75C, 0x74E, 0x750, 0x751))


def playing(ram):
    return (ram[0x770], ram[0x772]) == (1, 3)


def clock(ram):
    return int("".join(map(str, ram[0x7F8:0x7FB])))


def enemies(ram):
    return [dict(slot=i, id=ram[0x16 + i], flag=ram[0x0F + i], state=ram[0x1E + i],
                 x=ram[0x6E + i] * 256 + ram[0x87 + i], y=ram[0xCF + i], high=ram[0xB6 + i],
                 speed=signed(ram[0x58 + i]), y_speed=signed(ram[0xA0 + i]),
                 contact=ram[0x491 + i] & 1)
            for i in range(6) if ram[0x0F + i]]


def state(frame, ram, inventory=False):
    world, level, area_type, pointer, page = geometry(ram)
    row = dict(frame=frame, world=world + 1, level=level + 1, area_type=area_type,
               pointer=pointer, entrance_page=page, mode=ram[0x770], mode_task=ram[0x772],
               engine=ram[0x0E], player_state=ram[0x1D], x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256,
               y=ram[0xCE], y_high=ram[0xB5], speed=signed(ram[0x57]), y_speed=signed(ram[0x9F]),
               facing=ram[0x33], moving=ram[0x45], cache=ram[0x700], side_bits=ram[0x490],
               saved_pad=ram[0x6FC], flag_collision_y=ram[0x70F], star_task=ram[0x746],
               clock=clock(ram), fireworks=ram[0x6D7])
    if inventory:
        row["enemies"] = enemies(ram)
    return row


def intervals(frames):
    for _, group in groupby(enumerate(frames), key=lambda item: item[1] - item[0]):
        group = [frame for _, frame in group]
        yield group[0], group[-1]


def reference_prefix():
    receipt = json.loads((PRIOR / "run.json").read_text())
    assert receipt["status"] == "complete" and receipt["movie_sha256"] == MOVIE_HASH
    old = PRIOR / "trace.csv"
    assert receipt["outputs_sha256"][old.name] == digest(old)
    return old


def baseline():
    trace = R000 / "trace.csv"
    report = json.loads((R000 / "validation.json").read_text())
    assert report["status"] == "complete" and report["hashes"]["movie"] == R000_HASH
    assert report["output_sha256"][trace.name] == digest(trace)
    start, following = None, None
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            area = tuple(int(row[k]) for k in ("world", "level", "area_type", "area_pointer", "entrance"))
            if (row["mode"], row["task"], row["engine"]) != ("1", "3", "8"):
                continue
            if start is None and area == PLAY_GEOMETRY:
                x = 256 * int(row["x_page"]) + int(row["x"]) + int(row["x_sub"]) / 256
                start = int(row["frame"]), x
            if following is None and area == NEXT_GEOMETRY:
                following = int(row["frame"])
                break
    assert start == (13122, 40) and following == 15223
    return dict(first=start[0], start_x=start[1], next_playable=following, trace_sha256=digest(trace))


def billboard(ram, slot):
    return next((enemy for enemy in enemies(ram) if enemy["slot"] == slot), None)


def bill_ending(frames, flag_frame, base):
    hits = []
    for f in range(flag_frame - 30, flag_frame):
        before, after = frames[f - 1], frames[f]
        if signed(before[0x9F]) < 0 or signed(after[0x9F]) != -3:
            continue
        for slot in range(3):
            old, new = billboard(before, slot), billboard(after, slot)
            if (old and old["id"] == 0x33 and old["state"] == 1 and new and new["id"] == 0x33
                    and new["state"] == 32 and new["contact"]):
                hits.append((f, slot))
    if not hits:
        return None
    stomp, slot = hits[-1]
    origin = stomp
    while billboard(frames[origin - 1], slot) and frames[origin - 1][0x16 + slot] == 0x33:
        origin -= 1
    source = billboard(frames[origin], slot)
    right = billboard(frames[origin + 1], slot)
    at_stomp = billboard(frames[stomp], slot)
    assert source["state"] == 0 and right["state"] == 1 and right["speed"] == 24
    for f in range(origin + 1, stomp):
        target = billboard(frames[f], slot)
        assert (target["id"], target["speed"], target["state"], target["y"]) == (0x33, 24, 1, source["y"])
    cannons = [dict(slot=i, x=frames[origin][0x46B + i] * 256 + frames[origin][0x471 + i],
                    y=frames[origin][0x477 + i]) for i in range(6) if frames[origin][0x46B + i]]
    aligned = [entry for entry in cannons if entry["x"] == source["x"] and entry["y"] - 8 == source["y"]]
    assert len(aligned) == 1 and source["x"] == max(entry["x"] for entry in cannons)
    assert at_stomp["x"] - source["x"] == (stomp - origin) * 1.5
    # Grant immediate capped Mario speed and a 40-pixel clearance. The
    # measured controller films use the ordinary rightward cannon condition.
    earliest_shot = base["first"] + ceil((source["x"] + 40 - base["start_x"]) / 2.5)
    earliest_stomp = earliest_shot + ceil((at_stomp["x"] - source["x"]) / 1.5)
    return dict(cannons=cannons, selected_cannon=aligned[0], assigned=origin,
                accepted_rightward=origin + 1, flight_and_contact_updates=stomp - origin,
                stomp=state(stomp, frames[stomp], inventory=True),
                final_approach=[state(f, frames[f]) for f in range(stomp - 1, flag_frame + 2)],
                optimistic_r000_shot=earliest_shot, optimistic_r000_stomp=earliest_stomp,
                latest_e268_grab=14658, late_by_at_least=earliest_stomp - 14658,
                scope="Same rightward Bill and stomp position with ordinary player and projectile speed")


def result(folder):
    report = json.loads((folder / "validation.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(MOVIE) == MOVIE_HASH
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert (report["start_frame"], report["end_frame"]) == (FIRST, LAST)
    prefix_path = reference_prefix()
    prefix = dict(rows(prefix_path))
    segments, deaths, active_83, following = [], [], {}, None
    prefix_matched = 0
    visit = last = None
    for frame, ram in rows(trace):
        assert len(ram) == 2048
        if frame <= PRIOR_LAST:
            assert ram == prefix[frame], frame
            prefix_matched += 1
        if playing(ram) and ram[0x0E] == 8:
            area = geometry(ram)
            if area != visit or last is not None and last[0x0E] in (6, 11):
                segments.append(state(frame, ram))
            visit = area
            if area == NEXT_GEOMETRY and following is None:
                following = state(frame, ram)
        if frame > PRIOR_LAST and last is not None and ram[0x0E] == 11 and last[0x0E] != 11:
            deaths.append(state(frame, ram, inventory=True))
        if playing(ram) and geometry(ram) == PLAY_GEOMETRY:
            active_83[frame] = ram
        last = ram
    assert prefix_matched == PRIOR_LAST - FIRST + 1
    data = dict(source="https://tasvideos.org/10643S", movie_sha256=MOVIE_HASH,
                archived_prefix_trace_sha256=digest(prefix_path), trace_sha256=report["trace_sha256"],
                matched_archived_full_ram_frames=prefix_matched, stages=segments,
                deaths_after_archived_prefix=deaths, last_state=state(LAST, last), world_8_3=None)
    if not active_83:
        return data

    first = next(f for f, r in active_83.items() if r[0x0E] == 8)
    cave = [f for f, r in active_83.items()
            if f >= first and (r[0x0E], r[0x1D], r[0xB5], r[0xCE]) == (8, 0, 1, 192)]
    flags = []
    for f, r in active_83.items():
        prior = active_83.get(f - 1)
        if prior and prior[0x0E] == 8 and r[0x0E] in (4, 5) and r[0x1D] == 3:
            rows_near = [state(q, active_83[q], inventory=True) for q in range(f - 2, f + 2)]
            flags.append(dict(attachment=state(f, r), samples=rows_near))
    star2 = next((f for f, r in active_83.items() if r[0x746] == 2), None)
    intervals_192 = [dict(first=state(a, active_83[a], inventory=True), last=state(b, active_83[b]))
                     for a, b in intervals(cave)]
    first_cave = cave[0] if cave else None
    approach = []
    for f, r in active_83.items():
        prior = active_83.get(f - 1)
        if (prior and first_cave and first_cave - 140 <= f <= first_cave and r[0x0E] == 8
                and prior[0x1D] != 0 and r[0xB5] == 1 and r[0xCE] >= 176
                and signed(prior[0x9F]) >= 0 > signed(r[0x9F])):
            approach.append(dict(before=state(f - 1, prior, inventory=True), after=state(f, r, inventory=True)))
    base = baseline()
    baseline_elapsed = base["next_playable"] - base["first"]
    data["world_8_3"] = dict(first=state(first, active_83[first]), flags=flags,
                            first_task2=state(star2, active_83[star2]) if star2 else None,
                            underfloor_intervals=intervals_192, observed_vertical_reversals=approach,
                            next_playable=following, r000_elapsed=baseline_elapsed,
                            donor_elapsed=following["frame"] - first if following else None,
                            baseline=base,
                            bill_ending=bill_ending(active_83, flags[-1]["attachment"]["frame"], base) if flags else None)
    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", type=Path, default=DEFAULT)
    args = parser.parse_args()
    print(json.dumps(result(args.replay), indent=2))


if __name__ == "__main__":
    main()
