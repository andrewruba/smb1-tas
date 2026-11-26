#!/usr/bin/env python3
"""Rebuild/check E030 evidence from completed, unchanged controller trials."""
import argparse
import collections
import csv
import hashlib
import importlib.util
import io
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT/'local/experiments/E030'
RUN = LOCAL/'startup-001'
OBS = LOCAL/'startup-observed-001'
SELECTED = 'first-lr-lr16737-a16741'
SELECTED_SHA = 'dac76d6c309cb0460948b1a37cbe56c2d4a6a3546d60226f97156a4ad17d0524'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def csv_bytes(rows):
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue().encode()


def json_bytes(value):
    return (json.dumps(value, indent=2)+'\n').encode()


def world_x(row):
    return row['xpage']*256+row['x']+row['xsub']/256


def active_water(row):
    return all(row[k] == v for k, v in dict(world=7, level=3, mode=1, task=3,
                                           engine=8, area_type=0).items())


def final_room(row):
    return all(row[k] == v for k, v in dict(world=7, level=3, mode=1, task=3,
        engine=8, area_type=3, pointer=229, entrance=1, xpage=16).items())


def axe(row):
    return all(row[k] == v for k, v in dict(world=7, level=3, mode=2, task=0).items())


def first(rows, predicate):
    return next((r['frame'] for r in rows if predicate(r)), None)


def native():
    plan = json.loads((HERE/'plan.json').read_text())
    config = json.loads((HERE/'startup.json').read_text())
    manifest = json.loads((RUN/'run.json').read_text())
    observation = json.loads((OBS/'observation.json').read_text())
    assert manifest['status'] == observation['status'] == 'complete'
    assert (RUN/'complete.txt').read_text() == (OBS/'complete.txt').read_text() == 'ok\n'
    assert manifest['config'] == config == module('g', HERE/'generate.py').build()
    assert sha(HERE/'startup.json') == plan['config_sha256'] == manifest['hashes_sha256']['config']
    assert sha(ROOT/plan['parent']) == plan['parent_sha256'] == manifest['hashes_sha256']['movie']
    for key, path in [('rom', Path(manifest['rom'])), ('runner', Path(manifest['runner'])),
                      ('driver', ROOT/'scripts/try_inputs.py'), ('worker', ROOT/'scripts/try_inputs.lua')]:
        assert sha(path) == manifest['hashes_sha256'][key]
    assert sha(RUN/'run.json') == observation['source_run_sha256']
    assert sha(RUN/'job.lua') == observation['job_sha256']
    assert sha(HERE/'observe.py') == observation['driver_sha256']
    assert sha(HERE/'observe.lua') == observation['worker_sha256']
    assert sha(OBS/'branch-ram.hex') == observation['branch_ram_sha256']
    assert observation['new_input_trials'] == 0 and observation['explicit_reobservations'] == 101
    for name, digest in observation['outputs_sha256'].items():
        assert sha(OBS/name) == digest
    h = module('h', ROOT/'scripts/try_inputs.py')
    _, lines, indices, inputs = h.read_movie(ROOT/plan['parent'])
    h.validate_config(config, inputs)
    rows = collections.defaultdict(list)
    for row in csv.DictReader((OBS/'checkpoints.csv').open()):
        name = row.pop('trial_id')
        rows[name].append({k: int(v) for k, v in row.items()})
    results = {r['trial_id']: r for r in csv.DictReader((RUN/'results.csv').open())}
    terminals = {r['trial_id']: bytes.fromhex(r['ram_hex'])
                 for r in csv.DictReader((OBS/'terminal.csv').open())}
    raw_first24 = {r['trial_id']: r['first24'] for r in csv.DictReader((OBS/'summary.csv').open())}
    expected_names = {'baseline'} | {t['id'] for t in config['trials']}
    assert set(rows) == set(results) == set(terminals) == set(raw_first24) == expected_names
    assert all([r['frame'] for r in rs] == list(range(16720, 17951)) for rs in rows.values())
    for name, ram in terminals.items():
        assert len(ram) == 2048
        assert hashlib.sha256(ram).hexdigest() == results[name]['ram_sha256']
        observed = first(rows[name], lambda r: r['speed'] == 24)
        assert str(observed or '') == raw_first24[name]
    baseline = {r['frame']: r for r in rows['baseline']}
    assert first(rows['baseline'], final_room) == 17589
    assert first(rows['baseline'], axe) == 17867
    assert sum(active_water(r) and r['speed'] == 24 for r in rows['baseline']
               if 16748 <= r['frame'] <= 17414) == 667
    assert rows['inherited-noop'] == rows['first-lr-lr16737-a16742'] == rows['baseline']
    assert terminals['inherited-noop'] == terminals['first-lr-lr16737-a16742'] == terminals['baseline']
    screening = []
    for trial in config['trials']:
        name = trial['id']
        digest = hashlib.sha256(h.edited_movie(lines, indices, trial)).hexdigest()
        assert digest == plan['candidate_sha256'][name]
        assert digest == sha(RUN/'candidates'/(name+'.fm2')) == manifest['candidate_sha256'][name+'.fm2']
        rs = rows[name]
        indexed = {r['frame']: r for r in rs}
        # Stop at the first departure from this normal water segment. A later
        # respawn or new room cannot count as a successful startup or local lead.
        first_exit = first(rs, lambda r: not active_water(r)) or 17951
        comparable = [r for r in rs if r['frame'] < first_exit and active_water(baseline[r['frame']])]
        deltas = [(r['frame'], world_x(r)-world_x(baseline[r['frame']])) for r in comparable]
        first_loss = next((f for f, d in deltas if d < 0), None)
        first24 = first(rs, lambda r: r['frame'] < first_exit and active_water(r) and r['speed'] == 24)
        assert all(d <= 0 for _, d in deltas)
        ax = first(rs, axe)
        assert str(ax or '') == results[name]['target_frame']
        finish_delta = 17867-ax if ax is not None else None
        assert str(finish_delta if finish_delta is not None else '') == results[name]['target_frames_earlier']
        screening.append(dict(trial_id=name, movie_sha256=digest,
            baseline_input_history=digest == plan['parent_sha256'],
            first_speed24_before_segment_exit=first24,
            first_speed24_by16820=first24 if first24 is not None and first24 <= 16820 else None,
            first_segment_exit=first_exit if first_exit != 17951 else None,
            compared_normal_water_frames=len(deltas), max_water_x_lead=max(d for _, d in deltas),
            first_x_loss=first_loss,
            x_delta16748=world_x(indexed[16748])-world_x(baseline[16748]) if active_water(indexed[16748]) and 16748 < first_exit else None,
            x_delta16820=world_x(indexed[16820])-world_x(baseline[16820]) if active_water(indexed[16820]) and 16820 < first_exit else None,
            side_pipe_frame=first(rs, lambda r: r['area_type'] == 0 and r['engine'] == 2),
            final_room_frame=first(rs, final_room), internal_axe_frame=ax,
            internal_axe_frames_saved=finish_delta,
            terminal_ram_sha256=hashlib.sha256(terminals[name]).hexdigest()))
    assert len(screening) == 101 and len({r['movie_sha256'] for r in screening}) == 100
    ties = [r['trial_id'] for r in screening if r['internal_axe_frame'] == 17867]
    assert len(ties) == 5 and sum(r['baseline_input_history'] for r in screening) == 2
    assert all(r['internal_axe_frame'] in (None, 17867) for r in screening)
    assert sha(HERE/'candidates/early-stroke-tie.fm2') == plan['candidate_sha256'][SELECTED] == SELECTED_SHA
    selected = {r['frame']: r for r in rows[SELECTED]}
    assert all(world_x(selected[f]) == world_x(baseline[f]) for f in range(16720, 16801))
    assert selected[16800]['state'] == 0 and baseline[16800]['state'] == 1
    assert selected[16801]['speed'] == 23 and selected[16802]['speed'] == 24
    assert all(world_x(selected[f])-world_x(baseline[f]) == -1/16 for f in range(16801, 17416))
    picks = ['baseline', SELECTED, 'first-lr-lr16736-a16741', 'first-r-lr16738-a16742',
             'filter-rd', 'filter-rda', 'filter-neutral', 'filter-a']
    frames = set(range(16720, 16751)) | set(range(16795, 16806)) | {16820, 17414, 17415, 17589, 17867}
    checkpoints = [dict(trial_id=name, **r) for name in picks for r in rows[name] if r['frame'] in frames]
    summary = dict(explicit_entries=101, distinct_movies=100, changed_histories=99,
        baseline_input_entries=2, automatic_harness_controls=2,
        unchanged_reobservations=101, automatic_observer_controls=2,
        initial_entries=101, conditional_entries=0,
        completed_internal_axe_ties=ties, changed_internal_axe_ties=[n for n in ties if plan['candidate_sha256'][n] != plan['parent_sha256']],
        no_axe_by17950=96, positive_normal_water_x_leads=0,
        first24_scope='Only this initial normal water segment before its first control/area exit; startup column additionally ends at 16820. Raw observer first24 may occur after death/respawn and is not used as an improvement.',
        first24_histogram=dict(collections.Counter(str(r['first_speed24_before_segment_exit']) for r in screening)),
        selected_movie='candidates/early-stroke-tie.fm2', selected_sha256=SELECTED_SHA,
        no_followup_reason='No leading horizontal state or earlier transition in this finite family. Earlier stroke only changes height; selected survivor loses 1/16 px on a floor contact and still full-ties natively.',
        source_commit=manifest['source'], tool_hashes=manifest['hashes_sha256'],
        input_provenance={str(p.relative_to(ROOT)): sha(p) for p in [HERE/'startup.json', HERE/'plan.json',
            HERE/'generate.py', HERE/'observe.py', HERE/'observe.lua', ROOT/'external/smb1-disassembly/src/prg.asm',
            RUN/'run.json', RUN/'results.csv', OBS/'observation.json']},
        observation=observation,
        scope='Bounded native screening plus unchanged observations. Independent original-start evidence is separate in verification.json; no global optimality claim.')
    products = {'evidence/screening.csv': csv_bytes(screening),
                'evidence/checkpoints.csv': csv_bytes(checkpoints),
                'evidence/native-summary.json': json_bytes(summary)}
    return products, rows, summary


def verified(rows):
    out = LOCAL/'fceux-startup-001'
    manifest = json.loads((out/'validation.json').read_text())
    assert manifest['status'] == 'complete' and manifest['original_start'] and manifest['new_input_trials'] == 0
    assert manifest['first'] == 16719 and manifest['last'] == 16820
    assert manifest['hashes']['movie'] == SELECTED_SHA
    assert sha(HERE/'verify.py') == manifest['hashes']['driver']
    assert sha(HERE/'verify.lua') == manifest['hashes']['worker']
    for name, digest in manifest['outputs'].items():
        assert sha(out/name) == digest
    watched = {name: int(addr, 16) for name, addr in
               re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}", (HERE/'observe.lua').read_text())}
    native_rows = {r['frame']: r for r in rows[SELECTED]}
    assert set(watched) == set(next(iter(native_rows.values()))) - {'frame'}
    branch = bytes.fromhex((OBS/'branch-ram.hex').read_text().strip())
    actual = list(csv.DictReader((out/'trace.csv').open()))
    assert [int(r['frame']) for r in actual] == list(range(16719, 16821))
    for row in actual:
        f = int(row['frame']); ram = bytes.fromhex(row['ram_hex']); assert len(ram) == 2048
        if f == 16719: assert ram == branch
        else: assert all(ram[addr] == native_rows[f][name] for name, addr in watched.items())
    hooks = []
    for row in csv.DictReader((out/'hooks.csv').open()):
        f = int(row['frame'])
        if f not in (16720,16721,16736,16737,16741,16742,16748,16800,16801,16802): continue
        ram = bytes.fromhex(row['ram_hex'])
        hooks.append(dict(frame=f, site=row['site'], cpu_a=int(row['cpu_a']), cpu_x=int(row['cpu_x']),
            cpu_y=int(row['cpu_y']), cpu_p=int(row['cpu_p']),
            **{name: ram[watched[name]] for name in ['state','speed','force','abs_speed','friction_hi',
                'friction_lo','facing','moving','max_right','y','yspeed','saved_pad','lr','ab','swim_timer']}))
    timing_dir = LOCAL/'fceux-finish-001'
    timing = json.loads((timing_dir/'measurement.json').read_text())
    assert timing['status'] == 'complete' and timing['full_completion']
    assert timing['hashes']['movie'] == SELECTED_SHA
    assert timing['hashes']['driver'] == sha(ROOT/'scripts/measure_timing.py')
    assert timing['hashes']['worker'] == sha(ROOT/'scripts/measure_timing.lua')
    assert timing['published_convention_frame'] == 17868
    assert timing['events']['axe_handler'] == timing['events']['victory_transition'] == 17867
    assert timing['trace_sha256'] == sha(timing_dir/'trace.csv')
    with (timing_dir/'events.csv').open() as f:
        assert {r['event']: int(r['frame']) for r in csv.DictReader(f)} == timing['events']
    final_predicate = dict(world=7, level=3, mode=1, task=3, engine=8, area_type=3,
                           area_pointer=229, entrance_page=1, x_page=16)
    final_ready = next(int(r['frame']) for r in csv.DictReader((timing_dir/'trace.csv').open())
                       if all(int(r[k]) == v for k, v in final_predicate.items()))
    assert final_ready == 17589
    summary = dict(selected_movie='candidates/early-stroke-tie.fm2', movie_sha256=SELECTED_SHA,
        original_start_replays=2, diagnostic_frame_window=[16719,16820],
        branch_full_ram_matching_bytes=2048, after_frame_matches=101, watched_ram_fields=len(watched),
        frame_counter_excluded_from_ram_field_count=True, diagnostic_manifest=manifest,
        diagnostic_manifest_sha256=sha(out/'validation.json'), full_timing=timing,
        first_final_room_control=final_ready,
        full_timing_manifest_sha256=sha(timing_dir/'measurement.json'),
        preserved_timing_artifacts={p.name: sha(p) for p in sorted(timing_dir.iterdir())
                                   if p.is_file() and p.suffix in ('.csv','.png')},
        visual_review=dict(reviewer='root', frames=[17867,17868,17869],
            observation='Root visually inspected the captured playfield: sprites are present at 17867, disappear at 17868, and return at 17869, matching E001 calibration.'),
        scope='Diagnostic RAM fields are compared for 101 frames plus full branch RAM. Full timing replay reaches calibrated 17868 and later ending; no record gain.')
    return {'evidence/verification.json': json_bytes(summary),
            'evidence/instruction-checkpoints.csv': csv_bytes(hooks)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write', action='store_true')
    p.add_argument('--native-only', action='store_true', help='Prepare native evidence while root queues independent replays.')
    a = p.parse_args()
    products, rows, summary = native()
    if not a.native_only: products.update(verified(rows))
    for name, data in products.items():
        path = HERE/name
        if a.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        else: assert path.read_bytes() == data, name
    print(json.dumps({k: summary[k] for k in ['explicit_entries','distinct_movies','no_axe_by17950','positive_normal_water_x_leads']}))
    if not a.native_only: print('Two original-start FCEUX replays checked; calibrated finish 17868 is a tie.')


if __name__ == '__main__': main()
