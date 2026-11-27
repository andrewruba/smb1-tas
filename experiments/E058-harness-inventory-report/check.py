#!/usr/bin/env python3
"""Regress the offline inventory reporter against six pinned historical runs."""
import argparse
from collections import Counter
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def digest(data):
    return hashlib.sha256(data).hexdigest()


def text_json(value):
    return json.dumps(value, indent=2, sort_keys=True) + '\n'


def check_pins():
    definition = json.loads((HERE / 'definition.json').read_text())
    for name, expected in definition['files_sha256'].items():
        assert digest((ROOT / name).read_bytes()) == expected, name
    assert definition['new_emulator_runs'] == definition['new_emulated_frames'] == 0
    implementation = json.loads((HERE / 'implementation.json').read_text())
    for name, expected in implementation['files_sha256'].items():
        assert digest((ROOT / name).read_bytes()) == expected, name
    return definition


def load_tool():
    path = ROOT / 'scripts/report_inventory_events.py'
    spec = importlib.util.spec_from_file_location('inventory_report_e058', path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def raw_rows(run):
    path = run / ('ram.csv' if (run / 'observation.json').is_file() else 'trace.csv')
    with path.open() as stream:
        return {int(row['frame']): bytes.fromhex(row['ram_hex']) for row in csv.DictReader(stream)}


def calculate(out=None):
    definition = check_pins()
    tool = load_tool()
    reports = {}
    summaries = []
    for relative in definition['run_directories']:
        rows = tool.report_run(ROOT / relative)
        payload = ''.join(json.dumps(row, sort_keys=True, separators=(',', ':')) + '\n'
                          for row in rows).encode()
        reports[relative] = rows
        name = relative.replace('local/experiments/', '').replace('/', '-') + '.jsonl'
        if out:
            (out / name).write_bytes(payload)
        transitions = [row for row in rows if row['type'] == 'transition']
        episodes = [row for row in rows if row['type'] == 'episode']
        summaries.append(dict(run_directory=relative, report_file=name,
            report_sha256=digest(payload), report_bytes=len(payload),
            episodes=len(episodes), movie_hashes=sorted({e['movie_sha256'] for e in episodes}),
            observed_snapshots=sum(e['observed_snapshots'] for e in episodes),
            transition_records=len(transitions),
            event_counts=dict(sorted(Counter(e['kind'] for row in transitions for e in row['events']).items()))))

    def single(relative, frame):
        found = [r for r in reports[relative] if r['type'] == 'transition' and r['frame'] == frame]
        assert len(found) == 1, (relative, frame)
        return found[0]

    def matching(row, kind, **fields):
        return [e for e in row['events'] if e['kind'] == kind
                and all(e.get(k) == v for k, v in fields.items())]

    cadence = 'local/experiments/E043/r000-001'
    reload_only = single(cadence, 4611)
    assert matching(reload_only, 'timer_reload_observed', timer='frenzy_enemy_timer')
    assert not matching(reload_only, 'slot_activation_observed')
    for clear, birth, slot in [(4653, 4654, 2), (5008, 5009, 3)]:
        row = single(cadence, clear)
        assert matching(row, 'slot_retirement_observed', slot=5)
        assert matching(row, 'timer_reset_observed', timer='frenzy_enemy_timer')
        assert not matching(row, 'slot_activation_observed')
        assert matching(single(cadence, birth), 'slot_activation_observed', slot=slot)

    paths = ['local/experiments/E056/' + name for name in
             ('retreat48-002', 'active-brake-001', 'stair-pass-001')]
    for relative in paths:
        gap = single(relative, 7300)
        assert gap['previous_frame'] == 32 and gap['gap'] == 7267
        assert matching(gap, 'observation_gap')
        assert not matching(gap, 'slot_activation_observed')
        row = single(relative, 7741)
        assert matching(row, 'slot_retirement_observed', slot=2)
        assert not matching(row, 'slot_retirement_observed', slot=3)
        assert row['before']['slots'][3]['offscreen_mask_raw'] == 0
        assert row['after']['slots'][3]['offscreen_mask_raw'] == 4
        assert row['after']['slots'][3]['bounding_box_raw'] == [255] * 4
        assert matching(single(relative, 7752), 'slot_activation_observed', slot=2)
    for relative, frame in zip(paths[:2], [7859, 7793]):
        assert matching(single(relative, frame), 'death_signal_started')
    stair = paths[2]
    assert not any(matching(r, 'death_signal_started') for r in reports[stair] if r['type'] == 'transition')
    assert matching(single(stair, 7870), 'slot_retirement_observed', slot=3)
    assert matching(single(stair, 7880), 'slot_activation_observed', slot=3)
    last = single(stair, 7900)['after']['slots']
    assert sum(slot['flag'] != 0 for slot in last[:5]) == 5
    assert last[0]['x_256'] == 3240 * 256

    # Independent byte extraction checks the decoded evidence, not just event labels.
    selected = {
        cadence: [4611, 4653, 4654, 5008, 5009],
        paths[0]: [7300, 7741, 7752, 7859],
        paths[1]: [7300, 7741, 7752, 7793],
        paths[2]: [7300, 7741, 7752, 7870, 7880, 7900],
    }
    selected_events = []
    compared = 0
    for relative, frames in selected.items():
        raw = raw_rows(ROOT / relative)
        for frame in frames:
            row = single(relative, frame)
            for endpoint, f in [('before', row['previous_frame']), ('after', frame)]:
                m = raw[f]
                assert row['ram_sha256_' + endpoint] == digest(m)
                for s in range(6):
                    actual = row[endpoint]['slots'][s]
                    expected = dict(flag=m[0xf+s], id=m[0x16+s], state=m[0x1e+s],
                        x_256=(m[0x6e+s]*256+m[0x87+s])*256+m[0x401+s],
                        y=m[0xcf+s], y_high=m[0xb6+s], direction=m[0x46+s],
                        speed_raw=m[0x58+s], offscreen_mask_raw=m[0x3d8+s],
                        collision_bits_raw=m[0x491+s],
                        bounding_box_raw=list(m[0x4b0+4*s:0x4b4+4*s]))
                    for key, value in expected.items():
                        assert actual[key] == value, (relative, frame, endpoint, s, key)
                        compared += 1
            selected_events.append(dict(run_directory=relative, frame=frame,
                previous_frame=row['previous_frame'], gap=row['gap'],
                ram_sha256_before=row['ram_sha256_before'], ram_sha256_after=row['ram_sha256_after'],
                events=row['events']))

    # V3 overlap must preserve all source locations, including context references.
    overlap = 0
    for relative in definition['run_directories'][-2:]:
        for row in reports[relative]:
            if row['type'] != 'transition':
                continue
            refs = row['observations_after']
            files = {ref['file'] for ref in refs}
            if 'context.csv' in files and len(files) > 1:
                overlap += 1
    assert overlap > 0
    return dict(id='E058', new_input_histories=0, new_emulator_runs=0, new_emulated_frames=0,
        timing_gain=None, definition_sha256=digest((HERE / 'definition.json').read_bytes()),
        implementation_sha256=digest((HERE / 'implementation.json').read_bytes()),
        reporter_sha256=digest((ROOT / 'scripts/report_inventory_events.py').read_bytes()),
        checker_sha256=digest(Path(__file__).read_bytes()),
        input_pins=len(definition['files_sha256']), run_count=len(summaries),
        episode_count=sum(r['episodes'] for r in summaries),
        snapshot_count=sum(r['observed_snapshots'] for r in summaries),
        independent_slot_field_comparisons=compared, v3_emitted_multi_source_context_rows=overlap,
        reports=summaries, selected_events=selected_events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', type=Path, help='Create a fresh full-report directory and save compact evidence')
    args = parser.parse_args()
    if args.write:
        args.write.mkdir(parents=True, exist_ok=False)
    result = calculate(args.write)
    text = text_json(result)
    if args.write:
        (HERE / 'evidence.json').write_text(text)
    else:
        assert (HERE / 'evidence.json').read_text() == text, 'Saved evidence differs'
    print(json.dumps({k: v for k, v in result.items() if k not in ('reports', 'selected_events')}, sort_keys=True))


if __name__ == '__main__':
    main()
