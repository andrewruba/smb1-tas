#!/usr/bin/env python3
"""Validate and summarize existing E048 observations; never launch an emulator."""
import argparse
import csv
import io
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE/'observer-v2'))
from observe import rows, validate
from check_definition import ROOT, check, sha

SOURCE = '06cdee50f9ed37fe9fe2f278336a3f7eaf834cbb'
PLAYER = {'x_page':0x6d, 'x':0x86, 'x_sub':0x400, 'x_speed':0x57,
          'force':0x705, 'cached_speed':0x700, 'state':0x1d,
          'y':0xce, 'y_high':0xb5, 'y_speed_raw':0x9f, 'y_fraction':0x433,
          'y_dummy':0x416, 'gravity':0x709, 'fall_force':0x70a,
          'jump_origin':0x708, 'jump_origin_high':0x707,
          'facing':0x33, 'moving':0x45, 'collision':0x490,
          'side_timer':0x785, 'camera_page':0x71a, 'camera_x':0x71c}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    plan, pins = check()
    reports, memories, hook_data = {}, {}, {}
    calibration_ram = None
    for name in ['calibration', 'r000', 'failed-splice', 'verified-suffix']:
        mode = 'calibration' if name == 'calibration' else 'observation'
        directory = ROOT/'local/experiments/E048'/(name+'-v2-001')
        report = json.loads((directory/'run.json').read_text())
        item = next(m for m in plan['movies'] if m['id'] == ('r000' if name == 'calibration' else name))
        assert report['status'] == 'complete' and report['mode'] == mode
        assert report['movie_id'] == item['id'] and report['original_start']
        assert report['source'] == dict(commit=SOURCE, dirty=False)
        assert report['new_input_histories'] == 0
        expected = dict(movie=ROOT/item['path'], rom=ROOT/plan['runtime']['rom'],
            emulator=Path(plan['runtime']['binary']), driver=HERE/'observer-v2/observe.py',
            worker=HERE/'observer-v2/observe.lua', checker=HERE/'observer-v2/check_definition.py',
            plan=HERE/'observer-v2/plan.json', definition=HERE/'observer-v2/definition.json')
        assert report['hashes_sha256'] == {k:sha(p) for k,p in expected.items()}
        for filename, digest in report['outputs_sha256'].items():
            assert sha(directory/filename) == digest, (name, filename)
        result, ram = validate(directory, mode, item, plan, calibration_ram)
        assert all(report[k] == v for k,v in result.items())
        if name == 'calibration':
            calibration_ram = ram
        else:
            assert report['calibration']['run_sha256'] == reports['calibration']['run_json_sha256']
        reports[name] = dict(run_path=str(directory.relative_to(ROOT)),
            run_json_sha256=sha(directory/'run.json'), source=report['source'],
            hashes_sha256=report['hashes_sha256'], outputs_sha256=report['outputs_sha256'], **result)
        memories[name] = ram
        hook_data[name] = rows(directory/'hooks.csv')

    baseline = memories['r000']
    comparisons = {}
    diff_rows = []
    window = range(7932,8051)
    horizontal = [PLAYER[k] for k in ['x_page','x','x_sub','x_speed','force','cached_speed','camera_page','camera_x']]
    for name in ['failed-splice', 'verified-suffix']:
        other = memories[name]
        changes = [f for f in window if any(baseline[f][a] != other[f][a] for a in PLAYER.values())]
        comparisons[name] = dict(
            observed_window=[7932,8050], player_fields=PLAYER,
            first_player_field_difference=min(changes) if changes else None,
            last_player_field_difference=max(changes) if changes else None,
            player_fields_equal_frames=sum(f not in changes for f in window),
            horizontal_fields_equal_all_frames=all(all(baseline[f][a] == other[f][a] for a in horizontal) for f in window),
            rng_equal_all_frames=all(baseline[f][0x7a7:0x7ae] == other[f][0x7a7:0x7ae] for f in window),
            interval_equal_all_frames=all(baseline[f][0x77f] == other[f][0x77f] for f in window),
            internal_counter_delta_mod256=sorted({(other[f][9]-baseline[f][9])%256 for f in window}),
            full_ram_equal_all_frames=all(baseline[f] == other[f] for f in window))
        for frame in [7933,8000,8026,8027,8050]:
            for address in range(2048):
                a,b = baseline[frame][address],other[frame][address]
                if a != b:
                    diff_rows.append([name,frame,f'0x{address:04x}',a,b])

    decisive = []
    for name in ['r000','failed-splice','verified-suffix']:
        for row in hook_data[name]:
            frame, slot = int(row['frame']), int(row['cpu_x'])
            if row['site'] not in ['initialize_before','initialize_after_clear','stomp_entry','bounce_before','bounce_after'] and not (slot == 0 and frame in [8026,8027]):
                continue
            b = bytes.fromhex(row['ram_hex'])
            decisive.append(dict(movie=name, frame=frame, site=row['site'], slot=slot,
                sequence=int(row['sequence']), owner=int(row['owner']),
                emulator_counter=int(row['emulator_counter']), internal_counter=b[9],
                y=b[0xce], y_speed_raw=b[0x9f], y_fraction=b[0x433], gravity=b[0x709],
                rng_bytes=list(b[0x7a7:0x7ae]), interval=b[0x77f],
                enemy_id=b[0x16+slot] if slot < 6 else None,
                enemy_state=b[0x1e+slot] if slot < 6 else None,
                ram_sha256=__import__('hashlib').sha256(b).hexdigest()))
    result = dict(id='E048', status='completed_observation', definition_pins=pins,
        catalog_sha256=sha(Path(__file__)), runs=reports,
        totals={k:sum(r[k] for r in reports.values()) for k in
                ['actual_completed_frames','yield_calls','trace_rows','hook_rows','archived_field_comparisons','startup_ram_pairs']},
        new_input_histories=0, comparisons=comparisons, decisive_hooks=decisive,
        conclusion='Earlier initialization retains a +9 internal-counter phase at tied8-1 control and advances the first stomp by1frame. No horizontal lead in the observed window; measured player fields reconverge8043. No finish saving measured or record promotion.')
    assert result['totals']['actual_completed_frames'] == 24182
    assert result['totals']['trace_rows'] == 485
    assert result['totals']['archived_field_comparisons'] == 9215
    payloads = {'results.json':json.dumps(result,indent=2)+'\n'}
    stream = io.StringIO(newline='')
    writer=csv.writer(stream,lineterminator='\n')
    writer.writerow(['movie','frame','address','r000','observed']);writer.writerows(diff_rows)
    payloads['ram-differences.csv']=stream.getvalue()
    output=HERE/'evidence';output.mkdir(exist_ok=True)
    for filename,payload in payloads.items():
        destination=output/filename
        if args.check or destination.exists():
            assert destination.read_text() == payload, destination
        else:
            destination.write_text(payload)
    print('E048: four unchanged replays validated;485 snapshots,9215 historical values,',
          len(diff_rows),'complete selected-frame RAM differences; no emulator started.')


if __name__ == '__main__':
    main()
