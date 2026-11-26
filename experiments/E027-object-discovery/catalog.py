#!/usr/bin/env python3
"""Rebuild compact E027 evidence from hashed, read-only local trial outputs."""
import argparse,csv,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1];LOCAL=ROOT/'local/experiments/E027'
FAMILIES=['lift','carry','stomp','lift-boundary','carry-boundary','roof-traverse']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sx(n):return n if n<128 else n-256
def xpos(b):return 256*b[0x6d]+b[0x86]+b[0x400]/256
def ypos(b):return 256*(b[0xb5]-1)+b[0xce]
def cam(b):return 256*b[0x71a]+b[0x71c]
def active(b):return b[0x770]==1 and b[0x772]==3 and b[0xe]==8
# Restrict coordinate deltas to normal gameplay in the same area and destination.
def comparable(a,b):return active(a) and active(b) and all(a[i]==b[i] for i in [0x75f,0x75c,0x750,0x74e])
def platforms(b):return [i for i in range(6) if b[0xf+i] and 0x24<=b[0x16+i]<=0x2c and b[0x3a2+i]!=255]
def load(p):
 out={}
 with p.open() as f:
  for r in csv.DictReader(f):out.setdefault(r['id'],[]).append((int(r['frame']),bytes.fromhex(r['ram_hex'])))
 return out

def screen(family,id,rows,seed,base):
 b=rows[-1][1];bb=base[-1][1];support=[];above=[];carrypos=[];carryneg=[];steps=[];jumps=[];firstcross=None;firstwarp=None;firstwarp4=None;last=seed
 for f,cur in rows:
  ps=platforms(cur)
  if active(cur) and ps:
   support.append(f)
   if cur[0xb5]==0 and cur[0x1d]==0:above.append(f)
   if any(cur[0x16+i]==0x28 for i in ps):
    if sx(cur[0x3a1])>0:carrypos.append(f)
    if sx(cur[0x3a1])<0:carryneg.append(f)
  if comparable(last,cur):steps.append(xpos(cur)-xpos(last))
  if sx(last[0x9f])>=0 and sx(cur[0x9f])<0:jumps.append(f)
  if firstcross is None and active(cur) and cur[0x75f]==0 and cur[0x75c]==1 and cur[0x750]==37 and xpos(cur)>=2688:firstcross=(f,ypos(cur),cur[0x1d])
  if firstwarp is None and cur[0x6d6]:firstwarp=f
  if firstwarp4 is None and cur[0x6d6]==4:firstwarp4=f
  last=cur
 return dict(family=family,id=id,end_frame=rows[-1][0],final_x=xpos(b),final_y=ypos(b),final_y_high=b[0xb5],final_state=b[0x1d],final_engine=b[0xe],final_task=b[0x772],final_camera=cam(b),final_speed=sx(b[0x57]),final_world=b[0x75f]+1,final_level=b[0x75c]+1,final_area_pointer=b[0x750],end_delta_reference='inherited parent',end_x_delta=xpos(b)-xpos(bb) if comparable(b,bb) else '',end_camera_delta=cam(b)-cam(bb) if comparable(b,bb) else '',support_frames=len(support),above_screen_support_frames=len(above),first_above_support=above[0] if above else '',last_above_support=above[-1] if above else '',positive_carry_frames=len(carrypos),negative_carry_frames=len(carryneg),max_active_step=max(steps) if steps else '',min_active_step=min(steps) if steps else '',upward_events=';'.join(map(str,jumps)),first_x2688=firstcross[0] if firstcross else '',y_at_x2688=firstcross[1] if firstcross else '',state_at_x2688=firstcross[2] if firstcross else '',first_warp_control=firstwarp or '',first_warp_control4=firstwarp4 or '')

def state(f,b,case):
 return dict(case=case,frame=f,x=xpos(b),y=ypos(b),y_high=b[0xb5],state=b[0x1d],speed=sx(b[0x57]),y_speed=sx(b[0x9f]),force=b[0x705],camera=cam(b),offscreen=b[0x3d0],platform_scroll=sx(b[0x3a1]),platform_slots=';'.join(map(str,platforms(b))),slot0_y=b[0xcf],slot0_flag=b[0x3a2],slot1_y=b[0xd0],slot1_flag=b[0x3a3],engine=b[0xe],task=b[0x772],warp_control=b[0x6d6])
def csvdata(rows):
 import io
 s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator="\n");w.writeheader();w.writerows(rows);return s.getvalue()
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args();summary=[];screening=[];allrows={};checkpoints=[]
 for family in FAMILIES:
  run=LOCAL/(family+'-001')
  if not (run/'run.json').exists():continue
  m=json.loads((run/'run.json').read_text());assert m['status']=='complete' and (run/'complete.txt').read_text()=='ok\n'
  assert sha(HERE/(family+'.json'))==m['hashes']['config'];assert sha(HERE/'run.lua')==m['hashes']['worker']
  driver='traverse_run.py' if family=='roof-traverse' else ('boundary_run.py' if family.endswith('boundary') else 'run.py')
  assert sha(HERE/driver)==m['hashes']['driver'];assert sha(ROOT/m['parent_movie'])==m['hashes']['movie']
  assert sha(ROOT/'external/smb1-disassembly/src/prg.asm')==m['hashes']['game_source']
  for name,want in m['output_sha256'].items():assert sha(run/name)==want
  assert sha(run/'branch-ram.hex')==m['branch_ram_sha256']
  cfg=json.loads((HERE/(family+'.json')).read_text());rs=load(run/'trace.csv');allrows[family]=rs
  ids=[t['id'] for t in cfg['trials']];assert set(rs)==set(ids+['baseline']);assert len(ids)==m['explicit_entries']
  assert rs['inherited-noop']==rs['baseline']
  for id,rows in rs.items():
   assert [f for f,b in rows]==list(range(m['branch_frame']+1,m['end_frame']+1));assert all(len(b)==2048 for f,b in rows)
  for id,want in m['candidate_sha256'].items():assert sha(run/'candidates'/(id+'.fm2'))==want
  seed=bytes.fromhex((run/'branch-ram.hex').read_text());assert len(seed)==2048
  for id in ids:screening.append(screen(family,id,rs[id],seed,rs['baseline']))
  for id,rh in ((r['id'],r['ram_hex']) for r in csv.DictReader((run/'results.csv').open())):assert bytes.fromhex(rh)==rs[id][-1][1]
  summary.append(dict(family=family,explicit_entries=len(ids),automatic_controls=m['automatic_controls'],branch=m['branch_frame'],horizon=m['end_frame'],commit=m['git']['commit'],run_manifest_sha256=sha(run/'run.json'),run_manifest=m,noop_all_ram_match=True,restored_baseline_all_ram_match=True))
 allhashes={h for m in summary for h in m['run_manifest']['candidate_sha256'].values()}
 for f in (HERE/'candidates').glob('*.fm2'):assert sha(f) in allhashes, str(f)
 checks={'lift-boundary':{'lift-brake12-l':[3666,3667,3700,3701,3702,3714,3740]},'carry-boundary':{'carry-brake15647-h08':[15666,15720,15770,15810,15860]},'roof-traverse':{'roof-f3598-l24-a24':[3598,3621,3622,3660,3679,3710,3820],'roof-f3649-l24-a08':[3649,3666,3667,3672,3673,3706,3759,3820]},'stomp':{'inherited-noop':[8197,8211,8227,8228,8250],'stomp-f8193-m0':[8197,8211,8227,8228,8250]}}
 for family,ids in checks.items():
  for id,frames in ids.items():
   if id not in allrows.get(family,{}):continue
   checkpoints.extend(state(f,b,family+'/'+id) for f,b in allrows[family][id] if f in frames)
 verification=[];hookrows=[]
 for case,family,id in [('lift','lift-boundary','lift-brake12-l'),('carry','carry-boundary','carry-brake15647-h08'),('roof','roof-traverse','roof-f3649-l24-a08')]:
  out=LOCAL/('fceux-'+case+'-001')
  if not (out/'validation.json').exists():continue
  m=json.loads((out/'validation.json').read_text());assert m['status']=='complete';assert sha(HERE/'verify.lua')==m['hashes']['worker'];assert sha(HERE/('roof_verify.py' if case=='roof' else 'verify.py'))==m['hashes']['driver'];assert sha(HERE/'candidates'/(id+'.fm2'))==m['hashes']['movie']
  for name,want in m['output_sha256'].items():assert sha(out/name)==want
  native=dict(allrows[family][id]);branch=json.loads((LOCAL/(family+'-001')/'run.json').read_text())['branch_frame'];native[branch]=bytes.fromhex((LOCAL/(family+'-001')/'branch-ram.hex').read_text())
  replay=list(csv.DictReader((out/'trace.csv').open()));assert [int(r['frame']) for r in replay]==list(range(m['first'],m['last']+1))
  for r in replay:assert bytes.fromhex(r['ram_hex'])==native[int(r['frame'])]
  if case=='lift':
   seen=set();partial=full=0
   for r in csv.DictReader((out/'hooks.csv').open()):
    b=bytes.fromhex(r['ram_hex'])
    if r['site']!='ExCPV' or b[0xb5]!=0:continue
    carry=int(r['cpu_p'])&1;assert carry==(b[0x3d0]>=240)
    partial+=b[0x3d0]<240;full+=b[0x3d0]>=240
    key=(b[0x3d0],carry)
    if key not in seen:
     seen.add(key);hookrows.append(dict(frame=int(r['frame']),site=r['site'],cpu_p=int(r['cpu_p']),carry=carry,y_high=b[0xb5],y_byte=b[0xce],offscreen_bits=b[0x3d0]))
   assert partial>0 and full>0
  verification.append(dict(case=case,frames=len(replay),all_2048_ram_bytes_match=True,manifest_sha256=sha(out/'validation.json'),manifest=m))
 bp=ROOT/'local/experiments/E025/fresh-r000-001';bm=json.loads((bp/'validation.json').read_text());assert bm['status']=='complete';assert sha(bp/'trace.csv')==bm['output_sha256']['trace.csv']
 baseline=[]
 for r in csv.DictReader((bp/'trace.csv').open()):
  if int(r['frame']) in [3491,3594,3710,3759,3779,3820,3981,15642,15797,15917]:baseline.append({k:r[k] for k in ['frame','world','level','task','engine','state','area_pointer','x_page','x','x_sub','y','y_high','camera_page','camera_x']})
 evidence=dict(schema_version=1,r000_reference=dict(path=str(bp.relative_to(ROOT)),trace_sha256=sha(bp/'trace.csv'),manifest_sha256=sha(bp/'validation.json')),explicit_entries=sum(r['explicit_entries'] for r in summary),automatic_controls=sum(r['automatic_controls'] for r in summary),initial_entries=sum(r['explicit_entries'] for r in summary if r['family']!='roof-traverse'),conditional_entries=sum(r['explicit_entries'] for r in summary if r['family']=='roof-traverse'),families=summary,original_start_fceux=verification,full_run_or_next_section_gain_measured=False)
 outputs={'r000-checkpoints.csv':csvdata(baseline),'summary.json':json.dumps(evidence,indent=2)+'\n','screening.csv':csvdata(screening),'checkpoints.csv':csvdata(checkpoints),'vertical-guard.csv':csvdata(hookrows)}
 dest=HERE/'evidence';dest.mkdir(exist_ok=True)
 for name,content in outputs.items():
  path=dest/name
  if a.write:path.write_text(content)
  else:assert path.read_text()==content, str(path)+' differs'
 print(json.dumps({k:evidence[k] for k in ['explicit_entries','automatic_controls','initial_entries','conditional_entries']}));print('FCEUX full-RAM matched frames:',sum(r['frames'] for r in verification))
if __name__=='__main__':main()
