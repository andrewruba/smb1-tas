#!/usr/bin/env python3
"""Keep the earliest ordinary E278 drop and improve its NES corner landing."""

from functools import cache
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E475"
E278 = OUT.parent / "E278/native-001"
E471 = OUT.parent / "E471"
TAPE = "b7602-3-d7630-1"
MOVIE = E278 / "candidates" / (TAPE + ".fm2")
BRANCH, RELEASE, SUPPORT = 7620, 7630, 7658
EDGE, WALL, LIMIT, TARGET = 957 * 16, 979 * 16, 15_061, 938 * 16
MAX_MOVES, MAX_WIDTH = 8_000_000, 200_000
spec = importlib.util.spec_from_file_location("roof_turn", HERE.parent / "E345-four-two-roof-turn-composition/turn.py")
turn = importlib.util.module_from_spec(spec)
spec.loader.exec_module(turn)
roof, corner = turn.roof, turn.corner
sys.path.insert(0, str(ROOT / "experiments/E320-four-two-fast-release-source"))
import carry


def sources():
    native = carry.load(E278 / "run.json")
    trace = E278 / "trace.csv"
    assert native["status"] == "complete" and native["counters"]["control_replays"] == 1
    assert carry.digest(trace) == native["outputs_sha256"][trace.name]
    assert carry.digest(MOVIE) == native["candidate_sha256"][MOVIE.name]
    control = {f: ram for case, f, ram in carry.observed(E278) if case == TAPE}
    stock = E471 / "e278-coast-0.fm2"
    pinned, trace_sha = carry.pin_samples(stock, E471 / "pin-e278-coast-0")
    assert all(pinned[f] == control[f] for f in range(7653, SUPPORT + 1))
    assert (carry.x16(control[BRANCH]), control[BRANCH][0xce], control[BRANCH][0x57]) == (15068, 32, 40)
    assert (carry.x16(control[SUPPORT]), control[SUPPORT][0xce], carry.signed(control[SUPPORT][0x57])) == (LIMIT, 128, -24)
    assert all(carry.camera(control[f]) == 770 and control[f][0x6d6] == 6 and control[f][0x70a] == 144
               for f in range(BRANCH, SUPPORT + 1))
    tiles = roof.terrain(control[BRANCH])
    assert all(roof.terrain(control[f]) == tiles for f in range(BRANCH, SUPPORT + 1))
    for f in range(BRANCH + 1, SUPPORT + 1):
        if f <= RELEASE:
            turn.check_ground(control[f - 1], control[f])
        else:
            assert corner.step(corner.pose(control[f - 1]), control[f][0x6fc] & 3, tiles, 144) == corner.pose(control[f])
    return control, tiles, dict(movie_sha256=carry.digest(MOVIE), native_trace_sha256=carry.digest(trace),
                                fceux_e471_trace_sha256=trace_sha, matched_overlap=SUPPORT - 7653 + 1,
                                matched_updates=SUPPORT - BRANCH)


@cache
def favorable(raw, updates, open_east):
    distance = 0
    for _ in range(updates):
        if open_east and raw > 2:
            raw -= 2
            distance += raw
        else:
            raw = max(-24, min(0, raw) - 2)
            distance += min(-16, raw)
    return distance


def report_layers(control, tiles):
    x, motion, _, *vertical, bits = corner.pose(control[BRANCH])
    assert bits == 255
    active = {(x, motion): b""}
    moves, widths, incomplete = 0, {}, None
    ground = tuple(dict.fromkeys(roof.input_class(raw, True, True) for raw in (*range(16), *range(64, 80))))
    for frame in range(BRANCH + 1, SUPPORT + 1):
        following = {}
        if frame <= RELEASE:
            inherited = control[frame][0x6fc]
            raw_classes = {roof.input_class(raw, True, True): raw for raw in (*range(16), *range(64, 80))}
            raw_classes[roof.input_class(inherited, True, True)] = inherited
            for (x, motion), path in active.items():
                for args in ground:
                    moves += 1
                    candidate = roof.advance(motion, args)
                    new_x = x + candidate[0]
                    if frame < RELEASE:
                        if new_x >= EDGE or new_x + 40 * (RELEASE - frame) < EDGE:
                            continue
                        key = new_x, candidate
                    else:
                        if new_x < EDGE or candidate[3] != 3:
                            continue
                        if new_x + favorable(candidate[0], SUPPORT - frame, True) > LIMIT:
                            continue
                        key = new_x, candidate, 2, *vertical, bits
                    following.setdefault(key, path + bytes((raw_classes[args],)))
        else:
            inherited = control[frame][0x6fc] & 3
            masks = (inherited, *(raw for raw in range(4) if raw != inherited))
            for before, path in active.items():
                for pad in masks:
                    moves += 1
                    projected_x = before[0] + corner.lateral(before[1], pad, before[-1])[0]
                    if projected_x >= WALL:
                        continue
                    key = corner.step(before, pad, tiles, 144)
                    if key is None:
                        continue
                    x, candidate, player, y, *_ = key
                    if frame != SUPPORT:
                        if not player or x + favorable(candidate[0], SUPPORT - frame, x >= EDGE) > LIMIT:
                            continue
                    elif player or y != 128 or candidate[0] != -24 or x > LIMIT:
                        continue
                    following.setdefault(key, path + bytes((pad,)))
        widths[frame] = len(following)
        if len(following) > MAX_WIDTH or moves > MAX_MOVES:
            incomplete = frame
            break
        assert corner.pose(control[frame]) in following if frame >= RELEASE else corner.pose(control[frame])[:2] in following
        active = following
    report = dict(advances=moves, widths=widths, incomplete_at=incomplete)
    if incomplete is not None:
        return report
    rank = lambda pair: (pair[0][0], pair[0][1][1], pair[1])
    best, history = min(active.items(), key=rank)
    report.update(best_x16=best[0], best_force=best[1][1], target_x16=TARGET,
                  best_motion=best[1], best_path=list(history), terminal_states=len(active),
                  landing_positions=sorted({state[0] for state in active}),
                  landing_forces=sorted({state[1][1] for state in active}))
    return report


def pin(control, report):
    if report["incomplete_at"] is not None or report["best_x16"] >= LIMIT:
        return None
    _, lines, indices, _ = carry.fm2.read_movie(MOVIE)
    buttons = lambda raw: "".join(key if raw & (1 << index) else "."
                                  for index, key in enumerate("RLDUTSBA"))
    edits = [
        dict(frame=f, length=1, buttons=buttons(raw if f <= RELEASE else (control[f][0x6fc] & ~3) | raw))
        for f, raw in enumerate(report["best_path"], BRANCH + 1)
    ]
    out = OUT / "westmost-drop.fm2"
    out.write_bytes(carry.fm2.edited_movie(lines, indices, dict(edits=edits)))
    runtime = OUT / "fceux-westmost-drop"
    if not runtime.exists():
        verify = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
        subprocess.run([sys.executable, "-B", str(verify), "--movie", str(out), "--out", str(runtime),
                        "--start", str(BRANCH), "--end", str(SUPPORT)], cwd=ROOT, check=True,
                       stdout=sys.stderr, env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    observed, sha = carry.pin_samples(out, runtime)
    assert observed[BRANCH] == control[BRANCH]
    assert (carry.x16(observed[SUPPORT]), roof.ram_state(observed[SUPPORT])) == (
        report["best_x16"], report["best_motion"])
    saved = HERE / "candidates/westmost-7658-support.fm2"
    saved.parent.mkdir(exist_ok=True)
    shutil.copyfile(out, saved)
    return dict(movie=saved.relative_to(HERE).as_posix(), movie_sha256=carry.digest(saved),
                trace_sha256=sha, support=carry.pose(SUPPORT, observed[SUPPORT]))


if __name__ == "__main__":
    control, tiles, proof = sources()
    OUT.mkdir(parents=True, exist_ok=True)
    result = report_layers(control, tiles)
    evidence = json.dumps(dict(controls=proof, model=result, pinned=pin(control, result)), indent=2) + "\n"
    (OUT / "report.json").write_text(evidence)
    sys.stdout.write(evidence)
