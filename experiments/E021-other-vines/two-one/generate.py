#!/usr/bin/env python3
"""Define bounded 2-1 controller families; never run an emulator."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('family', choices=['return'])
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    branch, end = 8646, 8900
    trials = [dict(id='noop', edits=[])]
    for lead in [0, 8, 16, 24, 32]:
        left = branch + 1 + lead
        base = []
        if lead:
            base.append(dict(frame=branch+1, length=lead, buttons='R.....B.'))
        base.append(dict(frame=left, length=96, buttons='.L....B.'))
        base.append(dict(frame=left+96, length=end-left-95, buttons='........'))
        trials.append(dict(id=f'return-r{lead:02d}', edits=base))
        for delay in [0, 8, 16, 24, 32, 40, 48]:
            for hold in [12, 24]:
                # Build disjoint intervals; the harness rejects overlapping edits.
                edits = []
                if lead:
                    edits.append(dict(frame=branch+1, length=lead, buttons='R.....B.'))
                if delay:
                    edits.append(dict(frame=left, length=delay, buttons='.L....B.'))
                edits.append(dict(frame=left+delay, length=hold, buttons='.L....BA'))
                edits.append(dict(frame=left+delay+hold, length=96-delay-hold, buttons='.L....B.'))
                edits.append(dict(frame=left+96, length=end-left-95, buttons='........'))
                trials.append(dict(id=f'return-r{lead:02d}-j{delay:02d}-h{hold}', edits=edits))
    config = dict(branch_frame=branch, end_frame=end, trials=trials)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as output:
        output.write(json.dumps(config, indent=2)+'\n')
    print(json.dumps(dict(family=args.family, explicit_entries=len(trials))))


if __name__ == '__main__':
    main()
