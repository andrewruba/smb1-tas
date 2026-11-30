#!/usr/bin/env python3
"""Check ordinary Small Mario braking from the 4-2 first shelf."""

import importlib.util
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E424"
sys.path.insert(0, str(HERE.parent / "E210-four-two-airborne-source-entry"))
from entry import CHOICES, LEFT_EDGE, LATCH_CHOICES, movement, position, step

reference = HERE.parent / "E384-four-two-pending-buzzy-destination/audit.py"
spec = importlib.util.spec_from_file_location("gameplay_receipt", reference)
receipts = importlib.util.module_from_spec(spec)
spec.loader.exec_module(receipts)

FIRST, LAST, PIXEL, CAP = 6843, 7160, 16, 40
SPEEDS = tuple(range(-CAP, CAP + 1))
LATCHES = (7158, 7159, 7160)
CAMERA_LIMIT, DESCENT = 1216, 48
MAX_MODEL, MAX_SCALAR = 4_000_000, 3_000_000
SHORT_BRAKE, REFERENCE_LOSS = 7154, 98
PATHS = (
    ("E311/fceux-transfer-001", 563.5, 132),
    ("E286/wide/direct-a01-6813-rr", 563.0, 133),
    ("E333/pinned-closer-camera", 563.625, 131),
    ("E339/pinned-best-pace", 564.375, 129),
)


def pinned(label):
    folder = LOCAL / label
    data = json.loads((folder / "validation.json").read_text())
    command = data["command"]
    return receipts.pinned(folder, Path(command[command.index("--playmov") + 1]))


def controls():
    origins, inherited = {}, None
    for label, expected_x, expected_gap in PATHS:
        rows, proof = pinned(label)
        ram = rows[FIRST]
        x, camera = position(ram) / PIXEL, receipts.camera(ram)
        assert (x, int(x) - camera, ram[0x754]) == (expected_x, expected_gap, 1)
        assert movement(ram)[:3:2] == (CAP, CAP)
        assert ram[0x705] % 4 == 0
        origins[label] = dict(proof=proof, frame=FIRST, x=x, camera=camera, separation=expected_gap, motion=movement(ram))
        if label.startswith("E311/"):
            inherited = rows
    x = position(inherited[FIRST])
    for frame in range(FIRST + 1, 7143):
        ram = inherited[frame]
        assert (position(ram), ram[0x57], ram[0x700]) == (x + CAP * (frame - FIRST), CAP, CAP)
        assert position(ram) // PIXEL - receipts.camera(ram) == 132

    pipe = {}
    for label, frame, shift in (("E260/remake-early-001", 7160, 1), ("E260/remake-control-001", 7161, 0)):
        samples, proof = pinned(label)
        for date in range(frame, frame + DESCENT + 1):
            ram = samples[date]
            assert (ram[0x6FF], ram[0x3A1], ram[0x723], ram[0x785]) == (shift, 0, 0, 0)
            assert receipts.camera(ram) == CAMERA_LIMIT + (date - frame) * shift
        assert (samples[frame][0x0E], samples[frame][0x6DE]) == (3, DESCENT)
        assert position(samples[frame]) >= LEFT_EDGE
        assert list(samples[frame][0x750:0x752]) == [47, 0]
        assert list(samples[frame + DESCENT][0x750:0x752]) == ([66, 8] if shift else [47, 0])
        pipe[label] = dict(proof=proof, latch=frame, x=position(samples[frame]) / PIXEL, saved_scroll=shift,
                           checked_descent=DESCENT, destination=list(samples[frame + DESCENT][0x750:0x752]))
    return dict(shelf=origins, pipe=pipe, capped_control_updates=7142 - FIRST)


def choices(raw):
    speeds = set(range(max(-CAP, raw - 2), min(CAP, raw + 2) + 1))
    if abs(raw) >= 24:
        speeds.add(24 if raw > 0 else -24)
    if abs(raw) < 11:
        speeds.update(range(-2, 3))
    return tuple(sorted(speeds))


def relation():
    graph = {raw: choices(raw) for raw in SPEEDS}
    actions = tuple(dict.fromkeys((*CHOICES, *LATCH_CHOICES)))
    tested = 0
    for raw, force, facing, running, timer in product(SPEEDS, range(0, 256, 4), (1, 2, 3), (False, True), (0, 2)):
        directions = (1,) if raw > 0 else (2,) if raw < 0 else (0, 1, 2, 3)
        for moving, action in product(directions, actions):
            output = step((raw, force, abs(raw), facing, moving, running, timer), *action)
            assert output[0] in graph[raw] and abs(output[0]) == output[2] and output[1] % 4 == 0
            tested += 1
    assert tested <= MAX_MODEL
    return graph, tested


def forward(graph, starting):
    positions = dict.fromkeys(starting, 0)
    prev, counts, ends, short_brake = {}, 0, {}, None
    for date in range(FIRST + 1, LAST + 1):
        advances, predecessor = {}, {}
        for raw, x in positions.items():
            for after in graph[raw]:
                counts += 1
                new = x + after
                if new > advances.get(after, -10_000_000):
                    advances[after], predecessor[after] = new, raw
        prev[date] = predecessor
        if date in LATCHES:
            score, raw, after = max((x + min(0, after), raw, after) for raw, x in positions.items()
                                    for after in graph[raw] if after < PIXEL)
            tail = [after, raw]
            for back in range(date - 1, max(date - 14, FIRST), -1):
                raw = prev[back][raw]
                tail.append(raw)
            ends[date] = dict(entrance_advance=score, pre_latch=score - min(0, after), terminal_raw=after,
                              final_raw_values=tail[::-1], cap_loss=(date - FIRST - 1) * CAP - score)
        positions = advances
        if date == SHORT_BRAKE:
            short_brake = positions
    return dict(moves=counts, by_date=ends), short_brake


def backward(graph, date):
    # Charge movement lost relative to cap rather than summing X.
    loss = {raw: min((-min(after, 0) for after in graph[raw] if after < PIXEL), default=1_000_000)
            for raw in SPEEDS}
    checks = 0
    for _ in range(date - FIRST - 1):
        loss = {raw: min(CAP - after + loss[after] for after in graph[raw]) for raw in SPEEDS}
        checks += sum(map(len, graph.values()))
    return dict(full_cap_start=loss[CAP], all_starting_speeds=min(loss.values()), moves=checks)


def short_brake(graph, candidates, limit):
    near = (LAST - FIRST - 1) * CAP - REFERENCE_LOSS
    remaining = {LAST - 1: {raw: max((min(after, 0) for after in graph[raw] if after < PIXEL), default=-100_000)
                            for raw in SPEEDS}}
    for date in range(LAST - 2, SHORT_BRAKE - 1, -1):
        later = remaining[date + 1]
        remaining[date] = {raw: max(after + later[after] for after in graph[raw]) for raw in SPEEDS}
    initial = {raw: x for raw, x in candidates.items() if x + remaining[SHORT_BRAKE][raw] >= near}
    assert all(raw > 0 for raw in initial)
    frontier = {(raw, force, raw, facing, 1, running, timer): x
                for raw, x in initial.items()
                for force, facing, running, timer in product(range(0, 256, 4), (1, 2, 3), (False, True), range(11))}
    checks, best, width = 0, None, {SHORT_BRAKE: len(frontier)}
    for date in range(SHORT_BRAKE + 1, LAST + 1):
        following = {}
        for motion, x in frontier.items():
            actions = LATCH_CHOICES if date == LAST else CHOICES
            for action in actions:
                checks += 1
                assert checks <= limit
                state = step(motion, *action)
                raw = state[0]
                if date == LAST:
                    if raw < PIXEL:
                        score = x + min(0, raw)
                        if score >= near and (best is None or score > best["entrance_advance"]):
                            best = dict(entrance_advance=score, cap_loss=(LAST - FIRST - 1) * CAP - score,
                                        previous_motion=motion, terminal_motion=state)
                else:
                    advanced = x + raw
                    if advanced + remaining[date][raw] >= near and advanced > following.get(state, -100_000):
                        following[state] = advanced
        width[date] = len(following)
        frontier = following
    assert best is not None
    return dict(start=SHORT_BRAKE, candidates=initial, widths=width, transition_checks=checks, best=best)


def scroll_bound(control):
    checked = 0
    for relative, moved in product(range(-16, 257), range(-3, 4)):
        scroll = 0
        if moved > 0 and relative >= 80:
            scroll = moved if relative >= 112 else max(1, moved - 1)
        assert relative + moved - scroll <= max(112, relative)
        checked += 1
    max_separation = max(row["separation"] for row in control["shelf"].values())
    min_camera = LEFT_EDGE // PIXEL - max_separation
    assert min_camera == 1215 and CAMERA_LIMIT - DESCENT == 1168
    return dict(arithmetic_checks=checked, maximum_shelf_gap=max_separation, minimum_mouth_camera=min_camera,
                maximum_camera_for_plus_one_descent=CAMERA_LIMIT - DESCENT,
                minimum_gap_for_plus_one_at_mouth=LEFT_EDGE // PIXEL - (CAMERA_LIMIT - DESCENT))


def compare():
    control = controls()
    code = ROOT / "external/smb1-disassembly/src/prg.asm"
    source = code.read_text()
    assert ".db $d8, $e8, $f0" in source and ".db $28, $18, $10" in source
    assert ".db $e4, $98, $d0" in source
    graph, movement_checks = relation()
    forward_cap, _ = forward(graph, (CAP,))
    forward_any, near_states = forward(graph, SPEEDS)
    backward_result = {date: backward(graph, date) for date in LATCHES}
    for date, other in backward_result.items():
        assert other["full_cap_start"] == forward_cap["by_date"][date]["cap_loss"]
        assert other["all_starting_speeds"] == forward_any["by_date"][date]["cap_loss"]
    assert forward_cap["moves"] + forward_any["moves"] + sum(r["moves"] for r in backward_result.values()) <= MAX_SCALAR
    assert max(row["x"] for row in control["shelf"].values()) + (7156 - FIRST) * CAP / PIXEL < LEFT_EDGE / PIXEL
    exact_tail = short_brake(graph, near_states, MAX_MODEL - movement_checks)
    results = {}
    for label, reached in control["shelf"].items():
        latest = reached["x"] + forward_any["by_date"][LAST]["entrance_advance"] / PIXEL
        refined = reached["x"] + exact_tail["best"]["entrance_advance"] / PIXEL
        results[label] = dict(entrance_x_upper=latest, distance_to_mouth=LEFT_EDGE / PIXEL - latest,
                              refined_x_upper=refined,
                              separation_upper=max(112, reached["separation"]),
                              jointly_admissible=refined >= LEFT_EDGE / PIXEL and reached["separation"] >= 132)
    return dict(source_sha256=receipts.digest(code), controls=control, transition_checks=movement_checks,
                forward_cap=forward_cap, forward_any=forward_any, backward=backward_result,
                exact_tail=exact_tail, scroll=scroll_bound(control), bounds=results,
                minimum_shelf_x=(LEFT_EDGE - exact_tail["best"]["entrance_advance"]) / PIXEL)


if __name__ == "__main__":
    report = json.dumps(compare(), indent=2) + "\n"
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "comparison.json").write_text(report)
    print(report, end="")
