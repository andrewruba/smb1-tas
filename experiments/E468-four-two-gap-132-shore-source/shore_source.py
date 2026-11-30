#!/usr/bin/env python3
"""Carry a stock NES 4-2 shore landing through adjacent pipe jumps."""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E468"
SOURCE = HERE.parent / "E466-four-two-gap-132-lift-edge/candidates/edge-tap-6987.fm2"
ARCHIVE = OUT.parent / "E466/fceux-edge-tap-6987"
FIRST, START, GATE, LAST = 7022, 7063, 7160, 7174
CAP, MOUTH_X16, SAFE_CAMERA = 40, 1348 * 16, 1216
RIGHT_B, A = 65, 128
SCHEDULES = {
    "inherited": None,
    "near-7067-a30-tall-7108": (7067, 30, 7108),
    "near-7068-a29-tall-7108": (7068, 29, 7108),
    "near-7067-a30-tall-7107": (7067, 30, 7107),
}

spec = spec_from_file_location(
    "window", HERE.parent / "E462-four-two-6969-lift-balance/balance.py"
)
window = module_from_spec(spec)
spec.loader.exec_module(window)
window.OUT, window.FIRST, window.LAST = OUT, FIRST, LAST
lift, stairs = window.lift, window.stairs


def movie_for(label, schedule, source):
    if schedule is None:
        return SOURCE, {}
    near, hold, tall = schedule
    edits = {}
    for f in range(START + 1, LAST + 1):
        pad = RIGHT_B | (A if near <= f < near + hold or tall <= f < tall + 20 else 0)
        if pad != source[f]:
            edits[f] = pad
    rows = SOURCE.read_bytes().splitlines(keepends=True)
    indices = [i for i, row in enumerate(rows) if row.startswith(b"|")]
    for f, pad in edits.items():
        index = indices[f - 1]
        parts = rows[index].split(b"|")
        assert lift.decode(parts[2].decode("ascii")) == source[f]
        parts[2] = window.controller_text(pad).encode("ascii")
        rows[index] = b"|".join(parts)
    target = OUT / f"{label}.fm2"
    content = b"".join(rows)
    if target.exists():
        assert target.read_bytes() == content
    else:
        target.write_bytes(content)
    return target, edits


def point(f, ram):
    data = lift.observe(f, ram)
    plants = [(slot, ram[0x6E + slot] * 256 + ram[0x87 + slot], ram[0xCF + slot])
              for slot in range(6) if ram[0x0F + slot] and ram[0x16 + slot] == 0x0D]
    fields = ("x16", "y", "raw", "force", "vy", "camera", "side_timer", "gap", "grounded", "live")
    return dict(
        {name: data[name] for name in fields},
        engine=ram[0x0E], destination=list(ram[0x750:0x752]), interval=ram[0x77F],
        saved_scroll=lift.signed(ram[0x6FF]), enemy_offset=ram[0x739], plants=plants,
    )


def first(states, condition):
    return next((f for f, row in states.items() if f > START and condition(f, row)), None)


def summarize(rows):
    states = {f: point(f, ram) for f, ram in rows.items()}
    start_x = states[START]["x16"]
    checks = list(range(START + 1, LAST + 1))
    running = [f for f in checks if states[f]["live"]]
    jumps = [f for f in running if not states[f]["grounded"] and states[f]["vy"] < 0
             and states[f - 1]["grounded"] and rows[f][0x6FC] & A]
    stops = [f for f in running if states[f]["raw"] == 0 and states[f]["side_timer"] == 16
             and (states[f - 1]["side_timer"] != 16 or states[f - 1]["raw"] != 0)]
    near_support = first(states, lambda f, p: 1188 * 16 <= p["x16"] < 1248 * 16 and
                         p["grounded"] and p["y"] == 112 and p["live"])
    source_top = first(states, lambda f, p: p["x16"] >= 1332 * 16 and p["grounded"] and
                       p["y"] == 128 and p["live"])
    mouth = first(states, lambda f, p: MOUTH_X16 <= p["x16"] < 1360 * 16 and p["grounded"] and
                  p["y"] == 128 and p["live"])
    eligible = first(states, lambda f, p: MOUTH_X16 <= p["x16"] < 1360 * 16 and p["grounded"] and
                     p["y"] == 128 and p["live"] and p["destination"] == [47, 0] and
                     p["camera"] <= SAFE_CAMERA)
    death = first(states, lambda f, p: p["engine"] in (6, 0x0B))
    source_plant = first(states, lambda f, p: any(x == 1352 for _, x, _ in p["plants"]))
    selected = {START, 7067, 7068, 7080, 7106, 7107, 7108, 7118, 7152, GATE, 7164, LAST}
    selected.update(f for f in (*stops, near_support, source_top, mouth, eligible, death, source_plant)
                    if f is not None)
    cap_loss = first(states, lambda f, p: p["x16"] != start_x + (f - START) * CAP)
    overstep = [f for f in checks if states[f]["x16"] - states[f - 1]["x16"] > CAP]
    gate_gaps = [states[f]["gap"] for f in range(START, GATE + 1)]
    gate_speeds = [states[f]["raw"] for f in range(START, GATE + 1)]
    return dict(jumps=jumps, stops=stops, near_top=near_support, source_top=source_top,
                first_source_plant=source_plant, first_source_mouth=mouth,
                first_camera_safe_mouth=eligible, first_death=death, first_off_cap_line=cap_loss,
                gap_through_gate=[min(gate_gaps), max(gate_gaps)],
                speed_through_gate=[min(gate_speeds), max(gate_speeds)],
                positive_steps_above_cap=overstep,
                samples={f: states[f] for f in sorted(selected)})


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    known, trace_sha = stairs.pinned(ARCHIVE, SOURCE, FIRST, START)
    initial = point(START, known[START])
    assert (initial["x16"], initial["y"], initial["raw"], initial["camera"], initial["gap"],
            initial["grounded"], initial["destination"], initial["interval"]) == (
        17551, 176, 40, 964, 132, True, [47, 0], 8
    )
    source = {f: lift.decode(pad) for f, pad in enumerate(stairs.movie_pads(SOURCE), 1)}
    traces = {}
    for label, schedule in SCHEDULES.items():
        movie, edits = movie_for(label, schedule, source)
        rows, sha = window.pin(movie, label)
        assert all(rows[f] == ram for f, ram in known.items())
        assert all(rows[f][0x6FC] == edits.get(f, source[f]) for f in rows if point(f, rows[f])["live"])
        traces[label] = dict(near_tall_schedule=schedule, edited_rows=len(edits),
                             movie_sha256=lift.helper.digest(movie), trace_sha256=sha,
                             **summarize(rows))
    bound_x16 = initial["x16"] + (GATE - START) * CAP
    ticks_to_mouth = MOUTH_X16 - initial["x16"]
    moves_to_mouth = (ticks_to_mouth + CAP - 1) // CAP
    return dict(
        source_trace_sha256=trace_sha, archive_samples=len(known), cases=traces,
        cap_to_mouth=dict(gate=GATE, gate_x16=bound_x16, mouth_x16=MOUTH_X16,
                          remaining_sixteenths=MOUTH_X16 - bound_x16,
                          first_mouth_on_cap_line=START + moves_to_mouth,
                          first_mouth_cap_x16=initial["x16"] + moves_to_mouth * CAP),
    )


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
