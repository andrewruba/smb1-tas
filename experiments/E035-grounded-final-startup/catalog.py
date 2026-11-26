#!/usr/bin/env python3
"""Check completed E035 evidence and deterministically retain compact results."""
import argparse
import csv
import hashlib
import io
import json
import re
from pathlib import Path
from generate import build, PARENT_SHA

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / 'local/experiments/E035/ground-001'
OBS = ROOT / 'local/experiments/E035/observe-ground-001'
FCE = ROOT / 'local/experiments/E035/fceux-ground-001'
SELECTED = 'lr-rb-s17602-j17614'


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rows(p):
    return list(csv.DictReader(p.open()))


def dump_csv(data):
    out = io.StringIO()
    writer = csv.DictWriter(out, list(data[0]), lineterminator='\n')
    writer.writeheader()
    writer.writerows(data)
    return out.getvalue().encode()


def x(r):
    return (int(r['xpage']) * 256 + int(r['x'])) * 256 + int(r['xsub'])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    plan = json.loads((HERE / 'plan.json').read_text())
    manifest = json.loads((RUN / 'run.json').read_text())
    config = json.loads((HERE / 'ground.json').read_text())
    assert config == build() and manifest['config'] == config
    assert manifest['status'] == 'complete'
    assert manifest['hashes_sha256']['movie'] == PARENT_SHA
    assert manifest['hashes_sha256']['config'] == sha(HERE / 'ground.json') == plan['config_sha256']
    assert manifest['hashes_sha256']['runner'] == sha(ROOT / 'external/nesl/build/nesl')
    assert manifest['hashes_sha256']['driver'] == sha(ROOT / 'scripts/try_inputs.py')
    assert manifest['hashes_sha256']['worker'] == sha(ROOT / 'scripts/try_inputs.lua')
    for name, expected in plan['candidate_sha256'].items():
        assert sha(RUN / f'candidates/{name}.fm2') == expected == manifest['candidate_sha256'][name + '.fm2']
    obs = json.loads((OBS / 'observation.json').read_text())
    assert obs['status'] == 'complete' and obs['new_input_trials'] == 0
    assert obs['source_run_sha256'] == sha(RUN / 'run.json')
    assert obs['job_sha256'] == sha(RUN / 'job.lua')
    assert obs['driver_sha256'] == sha(HERE / 'observe.py')
    assert obs['worker_sha256'] == sha(HERE / 'observe.lua')
    for name, expected in obs['outputs_sha256'].items():
        assert sha(OBS / name) == expected
    results = {r['trial_id']: r for r in rows(RUN / 'results.csv')}
    terminal = {r['trial_id']: r for r in rows(OBS / 'terminal.csv')}
    traces = {}
    for r in rows(OBS / 'checkpoints.csv'):
        traces.setdefault(r['trial_id'], {})[int(r['frame'])] = r
    assert len(results) == len(traces) == 255
    for name in results:
        assert len(traces[name]) == 361
        assert hashlib.sha256(bytes.fromhex(terminal[name]['ram_hex'])).hexdigest() == results[name]['ram_sha256']
    base = traces['baseline']
    assert all({k: v for k, v in traces['inherited-noop'][f].items() if k != 'trial_id'} ==
               {k: v for k, v in base[f].items() if k != 'trial_id'} for f in base)
    screen = []
    for name, trace in traces.items():
        at = trace[17626]
        best = max(x(trace[f]) - x(base[f]) for f in range(17590, 17627))
        assert best <= 0
        screen.append(dict(trial_id=name, prefix_max_lead_256px=best,
            lead_17626_256px=x(at) - x(base[17626]), speed_17626=at['speed'],
            y_17626=at['y'], state_17626=at['state'], force_17626=at['force'],
            facing_17626=at['facing'], target_frame=results[name]['target_frame'],
            terminal_ram_sha256=results[name]['ram_sha256']))
    assert results['baseline']['target_frame'] == results['inherited-noop']['target_frame'] == '17867'
    assert all(not r['target_frame'] for name, r in results.items() if name not in ('baseline', 'inherited-noop'))
    assert x(traces[SELECTED][17626]) - x(base[17626]) == -1488
    validation = json.loads((FCE / 'validation.json').read_text())
    assert validation['status'] == 'complete' and validation['original_start']
    assert validation['hashes']['movie'] == plan['candidate_sha256'][SELECTED]
    toolchain = json.loads((ROOT / 'toolchain.json').read_text())
    for name, path in {'driver': HERE/'verify.py', 'worker': HERE/'verify.lua',
                       'emulator': Path(toolchain['fceux']['binary_path']),
                       'game_source': ROOT/'external/smb1-disassembly/src/prg.asm'}.items():
        assert validation['hashes'][name] == sha(path), name
    for name, expected in validation['outputs'].items():
        assert sha(FCE / name) == expected
    watches = [(name, int(address, 16)) for name, address in re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}", (HERE / 'observe.lua').read_text())]
    fce = rows(FCE / 'trace.csv')
    assert len(fce) == 38 and len(watches) == 52
    assert fce[0]['ram_hex'] == (OBS / 'branch-ram.hex').read_text().strip()
    for r in fce[1:]:
        ram = bytes.fromhex(r['ram_hex'])
        for name, address in watches:
            assert ram[address] == int(traces[SELECTED][int(r['frame'])][name]), (r['frame'], name)
    checkpoints = [traces[name][f] for name in ('baseline', 'ground-steady-rb', SELECTED)
                   for f in (17590,17591,17594,17601,17602,17610,17611,17612,17613,17614,17616,17621,17626)]
    summary = dict(experiment='E035', entries=254, unique_movies=247, changed_unique_movies=246,
        unchanged_observational_replays=254, automatic_observer_controls=2,
        positive_prefixes=0, positive_17626=0, explicit_axe_ties=1, changed_axe_targets=0,
        selected=SELECTED, selected_movie_sha256=plan['candidate_sha256'][SELECTED],
        selected_lead_17626_px=-5.8125, native_horizon=17950,
        fceux_branch_full_ram_match=True, fceux_after_frames=37, fceux_matched_fields=52,
        definition_commit=manifest['source']['commit'], native_source_dirty=manifest['source']['dirty'],
        sources={str(p.relative_to(ROOT)): sha(p) for p in [RUN/'run.json', RUN/'results.csv',
            OBS/'observation.json', OBS/'checkpoints.csv', FCE/'validation.json', FCE/'trace.csv', FCE/'hooks.csv']},
        conclusion='No lead or earlier axe in this finite family; selected FCEUX replay verifies the acceleration deficit, not full completion or global optimality.')
    files = {'evidence/screening.csv': dump_csv(screen), 'evidence/checkpoints.csv': dump_csv(checkpoints),
             'evidence/summary.json': (json.dumps(summary, indent=2)+'\n').encode(),
             'candidates/grounded-best.fm2': (RUN/f'candidates/{SELECTED}.fm2').read_bytes()}
    for name, data in files.items():
        path = HERE / name
        if args.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        else:
            assert path.read_bytes() == data, name
    print('E035 checked:254 entries, no prefix lead,37 FCEUX frames x52 fields plus full branch RAM.')


if __name__ == '__main__':
    main()
