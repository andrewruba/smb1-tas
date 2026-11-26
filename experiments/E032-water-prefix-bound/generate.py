#!/usr/bin/env python3
"""Define synthetic real-game checks for E032's broader horizontal model."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = ROOT/'movies/reference/happylee-smb-warps-1715M.fm2'
SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'


def compress(masks):
    result = []
    for f, mask in sorted(masks.items()):
        if result and result[-1]['buttons'] == mask and result[-1]['frame'] + result[-1]['length'] == f:
            result[-1]['length'] += 1
        else:
            result.append(dict(frame=f, length=1, buttons=mask))
    return result


def build():
    trials = [dict(id='inherited-noop', edits=[])]
    for label, mask in [('r','R.......'), ('lr','RL......'), ('l','.L......'),
                        ('rd','R.D.....'), ('rda','R.D....A'), ('b','......B.')]:
        trials.append(dict(id='sustained-'+label,
                           edits=[dict(frame=16720, length=41, buttons=mask)]))
    for stroke in (16720,16742):
        masks = {f: ('RL......' if f % 2 == 0 else 'R.......') for f in range(16720,16761)}
        for f in range(stroke,stroke+8): masks[f] = masks[f][:-1]+'A'
        trials.append(dict(id=f'alternating-a{stroke}', edits=compress(masks)))
    for stroke in (16721,16725,16729,16731,16735):
        masks = {f: ('RL......' if f == 16720 or 16737 <= f <= 16748 else 'R.......' if f < 16737 else '........')
                 for f in range(16720,16802)}
        for f in range(stroke,stroke+8): masks[f] = masks[f][:-1]+'A'
        trials.append(dict(id=f'gap-stroke-{stroke}', edits=compress(masks)))
    for label, mask in [('rd','R.D.....'), ('b','......B.'), ('neutral','........')]:
        trials.append(dict(id='threshold-'+label, edits=[dict(frame=16737,length=1,buttons=mask)]))
    assert len(trials) == 17
    return dict(branch_frame=16719,end_frame=17950,
                target={'0x075f':7,'0x075c':3,'0x0770':2,'0x0772':0},trials=trials)


def main():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest() == SHA
    spec = importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py')
    h = importlib.util.module_from_spec(spec); spec.loader.exec_module(h)
    _, lines, indices, inputs = h.read_movie(PARENT)
    config = build(); h.validate_config(config,inputs)
    hashes = {t['id']:hashlib.sha256(h.edited_movie(lines,indices,t)).hexdigest() for t in config['trials']}
    config_data = (json.dumps(config,indent=2)+'\n').encode()
    plan = dict(parent=str(PARENT.relative_to(ROOT)),parent_sha256=SHA,
        initial_entries=17,distinct_movies=len(set(hashes.values())),conditional_input_ceiling=512,
        initial_reobservations=17,branch_frame=16719,end_frame=17950,
        model_first=16720,model_last=16760,model_state_limit=200000,model_transition_limit=20000000,
        config_sha256=hashlib.sha256(config_data).hexdigest(),candidate_sha256=hashes)
    for name,data in [('validation-inputs.json',config_data),('plan.json',(json.dumps(plan,indent=2)+'\n').encode())]:
        path=HERE/name
        if path.exists(): assert path.read_bytes()==data,name
        else:path.write_bytes(data)
    print(json.dumps({k:plan[k] for k in ['initial_entries','distinct_movies','conditional_input_ceiling']}))


if __name__ == '__main__': main()
