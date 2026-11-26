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
    pins = {}
    for evidence, key in [(initial, 'source_hashes'), (slots, 'sources_sha256'),
                          (height, 'source_hashes'), (writers, 'source_hashes'),
                          (payoff, 'input_sha256')]:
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
    print(f'E051: {len(pins)} pinned files, {comparisons} retained state values, '
          f'{len(retained)} terrain columns and both conditional timing bounds pass. '
          'No emulator started; no reachable candidate certified.')


if __name__ == '__main__':
    main()
