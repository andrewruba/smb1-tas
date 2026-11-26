#!/usr/bin/env python3
"""Finite E019 vine family definitions; no emulator launches."""
import argparse,json
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('family',choices=['observe']);p.add_argument('--out',type=Path,required=True);a=p.parse_args()
if a.family=='observe':c={'branch_frame':6980,'end_frame':7140,'trials':[{'id':'noop','edits':[]}]}
a.out.parent.mkdir(parents=True,exist_ok=True);a.out.write_text(json.dumps(c,indent=2)+'\n');print(len(c['trials']))
