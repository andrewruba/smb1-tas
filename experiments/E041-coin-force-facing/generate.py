#!/usr/bin/env python3
"""Reconstruct/check six fixed E041 controller entries; never run gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'experiments/E026-collision-discovery/candidates/priornone-j6767-h2-inherit.fm2'
PINS = {
    PARENT: '5cc98284fb6552b4de538895721c8603d017afe84895f0c0b2a14bcd6fc5559c',
    'movies/reference/happylee-smb-warps-1715M.fm2': '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b',
    'scripts/try_inputs.py': '75d9d4a74ad4610b428e642c2b551e910afe7cafaafb327d30c387209f45078d',
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def encode(obj):
    return (json.dumps(obj, indent=2) + '\n').encode()


def edits(masks):
    result = []
    for frame, buttons in sorted(masks.items()):
        if result and result[-1]['buttons'] == buttons and result[-1]['frame'] + result[-1]['length'] == frame:
            result[-1]['length'] += 1
        else:
            result.append(dict(frame=frame, length=1, buttons=buttons))
    return result


def build():
    for path, digest in PINS.items():
        assert sha((ROOT / path).read_bytes()) == digest, path
    spec = importlib.util.spec_from_file_location('e041_harness', ROOT / 'scripts/try_inputs.py')
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    raw, lines, indices, inputs = harness.read_movie(ROOT / PARENT)
    _, reference_lines, reference_indices, _ = harness.read_movie(ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2')
    assert len(inputs) == 17868
    assert [lines[i] for i in indices[:6758]] == [reference_lines[i] for i in reference_indices[:6758]]
    # Exact inherited masks on every setup row touched or preserved deliberately.
    inherited = {6759:'........',6761:'.......A',6765:'........',6766:'........',
                 6767:'.......A',6768:'.......A',6769:'........',6770:'R.....B.',
                 **{f:'R.......' for f in range(6771,6775)},
                 **{f:'........' for f in range(6775,6786)},6786:'.L......',
                 **{f:'........' for f in range(6787,6792)}}
    for frame, mask in inherited.items():
        assert inputs[frame-1][1] == harness.button_mask(mask), frame
    repair = {6786:'........',6787:'.L......',6788:'........',6789:'R.......',6790:'.......A'}
    old_repair = {**repair,6789:'........'}
    force = {6759:'R.......'}
    facing = {6766:'R.....B.',6767:'.L.....A',6768:'.L.....A',6769:'.L......'}
    families = [
        ('base-coin', {}),
        ('old-best-repair', old_repair),
        ('late-right-control', repair),
        ('force-only', {**force,**repair}),
        ('facing-only', {**facing,**repair}),
        ('combined', {**force,**facing,**repair}),
    ]
    trials = [dict(id=name, edits=edits(masks)) for name,masks in families]
    config = dict(branch_frame=6758,end_frame=6791,trials=trials)
    harness.validate_config(config, inputs)
    movies = []
    for trial, (_, masks) in zip(trials, families):
        output = harness.edited_movie(lines, indices, trial)
        changed = output.splitlines(keepends=True)
        assert len(changed) == len(lines)
        allowed = {indices[f-1] for f in masks}
        actual_frames = []
        for index,(before,after) in enumerate(zip(lines,changed)):
            if index not in allowed:
                assert before == after, (trial['id'],index)
            else:
                a,b = before.split(b'|'),after.split(b'|')
                assert a[:2] == b[:2] and a[3:] == b[3:]
        for frame,mask in masks.items():
            assert changed[indices[frame-1]].split(b'|')[2] == mask.encode()
            if changed[indices[frame-1]] != lines[indices[frame-1]]:
                actual_frames.append(frame)
        movies.append(dict(trial_id=trial['id'],sha256=sha(output),changed_frames=actual_frames,
                           changed_input_rows=len(actual_frames)))
    assert len(movies) == len({m['sha256'] for m in movies}) == 6
    assert movies[0]['sha256'] == PINS[PARENT]
    manifest = dict(schema_version=1,experiment='E041',status='defined_not_run',
        parent=dict(path=PARENT,sha256=PINS[PARENT],same_r000_input_prefix_through=6758),
        branch_frame=6758,end_frame=6791,explicit_entries=6,changed_entries=5,
        automatic_harness_controls=2,automatic_observer_controls=2,
        conditional_entries=0,source_pins=PINS,generator_sha256=sha(Path(__file__).read_bytes()),
        config_sha256=sha(encode(config)),movies=movies,
        preservation='Only declared controller-one masks change. Headers, commands, controller two, original-start prefix and inherited suffix remain byte-identical to the E026 parent. Opposite-direction masks are never normalized.')
    return {'config.json':encode(config),'inputs.json':encode(manifest)}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Create absent generated files only')
    args=parser.parse_args()
    files=build()
    if args.write:
        assert all(not (HERE/name).exists() for name in files)
        for name,raw in files.items():
            with (HERE/name).open('xb') as out:
                out.write(raw)
    else:
        for name,raw in files.items():
            assert (HERE/name).read_bytes()==raw,name
    print('E041: six exact unique full histories and input preservation checked; no emulator ran.')


if __name__=='__main__':
    main()
