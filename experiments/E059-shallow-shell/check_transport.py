#!/usr/bin/env python3
"""Verify the appended transport-screening evidence without gameplay or writes."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def main():
    evidence = json.loads((HERE / 'transport-evidence.json').read_text())
    for path, digest in evidence['hashes_sha256'].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest, path
    directory = ROOT / 'local/experiments/E059/transport-001'
    report = json.loads((directory / 'run.json').read_text())
    assert report['status'] == 'complete' and not report['source']['dirty']
    assert report['source']['commit'] == evidence['source_commit']
    assert report['counters'] == evidence['counts']
    assert (report['counters']['episodes'], report['counters']['emulated_frames'],
            report['counters']['comparison_frames']) == (19, 15607, 173)
    for path, digest in report['outputs_sha256'].items():
        assert hashlib.sha256((directory / path).read_bytes()).hexdigest() == digest
    with (directory / 'episodes.csv').open() as stream:
        episodes = {r['episode_id']: r for r in csv.DictReader(stream)}
    with (directory / 'milestones.csv').open() as stream:
        events = list(csv.DictReader(stream))
    assert sum(r['milestone_id'] == 'next_ground' for r in events) == 7
    assert not any(r['milestone_id'] in ('late_five_slots', 'final_para3', 'shell_and_para3') for r in events)
    living = []
    for summary in evidence['summaries']:
        row = episodes[summary['episode']]; ram = bytes.fromhex(row['terminal_ram_hex'])
        assert summary['first_failure'] == (row['history_terminal_failure_frame'] or None)
        assert (summary['engine'], summary['y_high'], summary['y'], summary['raw_speed']) == (
            ram[0xe], ram[0xb5], ram[0xce], ram[0x57])
        assert summary['x_fixed256'] == (ram[0x6d]*256 + ram[0x86])*256 + ram[0x400]
        assert summary['camera'] == ram[0x71a]*256 + ram[0x71c]
        assert summary['slot4'] == dict(flag=ram[0x13], id=ram[0x1a], state=ram[0x22],
                                       x=ram[0x72]*256 + ram[0x8b], y=ram[0xd3])
        assert summary['milestones'] == {r['milestone_id']: int(r['frame']) for r in events
                                         if r['episode_id'] == summary['episode']}
        if not summary['first_failure'] and ram[0xb5] == 1 and ram[0xe] == 8:
            assert not ram[0x13] and 2930 <= summary['x_fixed256']/256 < 2947
            living.append(summary['episode'])
    assert len(episodes) == len(evidence['summaries']) == 19 and len(living) == 3
    needed = {(r['episode'], r['frame']): r for r in evidence['loading_observations']}
    checked = set()
    with (directory / 'trace.csv').open() as stream:
        for row in csv.DictReader(stream):
            key = row['episode_id'], int(row['frame'])
            if key not in needed:
                continue
            ram = bytes.fromhex(row['ram_hex']); record = needed[key]
            assert hashlib.sha256(ram).hexdigest() == record['ram_sha256']
            assert (record['engine'], record['y_high'], record['camera'], record['enemy_data_offset']) == (
                ram[0xe], ram[0xb5], ram[0x71a]*256+ram[0x71c], ram[0x739])
            assert record['slot_flags'] == list(ram[0xf:0x14])
            assert record['slot_ids'] == list(ram[0x16:0x1b])
            assert record['slot_states'] == list(ram[0x1e:0x23])
            if key[1] == 12214:
                assert all(ram[0xf:0x14]) and ram[0x739] == 41
            if key[1] == 12215:
                assert ram[0x12] == 0 and ram[0x739] == 41
            if key[1] == 12216:
                assert ram[0x12] == 0 and ram[0x739] == 43
                assert not any(ram[0xf+i] and ram[0x16+i] == 2 for i in range(5))
            assert ram[0xe] == 8 and ram[0xb5] == 1
            checked.add(key)
    assert checked == set(needed) and len(checked) == 15
    print('E059 transport:19 histories,7 next-floor events,3 surviving horizon states, '
          '0 retained late formation; no section or finish gain measured.')


if __name__ == '__main__':
    main()
