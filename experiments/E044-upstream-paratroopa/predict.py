#!/usr/bin/env python3
"""Read-only vertical arithmetic, not an emulator or a gameplay result."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TRACE = 'local/experiments/E017/physics-baseline-001/trace.csv'


def trajectory(hold):
    # InitJS index4: speed -5, fraction/dummy 0, forces40/144; origin Y144.
    y, speed, fraction, dummy, force = 144, -5, 0, 0, 40
    result = {}
    for frame in range(16037, 16070):
        if speed >= 0 or (frame >= 16037+hold and 144-y >= 1):
            force = 144
        carry, dummy = divmod(dummy+fraction, 256)
        y += speed+carry
        carry, fraction = divmod(fraction+force, 256)
        speed += carry
        if speed >= 4 and fraction >= 128:
            speed, fraction = 4, 0
        result[frame] = dict(y=y, y_speed=speed % 256, y_fraction=fraction,
                             y_dummy=dummy, vertical_force=force)
    return result


def check():
    with (ROOT/TRACE).open() as f:
        observed = {int(r['frame']): r for r in csv.DictReader(f)}
    base = trajectory(4)
    for frame, fields in base.items():
        for field, value in fields.items():
            assert int(observed[frame][field]) == value, (frame, field, value, observed[frame][field])
    predicted = {str(hold): trajectory(hold)[16069] for hold in (5, 6, 7)}
    assert predicted['5']['y'] == 168
    return dict(status='source_arithmetic_only_not_gameplay', baseline_frames=33,
                baseline_fields=165, frame=16069, changed_hold_predictions=predicted,
                limit='Ignores changed enemy/background contacts. Only actual replay can establish the first or chained stomp.')


if __name__ == '__main__':
    import json
    print(json.dumps(check(), indent=2))
