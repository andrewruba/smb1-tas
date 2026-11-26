#!/usr/bin/env python3
"""Recover any archived E038 entry as a full original-start FM2; no emulation."""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--entry',type=int,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    run,out = args.run.resolve(),args.out.resolve()
    assert run.parent == ROOT/'local/experiments/E038'
    assert out.is_relative_to(ROOT/'local/experiments/E038') and out.suffix == '.fm2'
    assert args.entry >= 1 and not out.exists()
    manifest_path = run/'search.json'
    meta = json.loads(manifest_path.read_text())
    assert meta['status'] in ('complete','worker_complete','failed')
    plan = meta['config']
    assert (plan['parent'],plan['parent_sha256']) == (PARENT,PARENT_SHA)
    assert (plan['branch'],plan['last']) == (16070,16185)
    movie = ROOT/PARENT
    assert sha(movie) == meta['hashes']['movie'] == PARENT_SHA
    harness_path = ROOT/'scripts/try_inputs.py'
    assert sha(harness_path) == meta['hashes']['harness']
    entries = run/'entries.csv'
    assert sha(entries) == meta['outputs_sha256']['entries.csv']
    expected_actions = sorted(r+l+d+b+a for r in (0,128) for l in (0,64)
                              for d in (0,32) for b in (0,2) for a in (0,1))
    assert plan['actions'] == expected_actions
    selected = None
    with entries.open(newline='') as stream:
        for row in csv.DictReader(stream):
            if int(row['entry_id']) == args.entry:
                assert selected is None,'Duplicate entry ID'
                selected = row
    assert selected is not None,'Entry ID is absent'
    frame = int(selected['frame'])
    masks = bytes.fromhex(selected['masks_hex'])
    assert plan['branch'] < frame <= plan['last']
    assert len(masks) == frame-plan['branch']
    assert all(mask in expected_actions for mask in masks)
    assert len(bytes.fromhex(selected['ram_hex'])) == 2048
    spec = importlib.util.spec_from_file_location('h',harness_path)
    h = importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs = h.read_movie(movie)
    assert not any(row[0] for row in inputs[plan['branch']:frame])
    edits = [dict(frame=f,length=1,buttons=''.join(
        button if mask & (1 << (7-index)) else '.'
        for index,button in enumerate(h.BUTTONS)))
        for f,mask in enumerate(masks,plan['branch']+1)]
    content = h.edited_movie(lines,indices,dict(edits=edits))
    out.parent.mkdir(parents=True,exist_ok=True)
    with out.open('xb') as stream:
        stream.write(content)
    print(json.dumps(dict(entry_id=args.entry,entry_frame=frame,movie=str(out),
        movie_sha256=hashlib.sha256(content).hexdigest(),parent_sha256=PARENT_SHA,
        entries_sha256=sha(entries),run_manifest_sha256=sha(manifest_path),
        note='Exact archived controller prefix followed by the inherited R000 suffix; no emulator execution.')))


if __name__ == '__main__':
    main()
