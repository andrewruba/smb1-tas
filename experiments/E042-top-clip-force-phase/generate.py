#!/usr/bin/env python3
"""Reconstruct/check nine fixed E042 input histories; never run gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2'
TRACED = 'experiments/E017-acceleration-physics/camera/candidates/recovery-hop-top.fm2'
PINS = {
    PARENT: 'd813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d',
    TRACED: 'c71812bafcd5e79428c1da5ef6f301c6374dc77555b6d99aac7d2accf1d649f4',
    'scripts/try_inputs.py': '75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d',
}
TARGET = {'0x075f': 7, '0x075c': 0, '0x0770': 1, '0x0772': 3,
          '0x000e': 8, '0x074e': 1, '0x0750': 48, '0x0751': 0}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2) + '\n').encode()


def compress(masks):
    result = []
    for frame, buttons in sorted(masks.items()):
        if result and result[-1]['buttons'] == buttons and result[-1]['frame'] + result[-1]['length'] == frame:
            result[-1]['length'] += 1
        else:
            result.append(dict(frame=frame, length=1, buttons=buttons))
    return result


def build():
    # Validate the executable dependency before importing its parsing helpers.
    for path, digest in PINS.items():
        assert sha((ROOT / path).read_bytes()) == digest, path
    spec = importlib.util.spec_from_file_location('e042_harness', ROOT / 'scripts/try_inputs.py')
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    raw, lines, indices, inputs = harness.read_movie(ROOT / PARENT)
    _, traced_lines, traced_indices, traced_inputs = harness.read_movie(ROOT / TRACED)
    assert len(inputs) == len(traced_inputs) == 17868
    assert lines[:indices[6773] + 1] == traced_lines[:traced_indices[6773] + 1]
    assert not any(row[0] for row in inputs[6756:8000])
    inherited = {}
    right_bit = harness.button_mask('R.......')
    for frame in range(6759, 6767):
        mask = lines[indices[frame - 1]].split(b'|')[2].decode('ascii')
        assert mask[0] == 'R' and inputs[frame - 1][1] & right_bit, frame
        inherited[frame] = mask
    families = [(f'k{k}', {frame: '.' + inherited[frame][1:]
                           for frame in range(6759, 6759 + k)}) for k in range(9)]
    trials = [dict(id=name, edits=compress(masks)) for name, masks in families]
    config = dict(branch_frame=6758, end_frame=8000, target=TARGET, trials=trials)
    harness.validate_config(config, inputs)
    movies = []
    for k, (trial, (_, masks)) in enumerate(zip(trials, families)):
        output = harness.edited_movie(lines, indices, trial)
        changed = output.splitlines(keepends=True)
        assert len(changed) == len(lines)
        allowed = {indices[frame - 1] for frame in masks}
        for index, (before, after) in enumerate(zip(lines, changed)):
            if index not in allowed:
                assert before == after, (trial['id'], index)
            else:
                a, b = before.split(b'|'), after.split(b'|')
                assert a[:2] == b[:2] and a[3:] == b[3:]
                assert a[2][:1] == b'R' and b[2][:1] == b'.' and a[2][1:] == b[2][1:]
        for frame, mask in masks.items():
            assert changed[indices[frame - 1]].split(b'|')[2] == mask.encode()
            assert harness.button_mask(mask) == inputs[frame - 1][1] & ~right_bit
        assert len(allowed) == k
        movies.append(dict(trial_id=trial['id'], k=k, sha256=sha(output),
                           changed_frames=list(masks), changed_input_rows=k))
    assert len(movies) == len({movie['sha256'] for movie in movies}) == 9
    assert movies[0]['sha256'] == PINS[PARENT] and trials[0]['edits'] == []
    manifest = dict(
        schema_version=1, experiment='E042', status='defined_not_run',
        parent=dict(path=PARENT, sha256=PINS[PARENT]),
        traced_parent=dict(path=TRACED, sha256=PINS[TRACED],
                           identical_original_start_bytes_through_frame=6774),
        branch_frame=6758, end_frame=8000, target=TARGET,
        explicit_entries=9, changed_entries=8, unchanged_control='k0',
        family=dict(k=list(range(9)), first_frame=6759, last_possible_edit_frame=6766,
                    operation='Remove only Right from consecutive frames 6759 through 6758+k'),
        inherited_inputs=inherited, source_pins=PINS,
        generator_sha256=sha(Path(__file__).read_bytes()),
        config_sha256=sha(encode(config)), movies=movies,
        preservation='Only the controller-one Right bit is removed on declared consecutive frames. Every other byte, including B/A/other directions, headers, commands, controller two, original-start prefix and inherited suffix, stays unchanged. No opposite-direction masks are normalized and no emulator is invoked.')
    return {'config.json': encode(config), 'inputs.json': encode(manifest)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Create absent generated files only')
    args = parser.parse_args()
    files = build()
    if args.write:
        assert all(not (HERE / name).exists() for name in files), '--write never overwrites generated files'
        for name, raw in files.items():
            with (HERE / name).open('xb') as output:
                output.write(raw)
    else:
        for name, raw in files.items():
            assert (HERE / name).read_bytes() == raw, name
    print('E042: nine unique full histories, traced prefix and Right-only edits checked; no emulator ran.')


if __name__ == '__main__':
    main()
