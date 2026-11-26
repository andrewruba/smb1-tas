#!/usr/bin/env python3
"""Define the finite Bowser height/shot continuation; no emulator calls."""
import hashlib, importlib.util, json
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def main():
    movie = ROOT/'local/experiments/E021/reference/happylee-mars608-warpless-3728M.fm2'
    expected = 'a9a3403b639cd30bd06d721ebb44449555ac64f979d95b3ce1c77642bc4ba423'
    assert hashlib.sha256(movie.read_bytes()).hexdigest() == expected
    spec = importlib.util.spec_from_file_location('h', ROOT/'scripts/try_inputs.py')
    h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
    _, lines, indices, inputs = h.read_movie(movie)
    pads = [s.split('|')[2] for s in movie.read_text().splitlines() if s.startswith('|')]
    trials = [dict(id='inherited-noop', edits=[])]
    for hold in (4, 8, 12, 16, 20, 24, 28, 32):
        for shot in range(66973, 66980):
            edits = []
            for f in range(66950, 67118):
                ab = ('A' if 66956 <= f < 66956+hold else '.') if f <= 67007 else pads[f-1][7]
                mask = pads[f-1][:6]+('B' if f >= shot else '.')+ab
                if edits and edits[-1]['buttons'] == mask: edits[-1]['length'] += 1
                else: edits.append(dict(frame=f, length=1, buttons=mask))
            trials.append(dict(id=f'height-{hold:02}-shot-{shot}', edits=edits))
    config = dict(branch_frame=66949, end_frame=67130, trials=trials)
    h.validate_config(config, inputs)
    data = (json.dumps(config, indent=2)+'\n').encode()
    hashes = {t['id']:hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in trials}
    assert len(hashes) == len(set(hashes.values())) == 57
    prior = json.loads((HERE/'bowser-hold-plan.json').read_text())['bowser-hold']['candidates']
    repeats = {k:v for k,v in hashes.items() if v in prior.values()}
    plan = {'bowser-height':dict(parent=str(movie.relative_to(ROOT)), parent_sha256=expected,
            entries=57, config_sha256=hashlib.sha256(data).hexdigest(), candidates=hashes,
            repeated_prior_movies=repeats)}
    for name, blob in [('bowser-height.json', data), ('bowser-height-plan.json', (json.dumps(plan,indent=2)+'\n').encode())]:
        p = HERE/name
        if p.exists(): assert p.read_bytes() == blob
        else: p.write_bytes(blob)
    print('Defined57 height/phase continuations; counted repeats:',len(repeats))

if __name__ == '__main__': main()
