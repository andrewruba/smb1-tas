#!/usr/bin/env python3
"""Recheck retained measurements and conditional arithmetic without emulation."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def read_json(name):
    return json.loads((HERE / name).read_text())


def main():
    initial = read_json('initial-source-audit/evidence.json')
    slots = read_json('initial-source-audit/slot5-evidence.json')
    height = read_json('nofp-height-review/evidence.json')
    writers = read_json('nofp-height-review/writer-evidence.json')
    payoff = read_json('nofp-payoff-review/facts.json')
    pressure = read_json('slot-pressure-review/facts.json')
    calibration = read_json('staircase-calibration/evidence/results.json')
    pins = {}
    for evidence, key in [(initial, 'source_hashes'), (slots, 'sources_sha256'),
                          (height, 'source_hashes'), (writers, 'source_hashes'),
                          (payoff, 'input_sha256'), (pressure, 'input_sha256'),
                          (calibration, 'input_sha256')]:
        for name, digest in evidence[key].items():
            assert name not in pins or pins[name] == digest, name
            pins[name] = digest
    for name, digest in pins.items():
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, name

    with (ROOT / 'local/experiments/E025/fresh-r000-001/trace.csv').open() as stream:
        trace = {int(row['frame']): row for row in csv.DictReader(stream)}
    with (ROOT / 'local/experiments/E025/fresh-r000-001/columns.csv').open() as stream:
        columns = list(csv.DictReader(stream))
    comparisons = 0
    for row in slots['retained_pre_star_rows'] + [writers['retained_first_flag_row']]:
        for key, value in row.items():
            assert trace[int(row['frame'])][key] == value, (row['frame'], key)
            comparisons += 1
    occupancy = [sum(int(row[f'enemy_flag{s}']) != 0 for s in range(5))
                 for row in slots['retained_pre_star_rows']]
    assert occupancy == [0, 2, 0, 3, 0], occupancy
    retained = height['retained_columns'] + writers['retained_item_and_coin_columns']
    for row in retained:
        assert row in columns, row

    # These calculations check the stated optimistic bounds, not reachability.
    for level, facts in payoff['levels'].items():
        clock = lambda contact: 400 - (contact - facts['start'] - 1) // 24
        contact = facts['ideal_offset_contact_min']
        assert clock(contact) == facts['clock_at_contact_min']
        lower = contact + 24 + clock(contact) + 33
        assert lower == facts['preoverwrite_wrap_task4_min']
        assert facts['required_task4'] - lower == facts['ideal_task4_margin']
        contacts = range(contact, contact + 200)
        possible = [c for c in contacts
                    if c + 24 + clock(c) + 33 <= facts['required_task4']]
        assert max(possible) == facts['preoverwrite_wrap_contact_deadline_granting_no_fireworks']
        clean = [c for c in possible if clock(c) % 10 not in (1, 3, 6)]
        assert max(clean) == facts['preoverwrite_wrap_latest_no_firework_contact']
        contact = facts['ideal_nooffset_contact_min']
        assert contact + 107 + clock(contact) + 33 == facts['nowrap_ideal_task4_min_granting_no_fireworks']
        clean = [c for c in range(contact - 100, contact + 200)
                 if c + 107 + clock(c) + 33 <= facts['required_task4']
                 and clock(c) % 10 not in (1, 3, 6)]
        assert max(clean) == facts['nowrap_preoverwrite_latest_no_firework_contact_necessary']
    directory = ROOT / 'local/experiments/E051/staircase-calibration-001'
    run = json.loads((directory / 'run.json').read_text())
    assert run['status'] == 'complete' and run['source']['dirty'] is False
    assert run['counters'] == calibration['counters']
    assert run['counters']['emulated_frames'] == 11238
    for name, digest in run['outputs_sha256'].items():
        assert hashlib.sha256((directory / name).read_bytes()).hexdigest() == digest
    for name, digest in run['candidate_sha256'].items():
        assert hashlib.sha256((directory / 'candidates' / name).read_bytes()).hexdigest() == digest
    kept = HERE / 'staircase-calibration/candidates/donor-four-one-inputs-failed.fm2'
    assert hashlib.sha256(kept.read_bytes()).hexdigest() == calibration['candidate_sha256']
    with (directory / 'episodes.csv').open() as stream:
        episode = next(r for r in csv.DictReader(stream) if r['episode_id'] == 'donor-four-one-inputs')
    assert episode['first_failure_frame'] == '4292' and episode['first_failure_engine'] == '11'
    with (directory / 'trace.csv').open() as stream:
        observed = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in csv.DictReader(stream)
                    if r['episode_id'] == 'donor-four-one-inputs'}
    with (ROOT / 'local/experiments/E043/fceux-donor-001/trace.csv').open() as stream:
        donor = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in csv.DictReader(stream)}
    assert 4292 not in observed
    fields = calibration['donor_comparison']['field_addresses']
    counts = []
    for frame in range(3981, 3991):
        a, b = observed[frame], donor[frame + 1155]
        assert all(a[int(address, 16)] == b[int(address, 16)] for address in fields.values())
        counts.append(sum(x != y for x, y in zip(a, b)))
    assert counts == calibration['donor_comparison']['full_RAM_difference_counts']
    assert len(fields) * len(counts) == 250
    print(f'E051: {len(pins)} pinned files, {comparisons} retained state values, '
          f'{len(retained)} terrain columns and both conditional timing bounds pass. '
          'Failed calibration: 11,238 recorded updates and 250 donor-field matches verified. '
          'No emulator started by this check; no reachable ending candidate certified.')


if __name__ == '__main__':
    main()
