#!/usr/bin/env python3
"""Define/check four E042 ledge entries on two full histories; never run gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENTS = {
    'k1': ('experiments/E042-top-clip-force-phase/candidates/k1.fm2',
           'a62137b05baf428b6d53974312eed95eec0d6964a846fb83d4117d9ae2c0c513'),
    'k2': ('experiments/E042-top-clip-force-phase/candidates/k2.fm2',
           'a97811768f4aadf82853b3242191d481136126906bc102764d7121e9d4f51a92'),
}
PINS = {path: digest for path, digest in PARENTS.values()}
PINS['scripts/try_inputs.py'] = '75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d'
TARGET = {'0x075f': 7, '0x075c': 0, '0x0770': 1, '0x0772': 3,
          '0x000e': 8, '0x074e': 1, '0x0750': 48, '0x0751': 0}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(value):
    return (json.dumps(value, indent=2) + '\n').encode()


def build():
    # Pin the executable dependency before importing any of its helpers.
    for path, digest in PINS.items():
        assert sha((ROOT / path).read_bytes()) == digest, path
    spec = importlib.util.spec_from_file_location('e042_ledge_harness', ROOT / 'scripts/try_inputs.py')
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    files, configs, movies, parents = {}, [], [], []
    for family, (path, digest) in PARENTS.items():
        raw, lines, indices, inputs = harness.read_movie(ROOT / path)
        assert len(inputs) == 17868
        assert not any(row[0] for row in inputs[6948:8000])
        masks = {frame: lines[indices[frame - 1]].split(b'|')[2].decode('ascii')
                 for frame in (6951, 6952)}
        assert masks[6951][-1] == '.' and masks[6952][-1] == 'A'
        changed_masks = {6951: masks[6951][:-1] + 'A', 6952: masks[6952][:-1] + '.'}
        trials = [dict(id='noop', edits=[]), dict(id='a6951', edits=[
            dict(frame=frame, length=1, buttons=mask) for frame, mask in changed_masks.items()])]
        config = dict(branch_frame=6950, end_frame=8000, target=TARGET, trials=trials)
        harness.validate_config(config, inputs)
        config_path = f'configs/{family}.json'
        files[config_path] = encode(config)
        configs.append(dict(family=family, path=config_path, sha256=sha(files[config_path]),
                            parent=path, explicit_entries=2))
        parents.append(dict(family=family, path=path, sha256=digest, inherited_inputs=masks))
        for trial in trials:
            output = harness.edited_movie(lines, indices, trial)
            changed = output.splitlines(keepends=True)
            assert len(changed) == len(lines)
            frames = [] if trial['id'] == 'noop' else [6951, 6952]
            allowed = {indices[frame - 1] for frame in frames}
            for index, (before, after) in enumerate(zip(lines, changed)):
                if index not in allowed:
                    assert before == after, (family, trial['id'], index)
                else:
                    a, b = before.split(b'|'), after.split(b'|')
                    assert a[:2] == b[:2] and a[3:] == b[3:]
                    assert a[2][:-1] == b[2][:-1] and a[2][-1:] != b[2][-1:]
            for frame in frames:
                mask = changed[indices[frame - 1]].split(b'|')[2].decode('ascii')
                assert mask == changed_masks[frame]
                assert harness.button_mask(mask) ^ inputs[frame - 1][1] == harness.button_mask('.......A')
            if not frames:
                assert output == raw
            movies.append(dict(family=family, trial_id=trial['id'], sha256=sha(output),
                               changed_frames=frames, changed_input_rows=len(frames)))
    assert len(movies) == len({movie['sha256'] for movie in movies}) == 4
    manifest = dict(
        schema_version=1, experiment='E042-ledge-repair', status='defined_not_run',
        branch_frame=6950, end_frame=8000, target=TARGET,
        families=2, explicit_entries=4, changed_entries=2, unchanged_controls=2,
        repair='Move only the one-frame A pulse from 6952 to 6951 separately on each full parent history',
        source_pins=PINS, generator_sha256=sha(Path(__file__).read_bytes()),
        parents=parents, configs=configs, movies=movies,
        preservation='Only the controller-one A bit at 6951 and 6952 changes in each repair. Right, B, every other button, headers, commands, controller two, original-start prefix and all other rows remain byte-identical to that parent. Parent histories stay separate; no emulator is invoked.')
    files['inputs.json'] = encode(manifest)
    return files


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Create absent generated files only')
    args = parser.parse_args()
    files = build()
    if args.write:
        assert all(not (HERE / name).exists() for name in files), '--write never overwrites generated files'
        for name, raw in files.items():
            path = HERE / name
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as output:
                output.write(raw)
    else:
        for name, raw in files.items():
            assert (HERE / name).read_bytes() == raw, name
    print('E042 ledge: four unique full histories and A-only repair guards checked; no emulator ran.')


if __name__ == '__main__':
    main()
