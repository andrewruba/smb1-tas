#!/usr/bin/env python3
"""Bound the running pace after an expired second-strip camera hold."""

from collections import defaultdict
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
RESTART = EXPERIMENTS / "E382-four-two-second-strip-restart"
sys.path.insert(0, str(RESTART))
import restart


FIRST, BRIDGE = 6921, 6982
START, GATE = 810 * 16 + 9, 911 * 16 + 10
CAP, PIXEL, MAX_FRICTION = 40, 16, 456
MAX_UPDATES, GAP = BRIDGE - FIRST, 16
SOURCE = restart.ROOT / "external/smb1-disassembly/src/prg.asm"
ARCHIVES = (
    "E130/fceux-fast-descent-001",
    "E130/fceux-earlier-thin-strip-001",
    "E154/fceux-inward-001",
    "E346/fceux-west-stop-001",
)


def observe_controls():
    pins, tiles = restart.controls_and_terrain()
    geom = restart.approach.geometry
    first = restart.read_json(RESTART / "evidence-first.json")
    final = restart.read_json(RESTART / "evidence-final-four.json")
    assert first["screen"]["completed"] + len(final["profiles"]) == 693
    assert final["first_receipt_sha256"] == geom.digest(RESTART / "evidence-first.json")
    assert final["prg_sha256"] == geom.digest(SOURCE)
    assert {tiles[x, 144] for x in (864, 880, 896)} == {0xC0, 0xC1}

    actors = defaultdict(set)
    samples = 0
    for archive in ARCHIVES:
        trace = restart.LOCAL / archive / "trace.csv"
        rows = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in geom.rows(trace)
                if FIRST <= int(r["frame"]) <= BRIDGE}
        if archive == ARCHIVES[0]:
            root = geom.observed(rows[FIRST])
            assert (root["x"], root["speed"], root["camera"], root["y"]) == (START / PIXEL, CAP, 698, 176)
        if archive == ARCHIVES[-1]:
            before, after = (geom.observed(rows[f]) for f in (6937, 6938))
            correction = round(PIXEL * (after["x"] - before["x"])) - CAP
            assert before["speed"] == CAP and (correction, rows[6938][0x490]) == (-PIXEL, 254)
            for frame in range(6938, 6955):
                assert rows[frame][0x785] == 6954 - frame, frame
            assert geom.observed(rows[6953])["camera"] == 740
            assert geom.observed(rows[6954])["camera"] == 741
        for ram in rows.values():
            samples += 1
            assert (ram[0x0E], ram[0x03A1], ram[0x0747]) == (8, 0, 0)
            camera = 256 * ram[0x071A] + ram[0x071C]
            for i in range(6):
                if not ram[0x0F + i]:
                    continue
                identity = ram[0x16 + i]
                x = 256 * ram[0x6E + i] + ram[0x87 + i]
                left, _, right, _ = ram[0x04B0 + 4 * i:0x04B4 + 4 * i]
                actors[identity].add(x)
                assert identity in (6, 0x27)
                if identity == 6:
                    assert x <= 739
                    assert (left, right) == (255, 255) or camera + right < 832
                else:
                    assert x == 940 and camera + left == x
    return dict(trace_pins=pins, observed_updates=samples,
                actors={f"{i:02x}": [min(xs), max(xs)] for i, xs in sorted(actors.items())},
                west_stop=dict(frame=6938, raw=0, correction=-1, timer=16,
                               last_held_frame=6953, first_unlocked_frame=6954, unlocked_scroll=1),
                prg_sha256=geom.digest(SOURCE))


def raw_speed(force, elapsed):
    return min(CAP, (force + MAX_FRICTION * elapsed) // 256)


def advance(force, updates):
    return sum(raw_speed(force, elapsed) for elapsed in range(1, updates + 1))


def loss_bound():
    terminal_x = START + MAX_UPDATES * CAP
    available = terminal_x - GATE
    assert available == 823
    phase_checks = 0
    for updates in (1, 15, 16, 17, 18, 21, 22, 23):
        best = advance(255, updates)
        for phase in range(256):
            assert advance(phase, updates) <= best
            phase_checks += 1
    assert phase_checks == 2048
    free = [advance(255, n) for n in range(MAX_UPDATES + 1)]
    assert all(restart.restart(0, n) == distance for n, distance in enumerate(free))
    losses = [n * CAP - distance for n, distance in enumerate(free)]
    assert losses == sorted(losses)
    minimum_runway = next(n for n in range(MAX_UPDATES + 1) if raw_speed(255, n) == CAP)
    terminal_loss = min(losses[minimum_runway:])
    assert (minimum_runway, terminal_loss) == (22, 418)

    # Dry air has either the walking positive cap or the running cap.
    # At positive raw >= 25, the last friction update left its cache >= 25.
    # Coasting leaves both bytes alone. A post-correction stale cache can
    # be higher than raw, while a positive speed cannot be above the cache.
    assert (255 + MAX_FRICTION) // 256 == 2
    for raw in range(1, CAP + 1):
        right_cap = 24 if raw <= 24 else CAP
        assert min(raw, right_cap) == raw

    shortest_extra = min(loss - PIXEL for loss in losses[1:])
    long_gap_loss = min(loss - PIXEL for loss in losses[GAP:])
    extra_stop_cost = PIXEL + long_gap_loss + shortest_extra + terminal_loss
    loose_long_cost = min(losses[18:]) + terminal_loss
    assert (shortest_extra, long_gap_loss, extra_stop_cost, loose_long_cost) == (22, 374, 830, 824)

    # At least one update is spent reaching the first correction from f6921.
    latest_gap = MAX_UPDATES - 1 - minimum_runway
    signed = []
    for n in range(GAP, latest_gap + 1):
        before_east = sum(min(raw_speed(255, k), 2 * (n - k)) for k in range(1, n + 1))
        west_cost = PIXEL + n * CAP - free[n] + PIXEL + terminal_loss
        east_cost = PIXEL + n * CAP - before_east - PIXEL + terminal_loss
        signed.append(dict(gap=n, before_east_ticks=before_east, west_loss=west_cost, east_loss=east_cost))
    west_min = min(v["west_loss"] for v in signed)
    east_min = min(v["east_loss"] for v in signed)
    best_case = min(west_min, east_min, extra_stop_cost)
    assert west_min == 840 and east_min >= 840 and best_case == 830 > available
    counts = phase_checks + len(free) + CAP + 2 * len(signed)
    assert counts <= 5_000
    return dict(cap_projection=terminal_x / PIXEL, maximum_pace_loss_ticks=available,
                scalar_checks=counts, fastest_raw40_runway=minimum_runway,
                last_restart_loss_ticks=terminal_loss, multiple_stop_loss_ticks=extra_stop_cost,
                unsigned_long_gap_loss_ticks=loose_long_cost, signed_two_reset_bounds=signed,
                min_west_loss_ticks=west_min, min_east_loss_ticks=east_min,
                best_bridge_x=(terminal_x - best_case) / PIXEL,
                bridge_shortfall_ticks=best_case - available, qualifying_histories=0)


if __name__ == "__main__":
    report = dict(controls=observe_controls(), pace=loss_bound())
    print(json.dumps(report, indent=2, sort_keys=True))
