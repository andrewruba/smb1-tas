#!/usr/bin/env python3
"""Observe stock NES 4-2 source timing and actual actor slots."""

from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E506"
EXPERIMENTS = HERE.parent
E500 = EXPERIMENTS / "E500-four-two-before-second-strip-reset"
E503 = EXPERIMENTS / "E503-four-two-faster-plant-free-composition"
FIRST, DOWN, LAST = 7147, 7151, 7239

spec = spec_from_file_location("e506_stock_pipe_records", EXPERIMENTS / "E432-four-two-late-pipe-and-bonus-return/late_pipes.py")
level = module_from_spec(spec)
spec.loader.exec_module(level)
carry = level.carry
sys.path.insert(0, str(EXPERIMENTS / "E222-four-two-post-bridge-stop"))
import audit


def layout():
    streams, _, _, hashes = level.read_sources()
    rows = level.decode(streams["E_UndergroundArea2"], False)
    position = 0
    offsets = {}
    for row in rows:
        offsets[row["x"], row["data"].hex()] = position
        position += len(row["data"])
    assert offsets[(1408, "8b02")] == 13 and offsets[(1520, "fe4268")] == 15
    area = level.decode(streams["L_UndergroundArea2"], True)
    assert any(row["x"] == 1296 and row["row"] == 7 and row["data"].hex() == "1706" for row in area)
    start, end = 1408 - (255 + 48), 1408 - 255
    return dict(source_hashes=hashes, late_buzzy_x=1408, buzzy_offset=13, buzzy_camera=[start, end],
                old_plant_x=1160, first_erase_camera=1160+16+1,
                source_rewrite_x=1520, rewrite_offset=15, first_rewrite_camera=1520-(255+48),
                star_block=[1296, 144])


def table(ram):
    return [dict(slot=i, id=ram[0x16+i], x=256*ram[0x6E+i]+ram[0x87+i], y=ram[0xCF+i])
            for i in range(6) if ram[0x0F+i]]


def point(f, ram):
    return carry.pose(f, ram) | dict(actors=table(ram), area_type=ram[0x74E], enemy_offset=ram[0x739],
                                     parser_task=ram[0x71F], scroll_lock=ram[0x723], power_up_type=ram[0x39],
                                     change_timer=ram[0x6DE])


def inspect(rows, terrain):
    early = [(f, r) for f, r in rows.items() if carry.live(r) and 7093 <= f <= 7163]
    start, end = terrain["buzzy_camera"]
    tolerated = [(f, r) for f, r in early if start <= carry.camera(r) <= end]
    empty = [f for f, r in tolerated if not all(r[0x0F:0x14])]
    late = [(f, r) for f, r in early if carry.camera(r) >= terrain["first_rewrite_camera"]]
    star_sample, rising, star_set, rebased_buzzy = [], [], [], []
    for f, r in early:
        x = carry.x16(r)
        if 1288*16 <= x < 1304*16 and x+40*(7160-f) >= 1348*16:
            star_sample.append((f, r))
            if 126 <= r[0xCE] <= 141 and r[0xCE] % 16 >= 4 and carry.signed(r[0x9F]) < 0:
                rising.append(f)
        if r[0x14] and r[0x1B] == 0x2E and r[0x39] == 2:
            star_set.append(f)
        if any(p["id"] == 2 and p["x"] >= 1380 for p in table(r)):
            rebased_buzzy.append(f)
    hit = next((point(f, r) for f, r in early if r[0x750:0x752] == bytes((66, 8))), None)
    if hit:
        assert hit["enemy_offset"] >= 18
    return dict(buzzy_observations=len(tolerated), buzzy_window_free=empty, late_rows=len(late),
                max_ordinary_at_or_past_rewrite=max((sum(bool(a) for a in r[0x0F:0x14]) for _, r in late), default=None),
                all_six_after_rewrite=sum(all(r[0x0F:0x15]) for _, r in late),
                additional_buzzy_samples=len(rebased_buzzy), star_samples=len(star_set), rising_head_samples=len(rising),
                star_probe_rows=len(star_sample), max_y_at_star=max((r[0xCE] for _, r in star_sample), default=None),
                loaded_tiles=sorted({audit.tile(r, 1296, 144) for _, r in star_sample}), first_rewrite=hit)


def archived(path, report, terrain):
    trace_path = path / "trace.csv"
    native = carry.load(path / "run.json")
    tools = carry.load(ROOT / "toolchain.json")
    assert native["status"] == "complete" and native["counters"]["control_replays"] == 1
    assert native["hashes_sha256"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert native["hashes_sha256"]["runner"] == carry.digest(ROOT / tools["nesl"]["executable_path"])
    assert carry.digest(trace_path) == native["outputs_sha256"]["trace.csv"] == report["trace_sha256"]
    by_case = {}
    for label, f, ram in carry.observed(path):
        if label != "baseline" and 7093 <= f <= 7163:
            by_case.setdefault(label, {})[f] = ram
    assert len(by_case) == report["trials"]
    out = {n: inspect(rows, terrain) for n, rows in by_case.items()}
    return dict(trace_sha256=report["trace_sha256"], changed=len(out), samples=sum(len(t) for t in by_case.values()),
                covers_buzzy=sum(r["buzzy_observations"] > 0 for r in out.values()),
                frees_ordinary_during_window=sum(bool(r["buzzy_window_free"]) for r in out.values()),
                extra_buzzy=sum(r["additional_buzzy_samples"] > 0 for r in out.values()),
                star_rising=sum(r["rising_head_samples"] > 0 for r in out.values()),
                star_in_special_slot=sum(r["star_samples"] > 0 for r in out.values()),
                highest_y_number_in_star_corridor=max((r["max_y_at_star"] for r in out.values()
                                                       if r["max_y_at_star"] is not None), default=None),
                five_ordinary_late=sum(r["max_ordinary_at_or_past_rewrite"] == 5 for r in out.values()))


def authentic(terrain):
    wide = E500 / "candidates/second-strip-gap123-source.fm2"
    fast = E503 / "candidates/faster-plant-free.fm2"
    wide_report = carry.load(E500 / "source-evidence.json")
    fast_report = carry.load(E503 / "evidence.json")
    pinned = {}
    for title, movie, saved, expected in (
        ("wide", wide, "E500/fceux-wide-source", wide_report["pinned"]),
        ("fast", fast, "E503/fceux-faster-plant-free", fast_report["pinned"]),
    ):
        rows, sha = carry.pin_samples(movie, carry.LOCAL / saved)
        assert sha == expected["trace_sha256"]
        pinned[title] = (rows, dict(movie_sha256=carry.digest(movie), trace_sha256=sha) | inspect(rows, terrain))
    coverage = {"wide": archived(carry.LOCAL / "E500/wide-tall", wide_report["tall"], terrain),
                "fast": archived(carry.LOCAL / "E503/source", fast_report["source"]["receipt"], terrain)}
    assert sum(x["samples"] for x in coverage.values()) <= 10_000
    return wide, pinned, coverage


def replay_down(wide, control):
    _, lines, indices, _ = carry.fm2.read_movie(wide)
    field = lines[indices[DOWN-1]].split(b"|")
    assert field[2] == b"R.....B."
    field[2] = b"..D....."
    lines[indices[DOWN-1]] = b"|".join(field)
    changed = OUT / "source-down-7151.fm2"
    changed.write_bytes(b"".join(lines))
    _, _, _, raw = carry.fm2.read_movie(changed)
    reference = carry.fm2.read_movie(wide)[3]
    assert [f for f, (a, b) in enumerate(zip(raw, reference, strict=True), 1) if a != b] == [DOWN]
    assert (raw[DOWN-1][0], raw[DOWN-1][2]) == (reference[DOWN-1][0], reference[DOWN-1][2])
    worker = EXPERIMENTS / "E105-eight-four-nearer-fish/verify.py"
    for attempt, platform in (("down-offscreen", "offscreen"), ("down-minimal", "minimal")):
        directory = OUT / attempt
        receipt = directory / "validation.json"
        if not directory.exists():
            subprocess.run([sys.executable, "-B", str(worker), "--movie", str(changed), "--out", str(directory),
                            "--start", str(FIRST), "--end", str(LAST)], cwd=ROOT, stdout=sys.stderr,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"), check=False)
        if receipt.is_file() and carry.load(receipt)["status"] == "complete":
            break
    else:
        raise RuntimeError("The one-input source replay did not complete in FCEUX")
    rows, sha = carry.pin_samples(changed, directory)
    assert all(rows[f] == control[f] for f in range(FIRST, DOWN))
    latch = next(f for f, r in rows.items() if r[0x0E] == 3)
    descent = [(f, r) for f, r in rows.items() if latch <= f <= latch+48 and r[0x0E] == 3]
    enter = next(f for f, r in rows.items() if f > latch and r[0x0E] == 7)
    assert latch == DOWN and len(descent) == 49
    return dict(movie_sha256=carry.digest(changed), trace_sha256=sha, matched_before_edit=DOWN-FIRST,
                at_latch=point(latch, rows[latch]), final_descent=point(*descent[-1]),
                six_occupied_descent_updates=sum(all(r[0x0F:0x15]) for _, r in descent),
                descent_destinations=sorted({tuple(r[0x750:0x752]) for _, r in descent}), loaded=point(enter, rows[enter]))


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    terrain = layout()
    wide, pinned, coverage = authentic(terrain)
    return dict(terrain=terrain, coverage=coverage, pinned={n: detail for n, (_, detail) in pinned.items()},
                earliest_down=replay_down(wide, pinned["wide"][0]))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
