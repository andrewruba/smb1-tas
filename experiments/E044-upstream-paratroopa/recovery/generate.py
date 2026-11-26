#!/usr/bin/env python3
"""Reconstruct the finite E044 recovery definition without running gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = 'experiments/E044-upstream-paratroopa/candidates/hold-5.fm2'
PARENT_SHA = 'a926a2d945e45865c9a21b77a3f1bbae2264c98d866dc644a48e902cd40421c8'
R000 = 'movies/reference/happylee-smb-warps-1715M.fm2'
R000_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
BRANCH, MUTATION_END, END = 16085, 16133, 16420
STARTS = tuple(range(16087, 16092))
HOLDS = (6, 8, 10, 12, 16, 24)
TARGET = {'0x075f': 7, '0x075c': 3, '0x0770': 1, '0x0772': 3,
          '0x000e': 8, '0x074e': 3, '0x0750': 101, '0x0751': 12, '0x006d': 12}


def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return (json.dumps(value, indent=2)+'\n').encode()


def harness():
    spec = importlib.util.spec_from_file_location('e044_recovery_harness', ROOT/'scripts/try_inputs.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build():
    h = harness()
    raw, lines, indices, inputs = h.read_movie(ROOT/PARENT)
    original, original_lines, original_indices, _ = h.read_movie(ROOT/R000)
    assert sha(raw) == PARENT_SHA and sha(original) == R000_SHA
    assert len(inputs) == 17868 and indices == original_indices
    assert len(lines) == len(original_lines)
    differences = [i for i,(a,b) in enumerate(zip(lines, original_lines)) if a != b]
    assert differences == [indices[16040]], differences
    before, after = original_lines[indices[16040]].split(b'|'), lines[indices[16040]].split(b'|')
    assert before[:2] == after[:2] and before[3:] == after[3:]
    assert before[2] == b'........' and after[2] == b'.......A'
    assert not any(row[0] for row in inputs[BRANCH:END])
    trials = [dict(id='noop', edits=[])]
    specifications = [('noop', None, None)]
    for start in STARTS:
        for hold in HOLDS:
            edits = []
            for frame in range(BRANCH+1, MUTATION_END+1):
                pad = list(lines[indices[frame-1]].split(b'|')[2].decode())
                pad[0], pad[1], pad[6], pad[7] = 'R', '.', 'B', 'A' if start <= frame < start+hold else '.'
                buttons = ''.join(pad)
                if edits and edits[-1]['buttons'] == buttons:
                    edits[-1]['length'] += 1
                else:
                    edits.append(dict(frame=frame, length=1, buttons=buttons))
            name = f'jump-{start}-h{hold}'
            trials.append(dict(id=name, edits=edits))
            specifications.append((name, start, hold))
    config = dict(branch_frame=BRANCH, end_frame=END, target=TARGET, trials=trials)
    h.validate_config(config, inputs)
    movies = []
    for trial, (name,start,hold) in zip(trials, specifications):
        movie = h.edited_movie(lines, indices, trial)
        after_lines = movie.splitlines(keepends=True)
        assert len(after_lines) == len(lines)
        editable = {indices[f-1]: f for f in range(BRANCH+1, MUTATION_END+1)} if start else {}
        changed = []
        for i,(a,b) in enumerate(zip(lines,after_lines)):
            if i not in editable:
                assert a == b, (name,i)
                continue
            aa, bb = a.split(b'|'), b.split(b'|')
            assert aa[:2] == bb[:2] and aa[3:] == bb[3:]
            assert aa[2][2:6] == bb[2][2:6]  # Down, Up, Start, Select.
            f = editable[i]
            assert bb[2][0:2] == b'R.' and bb[2][6:7] == b'B'
            assert bb[2][7:8] == (b'A' if start <= f < start+hold else b'.')
            if a != b: changed.append(f)
        movies.append(dict(trial_id=name, jump=start, hold=hold, changed_frames=changed, sha256=sha(movie)))
    assert len(trials) == len({m['sha256'] for m in movies}) == 31
    manifest = dict(id='E044', stage='recovery', status='defined_not_run',
                    parent=PARENT, parent_sha256=PARENT_SHA,
                    branch_frame=BRANCH, mutation_first=BRANCH+1, mutation_last=MUTATION_END,
                    end_frame=END, explicit_entries=31, changed_histories=30, conditional_entries=0,
                    generator_sha256=sha(Path(__file__).read_bytes()), config_sha256=sha(encode(config)), movies=movies)
    return {'config.json': encode(config), 'inputs.json': encode(manifest)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    generated = build()
    if args.write:
        assert all(not (HERE/name).exists() for name in generated)
        for name,raw in generated.items():
            (HERE/name).write_bytes(raw)
    else:
        for name,raw in generated.items():
            assert (HERE/name).read_bytes() == raw, name
    print('E044 recovery: 31 exact histories, original-start preservation and fixed bounds pass; no gameplay.')
