#!/usr/bin/env python3
"""Reproduce the eight root transfer configs and archive honest trial outcomes."""
import csv, hashlib, importlib, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / 'local/experiments/E017'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    specs = [('transfer-local-001','generate',3643), ('transfer-world4-001','generate',4100),
             ('transfer-coast-local-001','coast',3609), ('transfer-coast-world4-001','coast',4100),
             ('transfer-roof-local-001','roof',3724), ('transfer-roof-world4-001','roof',4100),
             ('transfer-activation-001','activation',None), ('transfer-roof-high-001','roof_high',4100)]
    runs, screening, hashes = [], [], set()
    retained = {sha(p):str(p.relative_to(HERE)) for p in HERE.glob('candidates/*.fm2')}
    for name, module, end in specs:
        fn = importlib.import_module(module).generate
        expected = fn() if end is None else fn(end)
        directory = LOCAL / name
        manifest = json.loads((directory/'run.json').read_text())
        assert manifest['status']=='complete' and manifest['config']==expected, name
        assert (directory/'complete.txt').read_text()=='ok\n'
        rows = list(csv.DictReader((directory/'results.csv').open()))
        assert len(rows)==len(expected['trials'])+1 and rows[0]['trial_id']=='baseline'
        for row, trial in zip(rows[1:], expected['trials']):
            assert row['trial_id']==trial['id']
            digest = manifest['candidate_sha256'][trial['id']+'.fm2']
            if not trial['edits']:
                assert row['ram_sha256']==rows[0]['ram_sha256']
                assert digest==manifest['hashes_sha256']['movie']
            screening.append(dict(batch=name, movie_sha256=digest, retained_movie=retained.get(digest,''), **row))
        hashes.update(manifest['candidate_sha256'].values())
        runs.append(dict(run=name, entries=len(expected['trials']), source=manifest['source'], hashes=manifest['hashes_sha256'], config_reproduction='exact', no_op_control='passed', run_sha256=sha(directory/'run.json'), results_sha256=sha(directory/'results.csv')))
    assert len(screening)==1224
    probes=[]
    for p in sorted(LOCAL.glob('transfer-*-probe-*/probe.json')):
        m=json.loads(p.read_text());assert sha(p.parent/'trace.csv')==m['trace_sha256']
        probes.append(dict(local_run=str(p.parent.relative_to(ROOT)), manifest=m))
    with (HERE/'screening.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(screening[0]),lineterminator='\n');w.writeheader();w.writerows(screening)
    report=dict(explicit_entries=len(screening), distinct_movie_hashes=len(hashes), harness_runs=len(runs), runs=runs, probes=probes, retained_movie_sha256={path:digest for digest,path in retained.items()}, scripts_sha256={p.name:sha(p) for p in HERE.glob('*.py')}, note='Root transfer only; later successful repair is cataloged separately in repair/. The 757-entry activation grid used a seed already dead before edits began; retained in counts, not evidence against surviving routes. Repeated horizons and configured no-ops count; read-only replays do not.')
    (HERE/'run-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ['explicit_entries','distinct_movie_hashes','harness_runs']}))
if __name__=='__main__': main()
