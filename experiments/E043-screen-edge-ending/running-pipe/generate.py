#!/usr/bin/env python3
"""Reconstruct four fixed running-pipe histories without gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'


def digest(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return (json.dumps(value, indent=2) + '\n').encode()


def harness():
    spec = importlib.util.spec_from_file_location('e043_pipe_harness', ROOT/'scripts/try_inputs.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build():
    h = harness()
    raw, lines, indices, inputs = h.read_movie(ROOT/PARENT)
    assert digest(raw) == PARENT_SHA and len(inputs) == 17868
    assert not any(row[0] for row in inputs[4796:4900])
    trials = [dict(id='noop', edits=[])]
    for jump in (4807, 4808, 4809):
        edits = []
        for frame in range(4798, 4901):
            old = lines[indices[frame-1]].split(b'|')[2].decode()
            pad = list(old)
            left = frame in (jump-1, jump+17)
            neutral = jump+18 <= frame <= jump+32
            pad[0] = '.' if left or neutral else 'R'
            pad[1] = 'L' if left else '.'
            pad[6] = 'B'
            pad[7] = 'A' if jump <= frame <= jump+10 else '.'
            pad = ''.join(pad)
            if pad == old:
                continue
            if edits and edits[-1]['buttons'] == pad and edits[-1]['frame']+edits[-1]['length'] == frame:
                edits[-1]['length'] += 1
            else:
                edits.append(dict(frame=frame, length=1, buttons=pad))
        trials.append(dict(id=f'jump-{jump}', edits=edits))
    config = dict(branch_frame=4797, end_frame=4900, trials=trials)
    h.validate_config(config, inputs)
    movies = []
    for trial in trials:
        movie = h.edited_movie(lines, indices, trial)
        after = movie.splitlines(keepends=True)
        assert len(after) == len(lines)
        allowed = set(indices[4797:4900]) if trial['id'] != 'noop' else set()
        for i, (a, b) in enumerate(zip(lines, after)):
            if i not in allowed:
                assert a == b
            else:
                aa, bb = a.split(b'|'), b.split(b'|')
                assert aa[:2] == bb[:2] and aa[3:] == bb[3:]
                assert aa[2][2:6] == bb[2][2:6]
        if trial['id'] == 'noop':
            assert movie == raw
        else:
            jump = int(trial['id'].split('-')[1])
            for frame in range(4798, 4901):
                pad = after[indices[frame-1]].split(b'|')[2].decode()
                expected = '.L' if frame in (jump-1, jump+17) else '..' if jump+18 <= frame <= jump+32 else 'R.'
                assert pad[:2] == expected and pad[6] == 'B'
                assert pad[7] == ('A' if jump <= frame <= jump+10 else '.')
        movies.append(dict(trial_id=trial['id'], sha256=digest(movie)))
    assert len(set(row['sha256'] for row in movies)) == 4
    manifest = dict(id='E043', arm='running-pipe', status='defined_not_run',
                    parent=dict(path=PARENT, sha256=PARENT_SHA), branch_frame=4797,
                    mutation_first=4798, mutation_last=4900, end_frame=4900,
                    explicit_entries=4, unique_histories=4, conditional_entries=0,
                    generator_sha256=digest(Path(__file__).read_bytes()),
                    config_sha256=digest(encode(config)), movies=movies)
    return {'config.json': encode(config), 'inputs.json': encode(manifest)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, raw in build().items():
        if args.write:
            assert not (HERE/name).exists()
            (HERE/name).write_bytes(raw)
        else:
            assert (HERE/name).read_bytes() == raw, name
    print('Four exact full movies, original prefix/suffix and controller/reset preservation checked; no gameplay.')
