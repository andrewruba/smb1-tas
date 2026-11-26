#!/usr/bin/env python3
"""Define walking pilots and first-stair jumps for two controller-created routes."""
import argparse
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BRANCHES = {'normal': 7885, 'teleport': 7895}
END = 8300


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('family', choices=['walk', 'stair', 'second', 'return', 'bridge', 'leftpipe', 'entry'])
    parser.add_argument('route', choices=BRANCHES)
    parser.add_argument('--out', required=True, type=Path)
    args = parser.parse_args()
    branch = BRANCHES[args.route]
    end = END
    trials = [{'id': 'noop', 'edits': []}]
    anchor = None
    if args.family == 'entry':
        branch = {'normal':8429,'teleport':8388}[args.route]
        end = 9100
        for delay in range(7):
            for name, buttons in [('d','..D.....'),('ld','.LD.....'),
                                  ('rd','R.D.....'),('lrd','RLD.....')]:
                start=branch+1+delay
                edits=[]
                if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'.L....B.'})
                edits.append({'frame':start,'length':32,'buttons':buttons})
                edits.append({'frame':start+32,'length':end-start-31,'buttons':'R.....B.'})
                trials.append({'id':f'entry-d{delay:02d}-{name}','edits':edits})
    elif args.family in ('bridge', 'leftpipe'):
        branch = ({'normal':8353,'teleport':8312} if args.family == 'bridge'
                  else {'normal':8391,'teleport':8350})[args.route]
        end = 8850
        for delay in [0,1,2,3,6,9]:
            for hold in [12,24,40]:
                start=branch+1+delay
                edits=[]
                if delay:edits.append({'frame':branch+1,'length':delay,'buttons':'.L....B.'})
                edits.append({'frame':start,'length':hold,'buttons':'.L....BA'})
                edits.append({'frame':start+hold,'length':end-start-hold+1,'buttons':'.L....B.'})
                trials.append({'id':f'{args.family}-d{delay:02d}-h{hold}','edits':edits})
    elif args.family in ('second', 'return'):
        if args.family == 'second':
            branch = {'normal': 8159, 'teleport': 8110}[args.route]
            end, maximum, direction = 8500, 36, 'R.'
        else:
            branch = {'normal': 8305, 'teleport': 8264}[args.route]
            end, maximum, direction = 8700, 18, '.L'
        running, jumping = direction + '....B.', direction + '....BA'
        trials.append({'id': 'right-b' if args.family == 'second' else 'left-b', 'edits': [
            {'frame': branch + 1, 'length': end - branch, 'buttons': running}]})
        for delay in range(0, maximum + 1, 3):
            for hold in [12, 24, 40]:
                start = branch + 1 + delay
                edits = []
                if delay:
                    edits.append({'frame': branch + 1, 'length': delay, 'buttons': running})
                edits.append({'frame': start, 'length': hold, 'buttons': jumping})
                edits.append({'frame': start + hold, 'length': end - start - hold + 1, 'buttons': running})
                trials.append({'id': f'{args.family}-d{delay:02d}-h{hold}', 'edits': edits})
    elif args.family == 'walk':
        trials.append({'id': 'right-b', 'edits': [
            {'frame': branch + 1, 'length': END - branch, 'buttons': 'R.....B.'}]})
    else:
        directory = ROOT / f'local/experiments/E020/continuation-walk-{args.route}-001'
        manifest = json.loads((directory/'run.json').read_text())
        trace_path = directory/'trace.csv'
        assert manifest['status'] == 'complete'
        assert hashlib.sha256(trace_path.read_bytes()).hexdigest() == manifest['trace_sha256']
        with trace_path.open(newline='') as source:
            rows = [row for row in csv.DictReader(source) if row['id'] == 'right-b']
        anchor = next((int(row['frame']) for row in rows
                       if int(row['x_page'])*256 + int(row['x']) >= 600
                       and row['mode'] == '1' and row['task'] == '3'
                       and row['engine'] == '8'), None)
        assert anchor is not None, 'Pilot did not reach X600; a new committed plan is needed'
        for offset in range(-12, 31, 3):
            for hold in [24, 40]:
                start = anchor + offset
                assert branch < start and start + hold - 1 <= END
                sign = 'm' if offset < 0 else 'p'
                trials.append({'id': f'stair-o{sign}{abs(offset):02d}-h{hold}', 'edits': [
                    {'frame': start, 'length': hold, 'buttons': 'R.....BA'}]})
    config = {'branch_frame': branch, 'end_frame': end, 'trials': trials}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open('x') as output:
        output.write(json.dumps(config, indent=2)+'\n')
    print(json.dumps({'family': args.family, 'route': args.route,
                      'explicit_entries': len(trials), 'X600_anchor': anchor}))


if __name__ == '__main__':
    main()
