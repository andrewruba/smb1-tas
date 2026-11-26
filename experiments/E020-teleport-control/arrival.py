#!/usr/bin/env python3
"""Generate the fixed six-entry alternate-vine approach family; no emulation."""
import argparse
import json
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument('--out', type=Path, required=True)
args = parser.parse_args()
trials = [{'id':'noop','edits':[]},
          {'id':'neutral','edits':[{'frame':7886,'length':195,'buttons':'........'}]}]
for hold in [8,16,32,48]:
    trials.append({'id':f'left-{hold}', 'edits':[
        {'frame':7886,'length':hold,'buttons':'.L......'},
        {'frame':7886+hold,'length':195-hold,'buttons':'........'}]})
args.out.parent.mkdir(parents=True,exist_ok=True)
with args.out.open('x') as out:
    json.dump({'branch_frame':7885,'end_frame':8080,'trials':trials},out,indent=2)
    out.write('\n')
print(len(trials))
