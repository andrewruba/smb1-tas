#!/usr/bin/env python3
"""Compare capped force phases before the original NES 4-2 source pipe."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments/E306-four-two-prelanding-source-brake"),
                str(ROOT / "experiments/E320-four-two-fast-release-source")]
import bound
import carry


ANCHOR = "E311-four-two-native-remake-start"
MOVIE = ROOT / "experiments" / ANCHOR / "candidates/remake-from-r000.fm2"
ARCHIVE = ROOT / "local/experiments/E311/fceux-transfer-001"
COAST_RANGES = ((7078, 7100), (7102, 7114), (7116, 7142))
COAST = tuple(frame for start, end in COAST_RANGES for frame in range(start, end + 1))
START, END = bound.START, bound.DEADLINE


def controls():
    samples, trace = carry.pin_samples(MOVIE, ARCHIVE)
    root = samples[START]
    stock = bound.movement(root)
    initial = bound.position(root)
    assert stock == (40, 216, 40, 1, 1, True, 0)
    assert (initial, root[0xCE], carry.camera(root), root[0x1D]) == (1311 * 16, 94, 1179, 1)
    assert all(bound.position(samples[f]) - bound.position(samples[f - 1]) == 40
               for f in range(6844, START + 1))
    for frame in COAST:
        old, new = samples[frame - 1], samples[frame]
        assert old[0x1D] == 1 and old[0x490] == 255 and old[0x704] == 0
        assert old[0x33] == old[0x45] == new[0x33] == new[0x45] == 1
        assert old[0x57] == old[0x700] == new[0x57] == new[0x700] == 40
        assert new[0x6FC] & 3 == 1 and new[0x705] == (old[0x705] + 228) % 256
        coast_move = bound.step(bound.movement(old), *bound.input_class(new[0x6FC] & ~1, False, False))
        assert all(coast_move[index] == bound.movement(new)[index] for index in (0, 2, 3, 4, 5, 6))
        assert coast_move[1] == old[0x705]
    assert len(COAST) == len(set(COAST)) == 63
    assert {(stock[1] - 228 * skipped) % 256 for skipped in range(64)} == set(range(0, 256, 4))

    for frame in range(START + 1, END + 1):
        old, new = samples[frame - 1], samples[frame]
        assert old[0x490] == 255 and old[0x704] == 0, frame
        pad, ground = new[0x6FC], old[0x1D] == 0
        jump = bool(pad & ~old[0x0D] & 128)
        predicted = bound.step(bound.movement(old), *bound.input_class(pad, ground, ground and not jump))
        assert predicted == bound.movement(new), frame
        assert bound.position(old) + predicted[0] == bound.position(new), frame

    controls = bound.controls()
    assert controls["remake"]["movement"] == stock
    report = json.loads((ROOT / "experiments/E306-four-two-prelanding-source-brake/evidence.json").read_text())
    assert json.loads(json.dumps(bound.screen(controls))) == report
    return initial, stock, dict(movie_sha256=carry.digest(MOVIE), trace_sha256=trace,
                                matching_updates=END - START, capped_updates=START - 6843,
                                coast_ranges=COAST_RANGES, coast_updates=len(COAST),
                                reference_transitions=report["transitions"],
                                reference_x=report["coverage"][-1]["bounds"]["remake"]["x_for_column_test"])


def screen(initial, movement, facings):
    frontier = {(40, force, 40, facing, *movement[4:]): (0, force, facing)
                for facing in facings for force in range(0, 256, 4)}
    transitions = 0
    rows = []
    for frame in range(START + 1, END + 1):
        best, following = None, {}
        for state, (covered, force, facing) in frontier.items():
            if frame >= bound.FIRST_LATCH:
                latch = bound.options(state, True)
                transitions += len(latch)
                for after in latch:
                    speed = after[0]
                    if speed < 16:
                        score = (covered + min(speed, 0), -facing, -force)
                        if best is None or score > best[0]:
                            best = score, dict(x=(initial + score[0]) / 16, force=force, facing=facing,
                                               floor_column=(initial + score[0]) // 16,
                                               margin=(initial + score[0] - bound.LEFT_EDGE) / 16)
            if frame < END:
                ordinary = bound.options(state, False)
                transitions += len(ordinary)
                for after in ordinary:
                    candidate = (covered + after[0], force, facing)
                    old = following.get(after)
                    if old is None or (candidate[0], -facing, -force) > (old[0], -old[2], -old[1]):
                        following[after] = candidate
        assert len(following) <= bound.STATE_LIMIT and transitions <= bound.TRANSITION_LIMIT
        rows.append(dict(frame=frame, preceding_states=len(frontier), best=best[1] if best else None))
        frontier = following
    return dict(facings=facings, transitions=transitions, coverage=rows)


def main():
    initial, motion, pinned = controls()
    report = dict(controls=pinned, phase_screen=screen(initial, motion, (1,)),
                  facing_screen=screen(initial, motion, (1, 2)))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
