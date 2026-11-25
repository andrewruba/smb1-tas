#!/usr/bin/env python3
"""Continue one representative of each observed startup RAM class."""
import argparse,csv,json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
LOCAL=ROOT/'local/experiments/E017'
def generate():
    selected={}
    for path in sorted(p for family in ('down','jump') for p in LOCAL.glob('startup-'+family+'-00?/results.csv')):
        meta=json.loads((path.parent/'run.json').read_text())
        assert meta['status']=='complete'
        trials={t['id']:t for t in meta['config']['trials']}
        for row in csv.DictReader(path.open()):
            if row['trial_id'] in ('baseline','noop'):continue
            selected.setdefault(row['ram_sha256'],trials[row['trial_id']])
    assert len(selected)==136
    return dict(branch_frame=17610,end_frame=17950,target={'0x075f':7,'0x075c':3,'0x0770':2,'0x0772':0},trials=[dict(id='noop',edits=[])]+list(selected.values()))
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
    with a.out.open('x')as f:json.dump(generate(),f,indent=2);f.write('\n')
