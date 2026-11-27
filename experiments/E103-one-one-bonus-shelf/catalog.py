#!/usr/bin/env python3
"""Catalog the original NES coin-shelf trials and independent FCEUX replays."""
import csv
from collections import Counter
from hashlib import file_digest
import json
from pathlib import Path

from continue_shelf import SEEDS
from scout import OUT


HERE = Path(__file__).resolve().parent
EARLY = SEEDS['early'][0]
EXIT = 'early-m4h1l1-f733h2-original'
FIELDS = {
    'world': 0x75f, 'level': 0x75c, 'mode': 0x770, 'task': 0x772, 'engine': 0x0e,
    'area_type': 0x74e, 'area_pointer': 0x750, 'entrance_page': 0x751,
    'x_page': 0x6d, 'x': 0x86, 'x_sub': 0x400, 'y': 0xce, 'y_high': 0xb5,
    'state': 0x1d, 'x_speed': 0x57, 'x_absolute': 0x700, 'x_force': 0x705,
    'y_speed': 0x9f, 'facing': 0x33, 'moving': 0x45, 'collision': 0x490,
}


def digest(path):
    with path.open('rb') as stream:
        return file_digest(stream, 'sha256').hexdigest()


def rows(path):
    with path.open(newline='') as stream:
        yield from csv.DictReader(stream)


def native(name):
    path = OUT / f'{name}-001'
    report = json.loads((path / 'run.json').read_text())
    assert report['status'] == 'complete' and report['counters']['control_replays'] == 1
    for filename in ('milestones.csv', 'trace.csv'):
        assert digest(path / filename) == report['outputs_sha256'][filename]
    events = list(rows(path / 'milestones.csv'))
    if name == 'continuation':
        supports = [e for e in events if e['episode_id'] != 'baseline' and e['milestone_id'] == 'first_shelf']
        assert len(supports) == report['distinct_movie_count'] - 1 == 972
        for event in supports:
            label = event['episode_id'].split('-m', 1)[0]
            expected = SEEDS[label][1:]
            actual = tuple(int(event[k]) for k in ('frame', 'x', 'x_sub', 'speed', 'force', 'facing'))
            assert actual == expected, event['episode_id']
    breakdown = Counter((e['milestone_id'], int(e['frame'])) for e in events
                        if e['episode_id'] != 'baseline')
    milestone_counts = {}
    for (milestone, frame), count in sorted(breakdown.items()):
        milestone_counts.setdefault(milestone, {})[frame] = count
    return path, report, dict(source_commit=report['source']['commit'],
                              counters=report['counters'],
                              distinct_movies_with_baseline=report['distinct_movie_count'],
                              hashes_sha256=report['hashes_sha256'],
                              observation_hashes={n: report['outputs_sha256'][n] for n in
                                                  ('trace.csv', 'milestones.csv')},
                              changed_milestones=milestone_counts)


def compare(run, report, trial, playback, retained=None):
    path = OUT / playback
    validation = json.loads((path / 'validation.json').read_text())
    assert validation['status'] == 'complete'
    assert validation['hashes']['movie'] == report['candidate_sha256'][f'{trial}.fm2']
    if retained:
        assert validation['hashes']['movie'] == digest(retained)
    trace = path / 'trace.csv'
    assert digest(trace) == validation['trace_sha256']
    played = [dict((k, int(v)) for k, v in row.items()) for row in rows(trace)]
    measured = {r['frame']: r for r in played}
    comparisons = 0
    for row in rows(run / 'trace.csv'):
        if row['episode_id'] != trial:
            continue
        frame = int(row['frame'])
        ram = bytes.fromhex(row['ram_hex'])
        assert all(measured[frame][k] == ram[address] for k, address in FIELDS.items()), frame
        comparisons += len(FIELDS)
    assert comparisons
    return dict(checkpoints=first_events(played), compared_fields=comparisons,
                hashes=validation['hashes'], trace_sha256=validation['trace_sha256'])


def first_events(played):
    hits = {}
    for row in played:
        if row['engine'] == 8 and row['state'] == 0 and row['y'] == 128 and row['area_type'] == 2:
            hits.setdefault('shelf', checkpoint(row))
        if row['engine'] == 2 and row['y'] == 176 and row['area_pointer'] == 165:
            hits.setdefault('side_pipe', checkpoint(row))
        if row['mode'] == 1 and row['task'] == 3 and row['engine'] == 8 and row['world'] == 0:
            if row['level'] == 0 and row['area_type'] == 1:
                hits.setdefault('surface', checkpoint(row))
            if row['level'] == 1 and row['area_type'] == 2 and row['x_page'] == 0:
                hits.setdefault('playable_one_two', checkpoint(row))
    return hits


def checkpoint(row):
    return dict(frame=row['frame'], x=row['x_page'] * 256 + row['x'] + row['x_sub'] / 256,
                y=row['y'], speed=row['x_speed'], force=row['x_force'], state=row['state'])


def main():
    scout, initial_report, initial = native('scout')
    continuation, tested_report, tested = native('continuation')
    early = compare(scout, initial_report, EARLY, 'fceux-early-shelf-001')
    exit_trial = compare(continuation, tested_report, EXIT, 'fceux-early-exit-002',
                         HERE / 'candidates/early-shelf-side-pipe.fm2')
    assert early['checkpoints']['shelf']['frame'] == 706
    assert early['checkpoints']['shelf']['x'] == 57.75
    assert exit_trial['checkpoints']['side_pipe']['frame'] == 767
    assert exit_trial['checkpoints']['surface']['frame'] == 1049
    assert 'playable_one_two' not in exit_trial['checkpoints']
    assert initial['changed_milestones']['first_shelf'][706] == 11
    assert tested['changed_milestones']['exit'] == {767: 6, 768: 6, 769: 13}
    assert 'clear_753' not in tested['changed_milestones']
    print(json.dumps(dict(scout=initial, continuation=tested,
                          fceux=dict(early_shelf=early, early_shelf_with_exit=exit_trial)), indent=2))


if __name__ == '__main__':
    main()
