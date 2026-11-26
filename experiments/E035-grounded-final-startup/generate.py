#!/usr/bin/env python3
"""Finite grounded run/facing pulses from the final-room entrance."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'


def compress(masks):
    result = []
    for frame, mask in sorted(masks.items()):
        if result and result[-1]['buttons'] == mask and result[-1]['frame'] + result[-1]['length'] == frame:
            result[-1]['length'] += 1
        else:
            result.append(dict(frame=frame, length=1, buttons=mask))
    return result


def build():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA
    trials = [dict(id='inherited-noop', edits=[])]
    patterns = {'lr-rb': ['RL......', 'R.....B.'],
                'lr-rb-rb': ['RL......', 'R.....B.', 'R.....B.'],
                'l-rb': ['.L......', 'R.....B.']}
    steady = {f: 'R.....B.' for f in range(17590, 17627)}
    steady[17590] = 'RL......'
    trials.append(dict(id='ground-steady-rb', edits=compress(steady)))
    for start in range(17598, 17605):
        for name, pattern in patterns.items():
            for hop in [None] + list(range(start + 2, start + 13)):
                masks = dict(steady)
                for frame in range(start, 17627):
                    masks[frame] = pattern[(frame-start) % len(pattern)]
                if hop is not None:
                    for frame in range(hop, 17627):
                        masks[frame] = 'R......A' if frame == hop else 'R.......'
                trials.append(dict(id=f'{name}-s{start}-j{hop or 0}', edits=compress(masks)))
    assert len(trials) == 254
    return dict(branch_frame=17589, end_frame=17950,
                target={'0x075f': 7, '0x075c': 3, '0x0770': 2, '0x0772': 0}, trials=trials)


def main():
    spec = importlib.util.spec_from_file_location('h', ROOT / 'scripts/try_inputs.py')
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    _, lines, indices, inputs = h.read_movie(PARENT)
    config = build()
    h.validate_config(config, inputs)
    hashes = {t['id']: hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in config['trials']}
    blob = (json.dumps(config, indent=2) + '\n').encode()
    plan = dict(parent=str(PARENT.relative_to(ROOT)), parent_sha256=PARENT_SHA,
                entries=len(hashes), unique_movies=len(set(hashes.values())),
                config_sha256=hashlib.sha256(blob).hexdigest(), candidate_sha256=hashes,
                continuation_ceiling=256)
    for name, data in [('ground.json', blob), ('plan.json', (json.dumps(plan, indent=2)+'\n').encode())]:
        path = HERE / name
        if path.exists():
            assert path.read_bytes() == data, name
        else:
            path.write_bytes(data)
    print(f'{len(hashes)} entries, {len(set(hashes.values()))} distinct movies')


if __name__ == '__main__':
    main()
