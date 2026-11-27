#!/usr/bin/env python3
"""Check the unchanged E057 core and separately frozen block-dispatch appendix."""
import json,subprocess,sys
from check_v2 import HERE,ROOT,sha,check

def combined():
    result=check()
    appendix=HERE/'block-dispatch'
    definition=json.loads((appendix/'definition.json').read_text())
    for path,digest in definition['files_sha256'].items():assert sha(ROOT/path)==digest,path
    p=subprocess.run([sys.executable,str(appendix/'audit.py')],cwd=ROOT,text=True,capture_output=True,timeout=60)
    assert p.returncode==0 and not p.stderr,(p.stdout,p.stderr)
    facts=json.loads((appendix/'facts.json').read_text())
    assert (facts['column_rows'],facts['dispatch_locations_count'],facts['item_or_vine_locations_count'])==(2044,74,21)
    assert facts['coin_above_dispatch_locations']==[]
    for path,key in [('external/smb1-disassembly/src/prg.asm','source_sha256'),('local/experiments/E025/fresh-r000-001/columns.csv','columns_sha256')]:
        assert result['source_input_sha256'][path]==facts[key]
    result.update(status='verified_three_core_checks_and_block_appendix',appendix_package_pins=len(definition['files_sha256']))
    result['summaries'].append(dict(arm='block-dispatch',report=p.stdout.strip()))
    return result

if __name__=='__main__':print(json.dumps(combined(),indent=2))
