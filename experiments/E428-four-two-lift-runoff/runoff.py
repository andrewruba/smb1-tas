#!/usr/bin/env python3
"""Compare the stock 4-2 lift run-off and short hops against E311."""

from itertools import product
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E428"
HELPERS = HERE.parent / "E400-four-two-west-pipe-lip-jump/floor.py"
spec = importlib.util.spec_from_file_location("lift_runoff", HELPERS)
floor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(floor)
stairs = floor.stairs
floor.OUT = stairs.OUT = OUT
START, LAST, PIN_END = 7010, 7164, 7245
PRESS, JUMP = 65, 128


def player(date, ram):
    details = floor.describe(date, ram)
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(details, camera=camera, gap=int(details["x"]) - camera, lift_contact=ram[0x3A5],
                saved_scroll=ram[0x6FF], pointer=ram[0x750], entrance=ram[0x751], engine=ram[0x0E],
                enemy_offset=ram[0x739], vine_height=ram[0x399], interval=ram[0x77F])


def actors(ram):
    return [dict(slot=index, flag=ram[0xF + index], id=ram[0x16 + index],
                 x=ram[0x6E + index] * 256 + ram[0x87 + index], y=ram[0xCF + index])
            for index in range(6) if ram[0xF + index]]


def trace_summary(case, frames):
    shore, events, previous = None, [], None
    for date, ram in frames.items():
        pose = player(date, ram)
        if shore is None and pose["engine"] == 8 and pose["x"] >= 1008 and pose["y"] == 176 and pose["state"] == 0:
            shore = pose
        slots = actors(ram)
        signature = pose["enemy_offset"], tuple((actor["slot"], actor["flag"], actor["id"]) for actor in slots)
        if signature != previous and date <= LAST:
            events.append(dict(frame=date, camera=pose["camera"], x=pose["x"], offset=pose["enemy_offset"], slots=slots))
            previous = signature
    at_cutoff = player(7160, frames[7160])
    mouth_rows = []
    for date in range(7150, 7161):
        pose = player(date, frames[date])
        if pose["engine"] == 8 and 1348 <= pose["x"] < 1357 and pose["y"] == 128:
            slots = actors(frames[date])
            ordinary = sum(actor["slot"] < 5 for actor in slots)
            holds_record = ((pose["enemy_offset"] == 13 and ordinary == 5)
                            or (pose["enemy_offset"] == 15 and len(slots) == 6))
            held = holds_record and (pose["pointer"], pose["entrance"]) == (47, 0)
            mouth_rows.append(dict(pose=pose, slots=slots, slot_pressure=held))
    latch = next((player(date, ram) for date, ram in frames.items() if ram[0x0E] == 3), None)
    tracked = (7011, 7012, 7013, 7025, 7027, 7054, 7152, 7159, 7161, LAST)
    death = next((player(date, ram) for date, ram in frames.items() if ram[0x0E] == 11), None)
    return dict(case=case, shore=shore, events=events, mouth_rows=mouth_rows, latch=latch, death=death, cutoff=at_cutoff,
                checkpoints={date: player(date, frames[date]) for date in tracked})


def schedules():
    original = stairs.movie_pads(floor.SOURCE)
    trials, seen = [], set()
    for launch, hold in [(0, 0), *product(range(7011, 7014), (1, 2, 3, 4, 6, 10))]:
        pads = {date: PRESS | (JUMP if launch <= date < launch + hold else 0) for date in range(START + 1, 7039)}
        key = tuple(pads.values())
        assert key not in seen
        trials.append(stairs.edited_trial(f"a{hold}-on-{launch}" if hold else "run-off", pads, original))
        seen.add(key)
    assert len(trials) == 19
    return trials


def edited_rows(movie):
    before, after = [path.read_text().splitlines() for path in (floor.SOURCE, movie)]
    assert len(before) == len(after)
    date, changed = 0, []
    for source, variant in zip(before, after):
        if not source.startswith("|"):
            assert source == variant
            continue
        date += 1
        old, new = source.split("|"), variant.split("|")
        assert old[:2] == new[:2] and old[3:] == new[3:]
        if old[2] != new[2]:
            assert START < date <= 7038
            changed.append(date)
    return changed


def report():
    pinned, control_sha = stairs.pinned(floor.PILOT, floor.SOURCE, START, PIN_END)
    settings = floor.load(ROOT / "toolchain.json")
    source_sha = floor.digest(floor.SOURCE)
    expected = floor.load(floor.E311 / "evidence.json")
    assert source_sha == expected["transferred_sha256"] and control_sha == expected["transferred_trace_sha256"]
    start = player(7011, pinned[7011])
    assert (start["x"], start["y"], start["raw"], start["cache"], start["camera"], start["lift_contact"]) == (983.5, 132, 40, 40, 851, 3)
    assert pinned[7025][0xF + 5] and pinned[7025][0x16 + 5] == 47 and not pinned[7024][0xF + 5]
    assert pinned[7054][0xCE] == 176 and pinned[7054][0x1D] == 0
    assert pinned[7161][0xE] == 3 and pinned[7161][0x750:0x752] == bytes((47, 0))
    traces = stairs.run_native("strip", floor.SOURCE, START, LAST, schedules(), 12_000)
    folder = OUT / "strip-001"
    receipt = floor.load(folder / "run.json")
    counters = receipt["counters"]
    assert receipt["hashes_sha256"]["movie"] == source_sha
    assert receipt["hashes_sha256"]["rom"] == settings["baseline"]["rom_file_sha256"]
    assert receipt["hashes_sha256"]["runner"] == floor.digest(ROOT / settings["nesl"]["executable_path"])
    assert counters["episodes"] == 20 and counters["emulated_frames"] <= 12_000
    assert stairs.trace(folder / "trace.csv", START, LAST, "baseline") == {f: pinned[f] for f in range(START, LAST + 1)}
    assert all(trace[START] == pinned[START] for trace in traces.values())
    control = trace_summary("control", pinned)
    results = [trace_summary(case, trace) for case, trace in traces.items()]
    floor.report(OUT / "all-schedules.json", results)

    slot_qualified = [item["case"] for item in results if any(row["slot_pressure"] for row in item["mouth_rows"])]
    zero_scroll = [item["case"] for item in results for row in item["mouth_rows"]
                   if row["pose"]["saved_scroll"] == 0 and row["pose"]["pointer"] == 47]
    scored = [item for item in results if item["shore"] and item["shore"]["raw"] >= 38]
    scored.sort(key=lambda item: (item["case"] not in slot_qualified, item["case"] not in zero_scroll,
                                  item["shore"]["frame"], -item["shore"]["gap"], item["case"] != "run-off", item["case"]))
    outcome = dict(source_movie_sha256=source_sha, source_trace_sha256=control_sha, counters=counters,
                   native_trace_sha256=receipt["outputs_sha256"]["trace.csv"], control=control,
                   slot_qualified=slot_qualified, zero_scroll_at_early_mouth=zero_scroll,
                   shore_supports={item["case"]: item["shore"]["frame"] for item in scored},
                   native_latches={item["case"]: item["latch"] for item in results if item["latch"]},
                   native_deaths={item["case"]: item["death"]["frame"] for item in results if item["death"]})
    if scored:
        witness = scored[0]
        movie = floor.movie_for("strip", witness["case"])
        check, check_sha = floor.pin(movie, "fceux-runoff-001", START, PIN_END)
        assert all(check[date] == ram for date, ram in traces[witness["case"]].items())
        outcome["witness"] = dict(
            movie_sha256=floor.digest(movie), trace_sha256=check_sha, changed_rows=edited_rows(movie),
            checked_samples=len(traces[witness["case"]]), observation=trace_summary(witness["case"], check))
    floor.report(OUT / "runoff-report.json", outcome)
    print(json.dumps(outcome, indent=2))


if __name__ == "__main__":
    report()
