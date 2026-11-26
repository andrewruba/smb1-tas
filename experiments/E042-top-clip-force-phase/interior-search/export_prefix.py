#!/usr/bin/env python3
"""Recover one archived E042 interior event/final as a complete FM2. No gameplay."""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

from common import HERE,ROOT,PARENT,PARENT_SHA,actions,movie_for_masks,sha


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--run',type=Path,required=True)
    p.add_argument('--source',choices=('events','finals'),required=True)
    p.add_argument('--id',type=int,required=True)
    p.add_argument('--out',type=Path,required=True)
    a=p.parse_args();run,out=a.run.resolve(),a.out.resolve()
    assert run.parent==ROOT/'local/experiments/E042'
    assert out.is_relative_to(ROOT/'local/experiments/E042') and out.suffix=='.fm2' and not out.exists()
    meta=json.loads((run/'search.json').read_text())
    assert meta['status'] in ('complete','worker_complete','failed')
    assert (meta['config']['parent'],meta['config']['parent_sha256'])==(PARENT,PARENT_SHA)
    assert (meta['config']['branch'],meta['config']['last'])==(7065,7141)
    assert meta['config']['actions']==actions()
    assert sha(ROOT/PARENT)==meta['hashes']['movie']==PARENT_SHA
    for name,key in (('scripts/try_inputs.py','harness'),(str((HERE/'common.py').relative_to(ROOT)),'common')):
        assert sha(ROOT/name)==meta['hashes'][key],name
    source=run/(a.source+'.csv');assert sha(source)==meta['outputs_sha256'][source.name]
    key='event_id' if a.source=='events' else 'final_id'
    found=None
    with source.open(newline='') as f:
        for row in csv.DictReader(f):
            if int(row[key])==a.id:
                assert found is None;found=row
    assert found is not None
    frame=int(found['frame']);masks=bytes.fromhex(found['masks_hex'])
    assert 7065<frame<=7141 and len(masks)==frame-7065 and all(m in actions() for m in masks)
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    assert not any(r[0] for r in inputs[7065:frame])
    content=movie_for_masks(h,lines,indices,7065,masks)
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('xb') as f:f.write(content)
    print(json.dumps(dict(source=a.source,prefix_id=a.id,frame=frame,movie_sha256=hashlib.sha256(content).hexdigest(),
        source_sha256=sha(source),run_manifest_sha256=sha(run/'search.json'),
        note='Exact archived P1 prefix then original parent suffix; no gameplay and no observed suffix outcome implied.')))


if __name__=='__main__':main()
