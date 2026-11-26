#!/usr/bin/env python3
"""E037 local full-state startup beams; --check never starts an emulator."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
spec = importlib.util.spec_from_file_location('h', ROOT / 'scripts/try_inputs.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def configuration():
    plan = json.loads((HERE / 'plan.json').read_text())
    movie = ROOT / plan['parent']
    assert sha(movie) == plan['parent_sha256']
    _, lines, indices, inputs = h.read_movie(movie)
    actions = sorted(r+l+d+b+a for r in (0,128) for l in (0,64)
                     for d in (0,32) for b in (0,2) for a in (0,1))
    assert plan['actions'] == actions and len(actions) == 32
    assert plan['width'] == 128 and plan['per_bucket'] == 1
    assert plan['speed_weight'] == 3 and plan['keep_final'] == 32
    assert [(w['id'],w['branch'],w['last']) for w in plan['windows']] == [
        ('first',15223,15305),('final',17589,17626)]
    for window in plan['windows']:
        assert window['maximum_expansions'] == (window['last']-window['branch'])*128*32
        assert all(row[0] == 0 and row[1] in actions
                   for row in inputs[window['branch']:window['last']])
    maximum = sum(w['maximum_expansions'] for w in plan['windows'])
    assert maximum == 487424 <= plan['expansion_ceiling'] == 500000
    return plan, movie, lines, indices, inputs


def export_paths(out, window, lines, indices, actions):
    destination = out / 'candidates'
    destination.mkdir()
    paths, hashes = {}, {}
    with (out / 'paths.csv').open() as stream:
        for row in csv.DictReader(stream):
            masks = bytes.fromhex(row['masks_hex'])
            assert len(masks) == int(row['frame']) - window['branch']
            assert all(mask in actions for mask in masks)
            if masks in paths:
                continue
            name = f"{row['kind']}-{row['frame']}-{row['rank']}.fm2"
            edits = [dict(frame=frame, length=1, buttons=''.join(
                button if mask & (1 << (7-index)) else '.'
                for index, button in enumerate(h.BUTTONS)))
                for frame, mask in enumerate(masks, window['branch']+1)]
            content = h.edited_movie(lines, indices, dict(edits=edits))
            (destination / name).write_bytes(content)
            paths[masks] = name
            hashes[name] = hashlib.sha256(content).hexdigest()
    return hashes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--out', type=Path)
    args = parser.parse_args()
    plan, movie, lines, indices, inputs = configuration()
    if args.check:
        assert args.out is None
        print('E037 definition: 32 masks, width 128, two windows, at most 487424 expansions. No emulation.')
        return
    assert args.out is not None, '--out is required to execute the committed definition'
    out = args.out.resolve()
    assert out.parent == ROOT / 'local/experiments/E037'
    out.mkdir(parents=True, exist_ok=False)
    toolchain = json.loads((ROOT / 'toolchain.json').read_text())
    rom = ROOT / toolchain['baseline']['local_rom_path']
    runner = ROOT / toolchain['nesl']['executable_path']
    worker = HERE / 'search.lua'
    assert sha(rom) == h.ROM_SHA256 == toolchain['baseline']['rom_file_sha256']
    pinned = json.loads((HERE / 'definition.json').read_text())
    for name, digest in pinned['files_sha256'].items():
        assert sha(ROOT / name) == digest, name
    hashes = {k: sha(v) for k,v in dict(movie=movie,rom=rom,runner=runner,
               driver=Path(__file__),worker=worker,plan=HERE/'plan.json').items()}
    meta = dict(status='running', config=plan, source=h.git_provenance(),
                hashes=hashes, windows=[], adaptive_expansions=0,
                note='Heuristic full-state input beam; RAM merging and bucket pruning do not prove optimality. No memory or ROM edits.')
    (out/'search.json').write_text(json.dumps(meta,indent=2)+'\n')
    try:
        for window in plan['windows']:
            meta['active_window'] = window['id']
            part = out / window['id']
            part.mkdir()
            job = dict(rom=str(rom),out=str(part),inputs=inputs,branch=window['branch'],
                       last=window['last'],actions=plan['actions'],width=plan['width'],
                       per_bucket=plan['per_bucket'],speed_weight=plan['speed_weight'],
                       keep=plan['keep_final'],maximum_expansions=window['maximum_expansions'],
                       bucket_addresses=list(plan['bucket_fields'].values()))
            (part/'job.lua').write_text('return '+h.lua_value(job)+'\n')
            with (part/'run.log').open('w') as log:
                subprocess.run([str(runner),str(worker)],cwd=ROOT,
                    env=dict(os.environ,SMB1_E037_JOB=str(part/'job.lua')),
                    stdout=log,stderr=subprocess.STDOUT,check=True,timeout=900)
            expanded, baseline, best = (part/'complete.txt').read_text().splitlines()
            expanded = int(expanded)
            assert expanded <= window['maximum_expansions']
            result = dict(id=window['id'],status='worker_complete',adaptive_expansions=expanded,
                          baseline_x=float(baseline),best_retained_x=float(best),
                          automatic_baseline_continuations=2,
                          outputs_sha256={p.name:sha(p) for p in part.glob('*.csv')},
                          job_sha256=sha(part/'job.lua'))
            meta['windows'].append(result)
            meta['adaptive_expansions'] += expanded
            assert meta['adaptive_expansions'] <= plan['expansion_ceiling']
            (out/'search.json').write_text(json.dumps(meta,indent=2)+'\n')
            result['candidate_sha256'] = export_paths(part,window,lines,indices,plan['actions'])
            result['status'] = 'complete'
            (out/'search.json').write_text(json.dumps(meta,indent=2)+'\n')
            print(window['id'],expanded,'expansions; baseline X',baseline,'best retained X',best,flush=True)
    except Exception as error:
        meta['status'] = 'failed'
        meta['error'] = f'{type(error).__name__}: {error}'
        (out/'search.json').write_text(json.dumps(meta,indent=2)+'\n')
        raise
    meta.pop('active_window', None)
    meta['status'] = 'complete'
    (out/'search.json').write_text(json.dumps(meta,indent=2)+'\n')


if __name__ == '__main__':
    main()
