#!/usr/bin/env python3
"""Define one exact verified-warp-suffix restoration; never run gameplay."""
import argparse,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PARENT='experiments/E042-top-clip-force-phase/pipe/candidates/k2-restored-tie.fm2'
REFERENCE='experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-local.fm2'
PINS={PARENT:'ca36c8214e8bd7cdf25437d030d5a7782ba978aae4670300850025f4f31d9543',
 REFERENCE:'6550aed18e37b3edd61326edebd36cd5212c7ce662443a80a0624e4690020695'}
EXPECTED='7d9fcab9617ceb8606811c228c6433f7c6ecda11c69acc0c9483edb46c2b9abf'
def sha(raw):return hashlib.sha256(raw).hexdigest()
def build():
 for name,digest in PINS.items():assert sha((ROOT/name).read_bytes())==digest,name
 original=(ROOT/PARENT).read_bytes().splitlines(keepends=True)
 reference=[s for s in (ROOT/REFERENCE).read_bytes().splitlines(keepends=True)if s.startswith(b'|')]
 indices=[i for i,s in enumerate(original)if s.startswith(b'|')]
 assert len(indices)==len(reference)==17868
 output=list(original);changed=[]
 for frame in range(7238,17869):
  i=indices[frame-1];before=original[i].split(b'|');ref=reference[frame-1].split(b'|')
  assert before[:2]==ref[:2] and before[3:]==ref[3:] and before[1]==b'0'
  after=list(before);after[2]=ref[2];output[i]=b'|'.join(after)
  if output[i]!=original[i]:changed.append(frame)
 assert len(changed)==265 and min(changed)==7239 and max(changed)==7999
 assert output[:indices[7237]]==original[:indices[7237]]
 assert all(output[indices[f-1]].split(b'|')[2]==reference[f-1].split(b'|')[2]for f in range(7238,17869))
 data=b''.join(output);assert sha(data)==EXPECTED
 manifest=dict(experiment='E042',stage='finish2',status='defined_not_run',explicit_new_histories=1,conditional_histories=0,
  parent=PARENT,reference=REFERENCE,source_pins=PINS,generator_sha256=sha(Path(__file__).read_bytes()),
  preserved_prefix_through=7237,reference_suffix_from=7238,changed_frames=changed,changed_rows=265,
  input_rows=17868,movie_sha256=EXPECTED,candidate='candidates/k2-verified-warp-suffix.fm2',
  original_start=True,limit=19000,baseline_displayed_finish=17868,
  scope='One deterministic P1 suffix restoration from the full-verified E017 local movie. Every other byte is preserved. Matching recorded room-ready fields are not full-state equality; original-start full replay must test actual completion.')
 return {'candidates/k2-verified-warp-suffix.fm2':data,'inputs.json':(json.dumps(manifest,indent=2)+'\n').encode()}
if __name__=='__main__':
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
 for name,raw in build().items():
  q=HERE/name
  if a.write:q.parent.mkdir(parents=True,exist_ok=True);q.open('xb').write(raw)
  else:assert q.read_bytes()==raw,name
 print('E042 finish2:one exact P1 suffix splice/265 changed rows; prefix7237 and all other bytes preserved. No gameplay.')
