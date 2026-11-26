#!/usr/bin/env python3
"""Define bounded 2-1 controller families; never run an emulator."""
import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('family', choices=['return', 'placement', 'bridge', 'refine', 'reset', 'final'])
    parser.add_argument('--setup', choices=['near', 'far'])
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    if args.family == 'final':
        branch, end = 8718, 9500
        trials = [dict(id='noop', edits=[])]
        for route,pulse in [('normal','R.......'),('teleport','RL......')]:
            prefix = [dict(frame=8719,length=1,buttons='........'),
                      dict(frame=8720,length=1,buttons='.L......'),
                      dict(frame=8721,length=1,buttons='........'),
                      dict(frame=8722,length=1,buttons=pulse),
                      dict(frame=8723,length=1,buttons='........')]
            trials.append(dict(id=f'{route}-run',edits=prefix+[
                dict(frame=8724,length=end-8723,buttons='R.....B.')]))
            for delay in [0,24,32,40,48,56,72]:
                for hold in [12,24,40]:
                    edits = list(prefix)
                    start = 8724+delay
                    if delay:edits.append(dict(frame=8724,length=delay,buttons='R.....B.'))
                    edits.append(dict(frame=start,length=hold,buttons='R.....BA'))
                    edits.append(dict(frame=start+hold,length=end-start-hold+1,buttons='R.....B.'))
                    trials.append(dict(id=f'{route}-d{delay:02d}-h{hold}',edits=edits))
        config = dict(branch_frame=branch,end_frame=end,trials=trials)
        args.out.parent.mkdir(parents=True,exist_ok=True)
        with args.out.open('x') as output:output.write(json.dumps(config,indent=2)+'\n')
        print(json.dumps(dict(family=args.family,explicit_entries=len(trials))))
        return
    if args.family in ('refine', 'reset'):
        trials = [dict(id='noop', edits=[])]
        if args.family == 'refine':
            branch, end = 8646, 8850
            for lead in range(0,21,2):
                left = branch+1+lead
                for delay in range(12,33,4):
                    for hold in [20,24,28]:
                        edits = []
                        if lead:
                            edits.append(dict(frame=branch+1,length=lead,buttons='R.....B.'))
                        edits.extend([
                            dict(frame=left,length=delay,buttons='.L....B.'),
                            dict(frame=left+delay,length=hold,buttons='.L....BA'),
                            dict(frame=left+delay+hold,length=96-delay-hold,buttons='.L....B.'),
                            dict(frame=left+96,length=end-left-95,buttons='........')])
                        trials.append(dict(id=f'refine-r{lead:02d}-j{delay:02d}-h{hold}',edits=edits))
        else:
            branch, end = 8725,9300
            for name,buttons in [('r','R.......'),('lr','RL......'),('ldr','RLD.....'),('lrud','RLDU....')]:
                trials.append(dict(id=f'reset-{name}',edits=[
                    dict(frame=8726,length=1,buttons='........'),
                    dict(frame=8727,length=1,buttons='.L......'),
                    dict(frame=8728,length=1,buttons='........'),
                    dict(frame=8729,length=1,buttons=buttons),
                    dict(frame=8730,length=end-8729,buttons='........')]))
        config = dict(branch_frame=branch,end_frame=end,trials=trials)
        args.out.parent.mkdir(parents=True,exist_ok=True)
        with args.out.open('x') as output:output.write(json.dumps(config,indent=2)+'\n')
        print(json.dumps(dict(family=args.family,explicit_entries=len(trials))))
        return
    if args.family == 'bridge':
        branch, end = 8753, 9300
        trials = [dict(id='noop', edits=[]), dict(id='run', edits=[
            dict(frame=branch+1, length=end-branch, buttons='R.....B.')])]
        for delay in range(0, 101, 4):
            for hold in [12, 24, 40]:
                start = branch + 1 + delay
                edits = []
                if delay:
                    edits.append(dict(frame=branch+1, length=delay, buttons='R.....B.'))
                edits.append(dict(frame=start, length=hold, buttons='R.....BA'))
                edits.append(dict(frame=start+hold, length=end-start-hold+1, buttons='R.....B.'))
                trials.append(dict(id=f'jump-d{delay:03d}-h{hold}', edits=edits))
        config = dict(branch_frame=branch, end_frame=end, trials=trials)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('x') as output:
            output.write(json.dumps(config, indent=2)+'\n')
        print(json.dumps(dict(family=args.family, explicit_entries=len(trials))))
        return
    if args.family == 'placement':
        assert args.setup is not None
        branch, end = {'near':8751, 'far':8759}[args.setup], 9300
        trials = [dict(id='noop', edits=[])]
        heights = [('u', n, '...U....') for n in range(0, 41, 2)]
        heights += [('d', n, '..D.....') for n in range(1, 13)]
        heights += [('ud', n, '..DU....') for n in range(2, 17, 2)]
        for vertical, duration, hold_buttons in heights:
            for name, buttons in [('r','R.......'), ('lr','RL......'),
                                  ('ldr','RLD.....'), ('lrud','RLDU....')]:
                pulse = branch + 1 + duration
                edits = []
                if duration:
                    edits.append(dict(frame=branch+1, length=duration, buttons=hold_buttons))
                edits.append(dict(frame=pulse, length=1, buttons=buttons))
                edits.append(dict(frame=pulse+1, length=end-pulse, buttons='........'))
                trials.append(dict(id=f'{vertical}{duration:02d}-{name}', edits=edits))
        config = dict(branch_frame=branch, end_frame=end, trials=trials)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open('x') as output:
            output.write(json.dumps(config, indent=2)+'\n')
        print(json.dumps(dict(family=args.family, setup=args.setup, explicit_entries=len(trials))))
        return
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
