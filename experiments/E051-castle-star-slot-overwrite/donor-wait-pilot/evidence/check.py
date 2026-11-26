#!/usr/bin/env python3
"""Offline, independent verification of the four fixed E051 wait observations.

No emulator imports or execution. Default checks saved compact outputs;
--write regenerates only this local review's JSON/CSV artifacts.
"""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'toolchain.json').is_file())
ARM = ROOT / 'experiments/E051-castle-star-slot-overwrite/donor-wait-pilot'
WAITS = (0, 384, 512, 640)
COMMIT = 'bd110e953efbad8ec7c659601f9e8266d068e5c1'
FRAMES = list(range(1, 33)) + list(range(7300, 9401))


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read_csv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def signed(value):
    return value if value < 128 else value - 256


def decode(frame, ram):
    row = dict(frame=frame, world=ram[0x75f], level=ram[0x75c],
               mode=ram[0x770], task=ram[0x772], engine=ram[14],
               player_x=ram[0x6d]*256+ram[0x86]+ram[0x400]/256,
               player_y=ram[0xce], player_y_high=ram[0xb5], state=ram[0x1d],
               speed_raw=ram[0x57], speed_signed=signed(ram[0x57]),
               camera=ram[0x71a]*256+ram[0x71c], counter=ram[9],
               lives=ram[0x75a], frenzy_timer=ram[0x78f],
               frenzy_buffer=ram[0x6cb], star_task=ram[0x746],
               normal_slots=sum(bool(ram[0x0f+i]) for i in range(5)))
    for slot in range(6):
        prefix = f'enemy{slot}_'
        row.update({prefix+'flag':ram[0x0f+slot], prefix+'id':ram[0x16+slot],
                    prefix+'state':ram[0x1e+slot],
                    prefix+'x':ram[0x6e+slot]*256+ram[0x87+slot]+ram[0x401+slot]/256,
                    prefix+'y':ram[0xcf+slot], prefix+'y_high':ram[0xb6+slot],
                    prefix+'speed_raw':ram[0x58+slot],
                    prefix+'speed_signed':signed(ram[0x58+slot]),
                    prefix+'direction':ram[0x46+slot]})
    return row


def correct_four_one(row):
    return (row['world'], row['level'], row['mode'], row['task']) == (3, 0, 1, 3)


def first(rows, predicate, lower=7469, upper=9400):
    return next((f for f, row in rows.items() if lower <= f <= upper and predicate(row)), None)


def csv_text(rows):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return stream.getvalue()


def verify():
    definition = json.loads((ARM / 'definition.json').read_text())
    plan = json.loads((ARM / 'plan.json').read_text())
    pins = dict(definition['files_sha256'])
    for name, expected in pins.items():
        assert sha(ROOT / name) == expected, name
    original = (ROOT / plan['source']['path']).read_bytes()
    lines = original.splitlines(keepends=True)
    indices = [i for i, line in enumerate(lines) if line.startswith(b'|')]
    assert len(indices) == 24429
    split = indices[7468]+1
    historical = {int(r['frame']):bytes.fromhex(r['ram_hex'])
                  for r in read_csv(ROOT / plan['reference']['trace'])}
    all_ram, all_decoded, summaries, events, checkpoints = {}, {}, [], [], []
    for wait in WAITS:
        out = ROOT / f'local/experiments/E051/donor-wait{wait}-001'
        report = json.loads((out / 'run.json').read_text())
        start = json.loads((out / 'start.json').read_text())
        complete = json.loads((out / 'complete.json').read_text())
        assert report['status'] == 'complete' and report['exit_code'] == 0
        assert report['actual_completed_frames_verified'] is True
        assert start['original_start'] is True and start['wait'] == report['wait'] == wait
        assert start['source'] == {'commit':COMMIT, 'dirty':False}
        assert start['bounds'] == plan['bounds']
        assert report['start_sha256'] == sha(out / 'start.json')
        for name, expected in report['outputs_sha256'].items():
            assert sha(out / name) == expected, (wait, name)
            pins[str((out / name).relative_to(ROOT))] = expected
        pins[str((out / 'run.json').relative_to(ROOT))] = sha(out / 'run.json')
        expected_movie = b''.join(lines[:split])+b'|0|........|||\n'*wait+b''.join(lines[split:])
        assert (out / 'movie.fm2').read_bytes() == expected_movie
        assert start['hashes_sha256']['movie'] == sha(out / 'movie.fm2')
        assert sha(out / 'movie.fm2') == next(m['sha256'] for m in plan['movies'] if m['wait'] == wait)
        named = dict(donor=ROOT/plan['source']['path'], rom=ROOT/plan['runtime']['rom'],
                     emulator=Path(plan['runtime']['binary']), driver=ARM/'observe.py',
                     worker=ARM/'observe.lua', generator=ARM/'generate.py',
                     checker=ARM/'check_definition.py', plan=ARM/'plan.json',
                     definition=ARM/'definition.json', reference=ROOT/plan['reference']['trace'])
        for name, path in named.items():
            assert start['hashes_sha256'][name] == sha(path), (wait, name)
        # FCEUX expands its config on exit; verify the pinned initial bytes,
        # current relevant settings, and unchanged Qt config separately.
        initial_cfg = b'SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n'
        assert start['hashes_sha256']['fceux_config'] == hashlib.sha256(initial_cfg).hexdigest()
        cfg = (out/'config/fceux.cfg').read_text().splitlines()
        assert all(line in cfg for line in initial_cfg.decode().splitlines())
        assert start['hashes_sha256']['qt_config'] == sha(out/'qt-config/TasEmulators.org/fceux.ini')
        command = start['command']
        assert command[0] == plan['runtime']['binary']
        assert command[1:9] == ['--sound','0','--pal','0','--newppu','0','--no-config','1']
        assert command[9:] == ['--playmov',str(out/'movie.fm2'),'--loadlua',str(ARM/'observe.lua'),str(ROOT/plan['runtime']['rom'])]
        sequence = read_csv(out/'sequence.csv')
        assert [int(r['sequence']) for r in sequence] == list(range(1, 37604))
        grouped = {kind:[r for r in sequence if r['kind'] == kind]
                   for kind in ('start','before','after','yield_call','yield_return')}
        assert len(grouped['start']) == 1 and int(grouped['start'][0]['emulator_counter']) == 0
        assert [int(r['emulator_counter']) for r in grouped['after']] == list(range(1,9401))
        assert len(grouped['before']) == len(grouped['after']) == 9400
        before = {int(r['owner']):r for r in grouped['before']}
        assert len(before) == 9400
        after = {int(r['emulator_counter']):r for r in grouped['after']}
        for frame, row in after.items():
            parent = before[int(row['owner'])]
            assert int(parent['sequence']) < int(row['sequence'])
            assert int(parent['emulator_counter']) == frame
        calls, returns = grouped['yield_call'], grouped['yield_return']
        assert [int(r['yield_call']) for r in calls] == list(range(1,9402))
        assert [int(r['yield_call']) for r in returns] == list(range(1,9402))
        assert all(int(a['sequence']) < int(b['sequence']) for a,b in zip(calls, returns))
        assert all(int(a['sequence']) < int(b['sequence']) for a,b in zip(returns, calls[1:]))
        assert complete == {k:report[k] for k in complete}
        assert complete == dict(actual_completed_frames=9400,end_counter=9400,
                                yield_calls=9401,before_callbacks=9400,
                                bootstrap_after_callbacks=0,trace_rows=2133,sequence_rows=37603)
        trace = read_csv(out/'trace.csv')
        assert [int(r['frame']) for r in trace] == FRAMES
        ram = {int(r['frame']):bytes.fromhex(r['ram_hex']) for r in trace}
        assert all(len(r) == 2048 for r in ram.values())
        assert all(int(r['owner']) == int(after[int(r['frame'])]['owner']) for r in trace)
        matched = [frame for frame in ram if wait == 0 or frame <= 7469]
        assert all(ram[frame] == historical[frame] for frame in matched)
        assert len(matched) == report['historical_full_ram_pairs'] == (2133 if wait == 0 else 202)
        assert report['historical_byte_comparisons'] == len(matched)*2048
        assert report['terminal_ram_sha256'] == hashlib.sha256(ram[9400]).hexdigest()
        rows = {frame:decode(frame, value) for frame,value in ram.items()}
        all_ram[wait], all_decoded[wait] = ram, rows
        death = first(rows, lambda r: correct_four_one(r) and r['engine'] == 11)
        live_end = death-1 if death is not None else 8099
        predicates = {
            'five_normal_slots':lambda r: correct_four_one(r) and r['engine'] == 8 and r['normal_slots'] == 5,
            'EndFrenzy_Lakitu_state1':lambda r: correct_four_one(r) and any(r[f'enemy{i}_flag'] and r[f'enemy{i}_id'] == 17 and r[f'enemy{i}_state'] == 1 for i in range(5)),
            'pole_flag_slot5':lambda r: correct_four_one(r) and r['enemy5_flag'] and r['enemy5_id'] == 48,
            'castle_star_any_slot':lambda r: correct_four_one(r) and any(r[f'enemy{i}_flag'] and r[f'enemy{i}_id'] == 49 for i in range(6)),
            'castle_star_slot5':lambda r: correct_four_one(r) and r['enemy5_flag'] and r['enemy5_id'] == 49,
            'flag_engine4':lambda r: correct_four_one(r) and r['engine'] == 4,
            'ending_engine5':lambda r: correct_four_one(r) and r['engine'] == 5,
            'StarTask2':lambda r: correct_four_one(r) and r['star_task'] == 2,
        }
        first_life = {name:first(rows, predicate, upper=live_end) for name,predicate in predicates.items()}
        for name, frame in first_life.items():
            events.append(dict(wait=wait, scope='original_life', event=name, frame=frame))
        events.append(dict(wait=wait,scope='original_life',event='first_death_engine11',frame=death))
        restart = first(rows, lambda r: correct_four_one(r) and r['engine'] == 8, lower=death+1) if death else None
        postdeath_five = first(rows, predicates['five_normal_slots'], lower=restart) if restart else None
        ready = first(rows, lambda r:(r['world'],r['level'],r['mode'],r['task'],r['engine']) == (3,1,1,3,8))
        events.extend([dict(wait=wait,scope='post_death_attempt',event='control_resumes',frame=restart),
                       dict(wait=wait,scope='post_death_attempt',event='five_normal_slots',frame=postdeath_five),
                       dict(wait=wait,scope='complete_observation',event='correct_4_2_control',frame=ready)])
        summaries.append(dict(wait=wait,movie_sha256=sha(out/'movie.fm2'),source=start['source'],
                              completed_frames=9400,RAM_samples=len(ram),historical_pairs=len(matched),
                              original_life=first_life,first_death=death,postdeath_control=restart,
                              postdeath_five=postdeath_five,correct_4_2_control=ready,
                              rewritten_config_sha256=sha(out/'config/fceux.cfg')))
        chosen = {7469,7483,7496,7624,7626,7682,7696,7697,7853,7854,7981,7982,8102,8642,9400}
        chosen |= {f for f in first_life.values() if f is not None}
        for frame in sorted(chosen):
            checkpoints.append(dict(wait=wait, scope='after_first_death' if death is not None and frame > death else 'original_life', **rows[frame]))
    identities = []
    for left,right in ((384,512),(384,640),(512,640)):
        differences = [f for f in FRAMES if all_ram[left][f] != all_ram[right][f]]
        first_diff = min(differences)
        common = [f for f in FRAMES if f < first_diff]
        identities.append(dict(left_wait=left,right_wait=right,first_sampled_RAM_difference=first_diff,
                               identical_sampled_states_before_difference=len(common),
                               common_early_window=[1,32],common_continuous_window=[7300,first_diff-1],
                               equal_states_through_shortest_wait_end=sum(f <= 7853 for f in common)))
    assert [x['first_sampled_RAM_difference'] for x in identities] == [7854,7854,7982]
    assert all(all_ram[384][f] == all_ram[512][f] == all_ram[640][f] for f in FRAMES if f <= 7853)
    assert summaries[0]['correct_4_2_control'] == 8642
    for r in summaries[1:]:
        assert r['original_life']['five_normal_slots'] == 7624 and r['first_death'] == 7697
        assert all(r['original_life'][name] is None for name in predicates if name != 'five_normal_slots')
        assert r['postdeath_control'] == 8102 and r['correct_4_2_control'] is None
    result = dict(status='verified_four_fixed_wait_observations',input_histories=4,changed_histories=3,
                  completed_frames=sum(r['completed_frames'] for r in summaries),
                  RAM_samples=sum(r['RAM_samples'] for r in summaries),
                  historical_full_RAM_pairs=sum(r['historical_pairs'] for r in summaries),
                  historical_byte_comparisons=sum(r['historical_pairs'] for r in summaries)*2048,
                  runs=summaries,partial_observational_identity=identities,
                  identity_scope='Only recorded 2048-byte RAM; no full-savestate equivalence, pruning or merged histories claimed.',
                  config_note='FCEUX expands fceux.cfg on exit; pinned initial literal, CLI flags and final PAL/NewPPU values checked separately.',
                  excluded='The separate two-history jump-avoidance pilot is not included.',
                  input_sha256=pins)
    assert (result['completed_frames'],result['RAM_samples'],result['historical_full_RAM_pairs']) == (37600,8532,2739)
    return {'summary.json':json.dumps(result,indent=2)+'\n',
            'events.csv':csv_text(events),'checkpoints.csv':csv_text(checkpoints)}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    artifacts = verify()
    for name,text in artifacts.items():
        if args.write:
            (HERE/name).write_text(text)
        else:
            assert (HERE/name).read_text() == text, name
    print('E051 fixed waits: 37600 frames, 8532 RAM samples, 2739 historical pairs verified; no emulator executed.')


if __name__ == '__main__':
    main()
