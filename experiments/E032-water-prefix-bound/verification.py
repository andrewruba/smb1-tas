#!/usr/bin/env python3
"""Check the two root-run original-start FCEUX diagnostic replays."""
import argparse
import collections
import csv
import io
import json
import re
from pathlib import Path

import model

HERE,ROOT=model.HERE,model.ROOT
LOCAL=ROOT/'local/experiments/E032'


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    watched={name:int(addr,16) for name,addr in re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}",(HERE/'observe.lua').read_text())}
    rows=collections.defaultdict(dict)
    for row in csv.DictReader((LOCAL/'validation-observed-001/checkpoints.csv').open()):
        name=row.pop('trial_id');r={k:int(v) for k,v in row.items()};rows[name][r['frame']]=r
    branch=bytes.fromhex((LOCAL/'validation-observed-001/branch-ram.hex').read_text().strip())
    summaries,hooks=[],[]
    for name,directory in [('sustained-l','fceux-left-001'),('sustained-rda','fceux-rda-001')]:
        out=LOCAL/directory;m=json.loads((out/'validation.json').read_text())
        assert m['status']=='complete' and m['original_start'] and m['new_input_trials']==0
        assert m['first']==16719 and m['last']==16760
        assert m['hashes']['movie']==model.sha(HERE/'candidates'/(name+'.fm2'))
        assert m['hashes']['driver']==model.sha(HERE/'verify.py')
        assert m['hashes']['worker']==model.sha(HERE/'verify.lua')
        tc=json.loads((ROOT/'toolchain.json').read_text())
        assert m['hashes']['emulator']==tc['fceux']['binary_sha256']
        assert m['hashes']['game_source']==model.sha(ROOT/'external/smb1-disassembly/src/prg.asm')
        for filename,digest in m['outputs'].items():assert model.sha(out/filename)==digest
        actual=list(csv.DictReader((out/'trace.csv').open()))
        assert [int(r['frame']) for r in actual]==list(range(16719,16761))
        assert set(watched)==set(rows[name][16720])-{'frame'}
        for r in actual:
            f=int(r['frame']);ram=bytes.fromhex(r['ram_hex']);assert len(ram)==2048
            if f==16719:assert ram==branch
            else:assert all(ram[addr]==rows[name][f][key] for key,addr in watched.items()),(name,f)
        for r in csv.DictReader((out/'hooks.csv').open()):
            f=int(r['frame'])
            if f not in (16720,16721,16722,16736):continue
            ram=bytes.fromhex(r['ram_hex'])
            hooks.append(dict(trial_id=name,frame=f,site=r['site'],cpu_a=int(r['cpu_a']),cpu_x=int(r['cpu_x']),cpu_y=int(r['cpu_y']),cpu_p=int(r['cpu_p']),
                **{k:ram[watched[k]] for k in ['speed','force','abs_speed','facing','moving','running_speed','state','lr','ud','ab','saved_pad','friction_hi','friction_lo','max_left','max_right']}))
        summaries.append(dict(trial_id=name,manifest=m,manifest_sha256=model.sha(out/'validation.json'),
            original_start=True,full_branch_matching_bytes=2048,compared_frames=41,watched_ram_fields=len(watched),
            frame_counter_excluded_from_ram_fields=True))
    evidence=dict(status='passed',original_start_replays=2,first=16719,last=16760,
        after_frame_comparisons=82,watched_ram_fields=len(watched),full_branch_matching_bytes_per_replay=2048,
        replays=summaries,scope='Independent diagnostic replay validates selected negative-speed and Down-filtered water histories. No changed movie completion or record gain is claimed.')
    out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=list(hooks[0]),lineterminator='\n');w.writeheader();w.writerows(hooks)
    products={'evidence/verification.json':(json.dumps(evidence,indent=2)+'\n').encode(),
              'evidence/instruction-checkpoints.csv':out.getvalue().encode()}
    for name,data in products.items():
        path=HERE/name
        if a.write:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        else:assert path.read_bytes()==data,name
    print(f'Two original-start FCEUX replays: 82 frames × {len(watched)} RAM fields and two full branch snapshots match.')


if __name__=='__main__':main()
