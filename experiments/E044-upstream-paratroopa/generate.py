#!/usr/bin/env python3
"""Define four exact input histories; this module never executes gameplay."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
TARGET = {'0x075f': 7, '0x075c': 3, '0x0770': 1, '0x0772': 3, '0x000e': 8,
          '0x074e': 3, '0x0750': 101, '0x0751': 12, '0x006d': 12}


def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return (json.dumps(value, indent=2) + '\n').encode()


def harness():
    spec = importlib.util.spec_from_file_location('e044_harness', ROOT/'scripts/try_inputs.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build():
    h = harness()
    raw, lines, indices, inputs = h.read_movie(ROOT/PARENT)
    assert sha(raw) == PARENT_SHA and len(inputs) == 17868
    assert not any(row[0] for row in inputs[16036:16420])
    pads = [lines[i].split(b'|')[2].decode() for i in indices]
    assert [pads[f-1] for f in range(16037, 16044)] == [
        'R......A', 'R......A', 'R......A', '.......A',
        '........', '........', '........']
    trials = [dict(id='noop', edits=[])]
    for extension in (1, 2, 3):
        trials.append(dict(id=f'hold-{4+extension}', edits=[
            dict(frame=16041, length=extension, buttons='.......A')]))
    config = dict(branch_frame=16036, end_frame=16420, target=TARGET, trials=trials)
    h.validate_config(config, inputs)
    movies = []
    for trial in trials:
        movie = h.edited_movie(lines, indices, trial)
        after = movie.splitlines(keepends=True)
        extension = int(trial['id'].split('-')[1])-4 if trial['edits'] else 0
        changed = set(indices[16040:16040+extension])
        assert len(after) == len(lines)
        for i, (before, new) in enumerate(zip(lines, after)):
            if i not in changed:
                assert before == new
            else:
                a, b = before.split(b'|'), new.split(b'|')
                assert a[:2] == b[:2] and a[3:] == b[3:]
                assert a[2][:7] == b[2][:7] and a[2][7:] == b'.' and b[2][7:] == b'A'
        movies.append(dict(trial_id=trial['id'], added_a_frames=list(range(16041,16041+extension)),
                           sha256=sha(movie)))
    assert len({r['sha256'] for r in movies}) == 4
    manifest = dict(id='E044', status='defined_not_run', parent=PARENT, parent_sha256=PARENT_SHA,
                    branch_frame=16036, mutation_first=16041, mutation_last=16043, end_frame=16420,
                    explicit_entries=4, changed_histories=3, conditional_entries=0,
                    generator_sha256=sha(Path(__file__).read_bytes()),
                    config_sha256=sha(encode(config)), movies=movies)
    return {'config.json': encode(config), 'inputs.json': encode(manifest)}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for name, data in build().items():
        path = HERE/name
        if args.write:
            assert not path.exists()
            path.write_bytes(data)
        else:
            assert path.read_bytes() == data, name
    print('Four exact histories checked; only A16041–16043 may differ; no gameplay.')
