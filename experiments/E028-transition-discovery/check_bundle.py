#!/usr/bin/env python3
"""Check compact evidence and exact selected inputs; does not replace replay."""
import csv
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result

def main():
    report = json.loads((HERE/'findings.json').read_text())
    assert (report['explicit_entries'], report['initial_entries'], report['conditional_entries']) == (250,105,145)
    assert report['distinct_movies_across_families'] == 242 and report['baseline_input_entries'] == 7
    for name, expected in report['artifacts_sha256'].items():
        assert sha(HERE/name) == expected, name
    h = module('harness', ROOT/'scripts/try_inputs.py')
    movie = ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
    assert sha(movie) == '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
    _, lines, indices, inputs = h.read_movie(movie)
    outcomes = list(csv.DictReader((HERE/'trial-outcomes.csv').open()))
    assert len(outcomes) == 250
    configs = {}
    names = {'flag':('generate_flag.py','flag-pilot.json'), 'bonus':('generate_bonus.py','bonus-pilot.json'),
             'flag-clip':('generate_flag_clip.py','flag-clip.json'),
             'flag-fraction':('generate_flag_fraction.py','flag-fraction.json'),
             'flag-force':('generate_flag_force.py','flag-force.json'),
             'flag-clock':('generate_flag_clock.py','flag-clock.json')}
    for family in report['families']:
        name = family['family']
        generator, filename = names[name]
        config = module(name.replace('-','_'), HERE/generator).build()
        assert config == json.loads((HERE/filename).read_text())
        assert sha(HERE/filename) == family['hashes']['config']
        h.validate_config(config, inputs)
        configs[name] = {t['id']:t for t in config['trials']}
        rows = [r for r in outcomes if r['family'] == name]
        assert len(rows) == len(config['trials']) == family['entries']
        assert dict(Counter(r['target_frame'] or 'not_by_horizon' for r in rows)) == family['target_histogram']
        for row in rows:
            encoded = h.edited_movie(lines, indices, configs[name][row['trial_id']])
            assert hashlib.sha256(encoded).hexdigest() == row['movie_sha256']
    selected = json.loads((HERE/'selected.json').read_text())
    for name, entry in selected.items():
        path = HERE/'candidates'/(name+'.fm2')
        assert sha(path) == entry['sha256']
        family = entry['run'].removesuffix('-001')
        assert path.read_bytes() == h.edited_movie(lines, indices, configs[family][entry['trial']])
    comparisons = report['selected_verification']
    assert len(comparisons) == 3 and all(c['equality'] for c in comparisons)
    assert sorted(c['frames'] for c in comparisons) == [28,41,823]
    assert all(len(c['shared_fields']) == 46 and 'frame' in c['shared_fields'] for c in comparisons)
    assert json.loads((HERE/'experiment.json').read_text())['status'] == 'no_gain'
    print('E028:250 entries,242 distinct movies,3 selected inputs and compact evidence checks pass;46 shared fields means45 RAM fields plus frame.')

if __name__ == '__main__':
    main()
