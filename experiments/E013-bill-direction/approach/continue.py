#!/usr/bin/env python3
"""Follow selected Bill-fraction setups through the 8-3 control-ready target."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
spec=importlib.util.spec_from_file_location('approach_generate',HERE/'generate.py');g=importlib.util.module_from_spec(spec);spec.loader.exec_module(g)
IDS=['p12148-l-n1','p12148-lb-n1','p12168-l-n1','p12168-lb-n1','p12168-l-n2','p12168-lb-n2','p12172-l-n2','p12172-lb-n2','p12192-l-n4','p12192-lb-n4']
TARGET={'0x075f':7,'0x075c':2,'0x0770':1,'0x0772':3,'0x000e':8,'0x074e':1,'0x0750':33,'0x0751':8}
def generate():
 original=g.generate('steering');indexed={t['id']:t for t in original['trials']}
 return dict(branch_frame=12120,end_frame=13250,target=TARGET,trials=[dict(id='noop',edits=[])]+[indexed[x] for x in IDS])
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('--out',type=Path,required=True);a=p.parse_args();a.out.parent.mkdir(parents=True,exist_ok=True)
 with a.out.open('x') as f:f.write(json.dumps(generate(),indent=2)+'\n')
