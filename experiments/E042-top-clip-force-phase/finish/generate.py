#!/usr/bin/env python3
"""Check the single exact reference-suffix repair; never run gameplay."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = 'experiments/E042-top-clip-force-phase/pipe/candidates/k2-restored-tie.fm2'
REFERENCE = 'movies/reference/happylee-smb-warps-1715M.fm2'
PINS = {PARENT: 'ca36c8214e8bd7cdf25437d030d5a7782ba978aae4670300850025f4f31d9543',
        REFERENCE: '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'}
EXPECTED = 'd2c38490696bedf91f4cb9fc4149c72bec68a7791a8fa184ec731cfbbade0701'


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def build():
    for name, digest in PINS.items():
        assert sha((ROOT / name).read_bytes()) == digest
    original = (ROOT / PARENT).read_bytes().splitlines(keepends=True)
    reference = [line for line in (ROOT / REFERENCE).read_bytes().splitlines(keepends=True)
                 if line.startswith(b'|')]
    indices = [i for i, line in enumerate(original) if line.startswith(b'|')]
    assert len(indices) == len(reference) == 17868
    output = list(original)
    changed = []
    for frame in range(7933, 17869):
        index = indices[frame - 1]
        before, ref = original[index].split(b'|'), reference[frame - 1].split(b'|')
        assert before[:2] == ref[:2] and before[3:] == ref[3:]
        assert before[1] == b'0'
        after = list(before)
        after[2] = ref[2]
        output[index] = b'|'.join(after)
        if output[index] != original[index]:
            changed.append(frame)
    assert len(changed) == 34 and min(changed) == 7933 and max(changed) <= 8000
    assert output[:indices[7932]] == original[:indices[7932]]
    assert all(output[indices[f-1]].split(b'|')[2] == reference[f-1].split(b'|')[2]
               for f in range(7933, 17869))
    data = b''.join(output)
    assert sha(data) == EXPECTED
    manifest = dict(experiment='E042', stage='finish', status='defined_not_run',
        explicit_new_histories=1, conditional_histories=0, parent=PARENT, reference=REFERENCE,
        source_pins=PINS, generator_sha256=sha(Path(__file__).read_bytes()),
        preserved_prefix_through=7932, reference_suffix_from=7933, changed_frames=changed,
        changed_rows=len(changed), input_rows=17868, movie_sha256=EXPECTED,
        candidate='candidates/k2-complete.fm2', original_start=True, limit=19000,
        baseline_displayed_finish=17868,
        scope='One deterministic controller-one suffix restoration. Every other byte is preserved; no emulator is invoked.')
    return {'candidates/k2-complete.fm2': data,
            'inputs.json': (json.dumps(manifest, indent=2) + '\n').encode()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    files = build()
    for name, raw in files.items():
        path = HERE / name
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open('xb') as stream:
                stream.write(raw)
        else:
            assert path.read_bytes() == raw
    print('E042 finish: one exact suffix splice,34 changed P1 rows; prefix and all other bytes preserved. No gameplay.')
