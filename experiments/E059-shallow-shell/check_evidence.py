#!/usr/bin/env python3
"""Read retained E059 evidence; never launch an emulator or change game state."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def main():
    evidence = json.loads((HERE / 'evidence.json').read_text())
    for name, digest in evidence['hashes_sha256'].items():
        assert sha(ROOT / name) == digest, name
    movies, episodes, updates, controls, comparisons = set(), 0, 0, 0, 0
    native = {}
    for arm in ('pilot', 'phase', 'recovery'):
        path = ROOT / f'local/experiments/E059/{arm}-001'
        run = json.loads((path / 'run.json').read_text())
        assert run['status'] == 'complete' and not run['source']['dirty']
        for name, digest in run['outputs_sha256'].items():
            assert sha(path / name) == digest, (arm, name)
        for name, digest in run['candidate_sha256'].items():
            assert sha(path / 'candidates' / name) == digest
            movies.add(digest)
        count = run['counters']
        episodes += count['episodes']; updates += count['emulated_frames']
        controls += count['control_replays']; comparisons += count['comparison_frames']
        trace = {}
        for row in rows(path / 'trace.csv'):
            key = row['episode_id'], int(row['frame'])
            assert key not in trace
            trace[key] = bytes.fromhex(row['ram_hex'])
            assert len(trace[key]) == 2048
        native[arm] = trace
    assert (episodes, updates, controls, comparisons) == (48, 42194, 3, 359)
    assert len(movies) == evidence['distinct_native_movies']

    # The Y193 state4 observation is transient, not a qualifying suspension.
    a = native['pilot']['early1-left8', 12107]
    b = native['pilot']['early1-left8', 12108]
    assert (a[0x22], a[0xd3], b[0x22], b[0xd3]) == (4, 193, 2, 197)

    directory = ROOT / 'local/experiments/E059/fceux-right-001'
    report = json.loads((directory / 'run.json').read_text())
    start = json.loads((directory / 'start.json').read_text())
    assert report['status'] == 'complete' and report['actual_completed_frames_verified']
    assert report['actual_completed_frames'] == 12160 and report['trace_rows'] == 156
    assert start['original_start'] and not start['source']['dirty']
    assert report['start_sha256'] == sha(directory / 'start.json')
    for name, digest in report['outputs_sha256'].items():
        assert sha(directory / name) == digest
    spec = importlib.util.spec_from_file_location('e059_verify', HERE / 'verify.py')
    verifier = importlib.util.module_from_spec(spec); spec.loader.exec_module(verifier)
    _, movie, _, overlap, inputs = verifier.check()
    assert report['decoded_comparison'] == {'frames': 53, 'fields': 72, 'values': 3816, 'match': True}
    # Recheck completed-frame ownership without rewriting archived output files.
    sequence = rows(directory / 'sequence.csv')
    assert [int(r['sequence']) for r in sequence] == list(range(1, len(sequence)+1))
    active, completed = None, []
    for row in sequence:
        if row['kind'] == 'before':
            assert active is None
            active = int(row['owner'])
        elif row['kind'] == 'after':
            assert active == int(row['owner'])
            completed.append((int(row['emulator_counter']), active))
            active = None
    assert active is None and [f for f, _ in completed] == list(range(1, 12161))
    owners = dict(completed)
    for row in rows(directory / 'trace.csv'):
        assert int(row['owner']) == owners[int(row['frame'])]
    observed = {int(row['frame']): bytes.fromhex(row['ram_hex'])
                for row in rows(directory / 'trace.csv')}
    assert sha(movie) == evidence['selected_movie_sha256']
    for frame in range(12038, 12161):
        source = (native['phase']['early-left10-tail8', frame] if frame <= 12107
                  else native['recovery']['left10-jump12125-h8', frame])
        assert observed[frame] == source, ('cross-core RAM mismatch', frame)
    # Confirm the decisive state sequence in original-start FCEUX evidence.
    for frame in range(12107, 12123):
        ram = observed[frame]
        assert (ram[0x13], ram[0x1a], ram[0x22], ram[0xba], ram[0xd3], ram[0x747]) == (1, 0, 4, 1, 194, 0)
    for frame in range(12123, 12161):
        ram = observed[frame]
        assert (ram[0x13], ram[0x1a], ram[0x22], ram[0xd3], ram[0x4a], ram[0x5c]) == (1, 0, 132, 194, 1, 48)
        x = (ram[0x72]*256 + ram[0x8b])*256 + ram[0x405]
        initial = observed[12122]
        initial_x = (initial[0x72]*256 + initial[0x8b])*256 + initial[0x405]
        assert x == initial_x + 3*256*(frame-12122)
    for frame, height in ((12124, 176), (12147, 144)):
        ram = observed[frame]
        assert (ram[0xe], ram[0xb5], ram[0xce], ram[0x1d]) == (8, 1, height, 0)
    assert not any(row['milestone_id'] == 'shell_restop'
                   for row in rows(ROOT / 'local/experiments/E059/recovery-001/milestones.csv'))
    for checkpoint in evidence['fceux_checkpoints']:
        assert bytes.fromhex(checkpoint['ram_hex']) == observed[checkpoint['frame']]
    print(f'E059: {episodes} native histories, {updates} updates, {len(movies)} movies; '
          'original-start FCEUX16-frame suspension/right kick/recovery; '
          '123 full-RAM cross-core pairs; no recontact or timing gain.')


if __name__ == '__main__':
    main()
