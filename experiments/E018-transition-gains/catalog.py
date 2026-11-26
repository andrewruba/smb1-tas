#!/usr/bin/env python3
"""Catalog E018 explicit trials without modifying the shared harness."""
import csv, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[2]
HERE=Path(__file__).parent
LOCAL=ROOT/'local/experiments/E018'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
    plan=json.loads((HERE/'plan.json').read_text())
    for name,digest in plan['shared_sha256'].items(): assert sha(ROOT/name)==digest,name
    for name,digest in plan['parents_sha256'].items(): assert sha(ROOT/name)==digest,name
    runs=[];incomplete=[];movies=set();counts={k:0 for k in plan['arm_ceiling']}
    assignments=plan.get('reserve_run_allocations',{})
    for path in sorted(LOCAL.glob('*/run.json')):
        m=json.loads(path.read_text())
        if 'trials' not in m.get('config',{}): continue
        if m['status']!='complete': incomplete.append(dict(run=path.parent.name,status=m['status']));continue
        rows=list(csv.DictReader((path.parent/'results.csv').open()));trials=m['config']['trials']
        assert len(rows)==len(trials)+1 and rows[0]['trial_id']=='baseline'
        assert len(m['candidate_sha256'])==len(trials)
        assert (path.parent/'complete.txt').read_text()=='ok\n'
        for row,t in zip(rows[1:],trials):
            assert row['trial_id']==t['id']
            digest=m['candidate_sha256'][t['id']+'.fm2']
            if not t['edits']:
                assert row['ram_sha256']==rows[0]['ram_sha256']
                assert digest==m['hashes_sha256']['movie']
        arm=path.parent.name.split('-')[0]
        assert arm in counts,(path,arm)
        reserve=assignments.get(path.parent.name,0)
        assert 0<=reserve<=len(trials)
        counts[arm]+=len(trials)-reserve;counts['root_reserve']+=reserve
        movies.update(m['candidate_sha256'].values())
        runs.append(dict(run=path.parent.name,entries=len(trials),reserve_entries=reserve,branch=m['config']['branch_frame'],horizon=m['config']['end_frame'],source=m['source'],hashes=m['hashes_sha256'],run_sha256=sha(path),results_sha256=sha(path.parent/'results.csv'),no_op_controls='passed'))
    total=sum(r['entries']for r in runs)
    assert total==sum(counts.values()) and total<=plan['total_explicit_entry_ceiling']
    assert all(counts[k]<=v for k,v in plan['arm_ceiling'].items()),counts
    model_path=HERE/'wall/evidence/tail-model-report.json'
    model=json.loads(model_path.read_text())
    assert model['status']=='validated' and model['model_cases']==493776 and model['compared_frames']==20480
    assert model['observed_prefixes']==4096 and model['distinct_model_states']==381
    assert model['executed_emulator_entries']==0
    assert sha(HERE/'wall/tail_model.py')==model['driver_sha256']
    assert sha(ROOT/'experiments/E017-acceleration-physics/wall/ground_model.py')==model['prior_model_sha256']
    report=dict(finite_arithmetic_model_cases=model['model_cases'], model_validation_states=model['compared_frames'], model_report_sha256=sha(model_path), explicit_entries=total,distinct_movie_hashes=len(movies),harness_runs=len(runs),entries_by_allocation=counts,excluded_incomplete_runs=incomplete,runs=runs,retained_movie_sha256={str(p.relative_to(HERE)):sha(p)for p in sorted(HERE.rglob('*.fm2'))},note='Configured controls and repeated horizons count. Automatic baseline/restoration, read-only observers and independent verification do not create new candidate input entries. Model-selected new movies do consume entries. Diagnostic RAM hashes are not full emulator state equivalence.')
    (HERE/'run-summary.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k]for k in ['explicit_entries','distinct_movie_hashes','harness_runs','entries_by_allocation','excluded_incomplete_runs']}))
if __name__=='__main__':main()
