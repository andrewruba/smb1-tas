#!/usr/bin/env python3
"""Finite collision-free horizontal water relaxation; never runs an emulator.

Grounding before filtering and state at physics are freely selectable. This
admits histories that no actual vertical trajectory can realize. An upper bound
is consequently conditional on the modeled collision-free horizontal writers.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FIRST, LAST = 16720, 16760
MAX_STATES = 200_000
MAX_TRANSITIONS = 20_000_000
FIELDS = ('speed', 'force', 'abs_speed', 'facing', 'moving', 'running_speed')
WATCH = dict(speed=0x57, force=0x705, abs_speed=0x700, facing=0x33,
             moving=0x45, running_speed=0x703)
# A is eliminated only because the relaxation freely supplies its state effect.
# Up and B are equivalent for this horizontal calculation; B represents either.
MASKS = tuple(lr | down | extra for lr in range(4)
              for down in (0, 4) for extra in (0, 64))
CHOICES = tuple((mask, filter_ground, physics_ground) for mask in MASKS
                for filter_ground in (False, True) for physics_ground in (False, True))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def signed(n):
    return n if n < 128 else n - 256


def step(key, raw, filter_ground, physics_ground, collision=255):
    """One source-ordered horizontal update, with exact byte arithmetic."""
    speed, force, absolute, facing, moving, running = key
    lr = raw & 3
    if filter_ground and raw & 4 and lr:
        lr = 0
    # X_Physics: AreaType is fixed to water, and engine is normal control.
    if physics_ground:
        cap = 16
        friction = 208 if running or absolute >= 33 else 152
    elif absolute >= 25:
        cap, friction = 40, 228
    else:
        cap = 24
        friction = 208 if running or absolute >= 33 else 152
    if facing != moving:
        friction *= 2
    # Both the ground and swimming dispatches call GetPlayerAnimSpeed.
    if absolute >= 28:
        running = absolute
    elif raw & 127:
        if raw & 3 == moving:
            running = 0
        elif absolute < 11:
            moving = facing
            speed = force = 0
    if lr:
        facing = lr
    if physics_ground or lr:
        effective = lr & collision
        add = bool(effective & 1) if effective else bool(speed & 128)
        if speed or effective:
            combined = force + (friction if add else -friction)
            speed = (speed + combined // 256) & 255
            force = combined & 255
            if add:
                # CMP MaximumRightSpeed / BMI, not a host unsigned comparison.
                if not (speed - cap) & 128:
                    speed = cap
            elif (speed - ((-cap) & 255)) & 128:
                speed = (-cap) & 255
        absolute = abs(signed(speed))
    # ChkMoveDir preserves the old value only when integer speed is zero.
    if speed:
        moving = 2 if speed & 128 else 1
    return (speed, force, absolute, facing, moving, running), signed(speed) * 16, {
        'friction_hi': friction // 256, 'friction_lo': friction & 255,
        'max_left': (-cap) & 255, 'max_right': cap,
    }


def initial():
    path = ROOT/'local/experiments/E030/startup-observed-001/branch-ram.hex'
    ram = bytes.fromhex(path.read_text().strip())
    assert len(ram) == 2048
    key = tuple(ram[WATCH[k]] for k in FIELDS)
    assert key == (0, 0, 0, 1, 0, 0)
    assert ram[0x1d] == 0 and ram[0x490] == 255
    position = (ram[0x6d] * 256 + ram[0x86]) * 256 + ram[0x400]
    assert position == 56 * 256
    return key, position


def search(out):
    out.mkdir(parents=True, exist_ok=False)
    key, position = initial()
    frontier = {key: (position, b'')}
    # Position never feeds these horizontal branches. A greater exact X
    # dominates a lesser X with the same key, regardless of its fraction.
    cache, evaluations, expansions = {}, 0, 0
    rows, witnesses = [], {}
    baseline = {}
    source = ROOT/'local/experiments/E030/startup-observed-001/checkpoints.csv'
    with source.open() as f:
        for r in csv.DictReader(f):
            if r['trial_id'] == 'baseline' and FIRST <= int(r['frame']) <= LAST:
                baseline[int(r['frame'])] = (int(r['xpage']) * 256 + int(r['x'])) * 256 + int(r['xsub'])
    status = 'complete'
    for frame in range(FIRST, LAST + 1):
        following = {}
        for key, (position, path) in frontier.items():
            if key not in cache:
                options = {}
                for choice_id, choice in enumerate(CHOICES):
                    evaluations += 1
                    nxt, delta, _ = step(key, *choice)
                    options.setdefault((nxt, delta), choice_id)
                cache[key] = tuple((nxt, delta, cid) for (nxt, delta), cid in options.items())
            for nxt, delta, cid in cache[key]:
                expansions += 1
                if expansions > MAX_TRANSITIONS:
                    status = 'case_limit'; break
                new_x = position + delta
                if nxt not in following or new_x > following[nxt][0]:
                    following[nxt] = (new_x, path + bytes([cid]))
            if status != 'complete': break
        if status != 'complete': break
        if len(following) > MAX_STATES:
            status = 'state_limit'; break
        frontier = following
        winner, (best, path) = max(frontier.items(), key=lambda item: item[1][0])
        rows.append(dict(frame=frame, states=len(frontier), upper_x_ticks=best,
                         baseline_x_ticks=baseline[frame], lead_ticks=best-baseline[frame]))
        witnesses[str(frame)] = dict(state=dict(zip(FIELDS, winner)),
            x_ticks=best, choices=[dict(frame=FIRST+i, raw_mask=CHOICES[c][0],
                filter_ground=CHOICES[c][1], physics_ground=CHOICES[c][2]) for i,c in enumerate(path)])
    with (out/'bounds.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)
    (out/'witnesses.json').write_text(json.dumps(witnesses, indent=2)+'\n')
    report = dict(status=status, first=FIRST, requested_last=LAST, completed_last=rows[-1]['frame'],
        per_frame_state_limit=MAX_STATES, expansion_limit=MAX_TRANSITIONS,
        expanded_transitions=expansions, raw_transition_evaluations=evaluations,
        cached_states=len(cache), controller_classes=len(MASKS), relaxed_choices=len(CHOICES),
        maximum_lead_ticks=max(r['lead_ticks'] for r in rows), model_sha256=sha(Path(__file__)),
        source_trace_sha256=sha(source), branch_ram_sha256=sha(ROOT/'local/experiments/E030/startup-observed-001/branch-ram.hex'),
        scope='Collision-free water horizontal relaxation only; freely selected filter/physics ground states. No geometric or global optimality claim.',
        outputs_sha256={name: sha(out/name) for name in ('bounds.csv','witnesses.json')})
    (out/'model.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    search(args.out.resolve())
