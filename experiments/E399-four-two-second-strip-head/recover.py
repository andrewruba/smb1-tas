#!/usr/bin/env python3
"""Score the observed second-strip head contacts and their possible holds."""

from collections import Counter, defaultdict
from functools import cache
import json

from head import FIRST, LAST, LAST_RESET, OUT, ROOT, STRIP, TICKS, controls_and_tiles, geo, ram_tile, restart, setup


SCOUT = OUT / "scout-001"
WITNESSES = ("j6930-h4-p0-none", "j6931-h8-p0-none")
MAX_MOVES, MAX_WIDTH = 8_000_000, 150_000
GOAL_X, GOAL_GAP = restart.PACE_GATE, restart.CAMERA_GATE


def live(ram):
    return all(ram[int(key, 16)] == value for key, value in geo.ROOM.items())


def state(ram):
    x = (ram[0x6D] * 256 + ram[0x86]) * TICKS + (ram[0x400] >> 4)
    moving = {1: 1, 2: -1}[ram[0x45]]
    return (x, geo.gravity.signed(ram[0x57]), moving, 256 * ram[0x71A] + ram[0x71C], ram[0x785])


def summary(ram):
    x, raw, moving, camera, timer = state(ram)
    return dict(x=x / TICKS, raw=raw, moving=moving, camera=camera, gap=x // TICKS - camera,
                timer=timer, vertical=geo.ram_vertical(ram))


def observe():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    receipt = json.loads((SCOUT / "run.json").read_text())
    trace = SCOUT / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["movie"] == geo.digest(geo.MOVIE) == geo.MOVIE_SHA
    assert geo.digest(trace) == receipt["outputs_sha256"]["trace.csv"]
    heads, observed, terminal, roots, counts = {}, defaultdict(dict), {}, {}, Counter()
    for row in geo.rows(trace):
        episode, date = row["episode_id"], int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if episode in (*WITNESSES, "baseline"):
            observed[episode][date] = ram
        if date == FIRST:
            stops, contact = [], None
            previous = ram
            continue
        if live(ram) and ram[0x785] == 16:
            stops.append(date)
        if live(ram) and ram[0x784] == 16 and previous[0x784] != 16:
            for column in range(864, 897, 16):
                if ram_tile(previous, column, 144) in STRIP and ram_tile(ram, column, 144) == 0x23:
                    assert contact is None and ram[0x9F] == 0 and date <= LAST_RESET
                    contact = date, ram
                    heads[episode] = dict(frame=date, column=column, earlier_stops=[f for f in stops if f < date],
                                          before=summary(previous), after=summary(ram))
                    roots.setdefault((date, state(ram), geo.ram_vertical(ram)), episode)
                    counts["head_with_side_reset"] += date in stops
                    break
        if date == LAST and live(ram) and ram[0x57] == 40:
            terminal[episode] = summary(ram)
        previous = ram
    best = max(((pose["gap"], pose["x"], episode) for episode, pose in terminal.items() if episode in heads))
    assert not any(pose["gap"] >= 132 and pose["x"] * TICKS >= GOAL_X for pose in terminal.values())
    return receipt, observed, roots, heads, dict(**counts, observed_heads=len(heads), distinct_heads=len(roots),
                                               best_head_running_bridge=dict(episode=best[2], pose=terminal[best[2]]))


def pin_receipts(receipt, observations):
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    results = {}
    for name in WITNESSES:
        folder = OUT / f"replay-{name}"
        path = folder / "trace.csv"
        proof = json.loads((folder / "validation.json").read_text())
        assert proof["status"] == "complete" and geo.digest(path) == proof["trace_sha256"]
        assert proof["hashes"]["movie"] == receipt["candidate_sha256"][f"{name}.fm2"]
        assert proof["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        assert proof["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        pinned = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in geo.rows(path)}
        assert list(pinned) == list(range(FIRST, LAST + 1)) and observations[name] == pinned
        results[name] = dict(movie_sha256=proof["hashes"]["movie"], trace_sha256=proof["trace_sha256"],
                             matching_full_ram_rows=len(pinned))
    return results


def validate_post_head(witnesses, heads):
    counts = {}
    for name in WITNESSES:
        date = heads[name]["frame"]
        vertical = geo.ram_vertical(witnesses[name][date])
        updates = 0
        while vertical[0] < 176:
            date += 1
            vertical = geo.gravity.fall(vertical, False)
            actual = geo.ram_vertical(witnesses[name][date])
            if vertical[0] >= 176:
                assert actual[:3] == (176, 0, 0) and actual[-1] == 0
            else:
                assert vertical == actual
            updates += 1
        counts[name] = updates
    return counts


def rank(row):
    offset, x, speed, *_ = row
    if speed < 40:
        return -1_000_000, offset, x
    return min(offset - GOAL_GAP, x - GOAL_X), offset, x


def screen(roots, tiles):
    assert all(tiles[x, y] == 0 for x in range(832, 945, 16) for y in (160, 176, 192))
    assert all(tiles[x, 208] == 0x54 for x in range(832, 897, 16))
    assert (setup.START_X + 40 * (LAST_RESET - FIRST)) // TICKS + 3 < 912
    first_fresh_reset = min(age for cls in (25, 16, 0) for hold in range(1, 36)
                            for age, v in enumerate(setup.arcade(cls, hold), 1) if v[0] <= 135)
    counts = Counter()

    def solid(x, y):
        return tiles[x & ~15, y & ~15] != 0

    @cache
    def advance(path):
        date, (x, raw, moving, camera, timer), vertical = path
        if vertical[0] >= 136 or date == LAST_RESET:
            offset, onward = restart.project(x, camera, raw, timer, date)
            attainable_speed = min(40, max(0, raw) + (255 + 456 * (LAST - date)) // 256)
            return (offset, onward, attainable_speed, date, x, raw, camera, timer)
        results = []
        v = geo.gravity.fall(vertical, False)
        y = v[0]
        assert v[1] >= 0 and y >= 126
        for speed in range(max(-40, raw - 2), min(40, raw + 2) + 1):
            if counts["moves"] == MAX_MOVES:
                raise restart.LimitReached("movement cap")
            counts["moves"] += 1
            after_x = x + speed
            relative = x // TICKS - camera
            scroll = after_x // TICKS - x // TICKS
            hold, after_cam = max(0, timer - 1), camera
            if hold == 0 and scroll > 0 and relative >= 80:
                after_cam += scroll if relative >= 112 else max(1, scroll - 1)
            path_moving = (1 if speed > 0 else -1) if speed else moving
            px = after_x // TICKS
            assert 832 <= px <= 909
            if y <= 127 and (solid(px + 3, y + 32) or solid(px + 12, y + 32)):
                response = path_moving
            elif solid(px + 2, y + 24):
                response = -1
            elif solid(px + 13, y + 24):
                response = 1
            else:
                response = 0
            if response and response * speed >= 0:
                after_x -= response * TICKS
                speed, hold = 0, 16
                counts["future_east" if response == -1 else "future_west"] += 1
            results.append(advance((date + 1, (after_x, speed, path_moving, after_cam, hold), v)))
        return max(results, key=rank)

    by_date, leaders, landing = Counter(), [], []
    for path, episode in roots.items():
        date, _, vertical = path
        grounded = date
        v = vertical
        while v[0] < 176:
            v = geo.gravity.fall(v, False)
            grounded += 1
            counts["scalar_vertical"] += 1
            assert counts["scalar_vertical"] <= 250_000
        assert v[0] <= 180 and grounded + first_fresh_reset > LAST_RESET
        landing.append(grounded)
        row = advance(path)
        by_date[date] += 1
        leaders.append((row, episode, date))
    assert advance.cache_info().currsize <= MAX_WIDTH
    best, source, date = max(leaders, key=lambda entry: rank(entry[0]))
    checks = dict(counts, cache_states=advance.cache_info().currsize, first_new_jump_contact=min(landing) + first_fresh_reset,
                  candidates=sum(rank(obj[0])[0] >= 0 for obj in leaders), checked_by_head_date=by_date)
    offset, x, raw, terminal, at, speed, camera, timer = best
    return dict(checks=checks, best=dict(episode=source, head_frame=date, first_open_frame=terminal, x=at / TICKS,
                                        speed=speed, camera=camera, timer=timer, max_gap=offset / TICKS,
                                        max_bridge_x=x / TICKS, max_bridge_raw=raw))


def main():
    controls, tiles = controls_and_tiles()
    receipt, observed, roots, heads, native = observe()
    pinned = pin_receipts(receipt, observed)
    vertical = validate_post_head(observed, heads)
    retained = {name: dict(heads[name], **pinned[name], matched_vertical_updates=vertical[name]) for name in WITNESSES}
    geometric_path = OUT / "geometry.json"
    geometric = json.loads(geometric_path.read_text())
    assert geometric["controls"] == json.loads(json.dumps(controls))
    report = dict(controls=controls, geometry=geometric["geometry"], scout=receipt["counters"],
                  trace_sha256=receipt["outputs_sha256"]["trace.csv"], native=native,
                  witnesses=retained, recovery=screen(roots, tiles))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
