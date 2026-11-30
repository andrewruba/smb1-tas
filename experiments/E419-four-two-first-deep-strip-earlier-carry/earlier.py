#!/usr/bin/env python3
"""Complete the three frame-6940 first-deep-foot carry groups."""

from collections import Counter
from pathlib import Path
import json
import sys
from time import monotonic


EXPERIMENTS = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EXPERIMENTS / "E416-four-two-first-deep-strip-reset"))
import exact


LAUNCH, CONTACT = 6924, 6940
MAX_MOVES, MAX_SECONDS = 3_000_000, 60
CAMERAS = (745, 746, 744)


class EarlierComparison(exact.Comparison):
    def count(self, phase, number):
        if self.moves.total() + number > MAX_MOVES:
            raise exact.deep.LimitReached("exact movement cap")
        if monotonic() - self.started >= MAX_SECONDS:
            raise exact.deep.LimitReached("exact time cap")
        self.moves[phase] += number


def report():
    controls, tiles = exact.deep.verified_controls()
    validated = exact.exact_control(tiles)
    sources, observed, vertical = exact.catalog()
    archive = {key: sources[key] for cam in CAMERAS if (key := f"{CONTACT}/{cam}") in sources}
    root = exact.read_ram(exact.LOCAL / "E130/fceux-fast-descent-001/trace.csv")[exact.START]
    pose, camera, timer = exact.STRIP.state(root)
    assert timer == 0 and pose.state == 0 and pose.speed == pose.cache == 40
    assert vertical == exact.vertical_samples(LAUNCH)[CONTACT]
    result = dict(controls=validated, pinned_thin_strip=controls["thin_strip"],
                  launch=LAUNCH, contact=CONTACT, vertical=vertical, archive=archive, groups={})
    model = EarlierComparison(tiles)
    bound = model.backward_bound()
    try:
        contacts = model.opening(LAUNCH, (pose, camera))
        result["first_contacts"] = dict(Counter(key[1] for key in contacts))
        for cam in CAMERAS:
            roots = {key: path for key, path in contacts.items() if key[1] == cam}
            group = dict(archive_overlap=len(roots.keys() & observed[CONTACT, cam]))
            result["groups"][cam] = group
            try:
                group.update(model.carry(LAUNCH, roots, bound))
            except exact.deep.LimitReached as cause:
                group["interruption"] = str(cause)
                if "layer" not in str(cause):
                    raise
    except exact.deep.LimitReached as cause:
        result["interruption"] = str(cause)
    result.update(movement_checks=dict(model.moves), peak_width=model.peak)
    return result


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
