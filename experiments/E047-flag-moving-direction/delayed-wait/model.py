"""Finite source arithmetic only; see ../delayed-wait-audit.md. No emulator APIs."""
import argparse,csv,dataclasses,hashlib,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
PINS={
    'external/smb1-disassembly/src/prg.asm':'01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137',
    'external/smb1-disassembly/src/ram.asm':'c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164',
    'local/reference/smb1-disassembly/smb1.lst':'7632fbed440361dad1e447dbbdc9bd3896b1540e541504e7de195b6a1084eee3',
    'movies/reference/happylee-smb-warps-1715M.fm2':'66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b',
    'local/experiments/E017/physics-baseline-001/trace.csv':'551204508b9b531f15a69e2222653daab85caa1a2b6a32d34d6af648e37aced1',
    'local/experiments/E025/fresh-r000-001/columns.csv':'4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477',
    'local/experiments/E047/pilot-001/run.json':'0a844b4606c134de4f6036f8e022650df38e843a191baafa1d09a15f338fdfac',
    'local/experiments/E047/pilot-001/trace.csv':'3739690499ffdfdc513bd529de413a60f6be39a1b70c7c645f4f0383eba5db75',
}

@dataclasses.dataclass(frozen=True)
class S:
    x16:int
    speed:int=40
    force:int=80
    cache:int=40
    moving:int=1
    facing:int=1
    collision:int=255
    state:int=1
    running:int=40
    timer:int=0

def motion(s,saved,jump=False):
    x,v,f,c,m,face,coll,st,run,timer=dataclasses.astuple(s)
    timer=max(0,timer-1)
    lr=saved&3
    if st==0 and saved&4 and lr:lr=0
    if jump:
        if st!=0 or c>=25:return None
        st=1
    ground=st==0
    running_mode=(not ground and c>=25) or (ground and lr==m and (saved&64 or timer))
    if running_mode:
        cap=40;friction=228
        if ground and saved&64:timer=10
    else:cap=24;friction=208 if run or c>=33 else 152
    if face!=m:friction*=2
    if ground:
        if c>=28:run=c
        elif saved&127:
            if saved&3==m:run=0
            elif c<11:m=face;v=0;f=0
        if lr:face=lr
    if ground or lr:
        effective=lr&coll
        direction=(1 if effective&1 else -1) if effective else (1 if v<0 else -1)
        if effective or v:
            v,f=divmod(v*256+f+direction*friction,256)
            v=min(v,cap) if direction>0 else max(v,-cap)
        c=abs(v)
    x+=v
    if v:m=1 if v>0 else 2
    return S(x,v,f,c,m,face,coll,st,run,timer)

def tile(x,y):
    if 208<=y<240:return 0x54
    if 3168<=x<3184:
        if 32<=y<48:return 0x24
        if 48<=y<192:return 0x25
        if 192<=y<208:return 0x61
    return 0

def background(s,y,rising,target_y,target_state):
    x,v,f,c,m,face,coll,st,run,timer=dataclasses.astuple(s)
    coll=255
    if st in (0,3):st=2
    if rising and y%16>=4 and tile(x//16+8,y+18):return None
    def impede(counter):
        nonlocal x,v,coll
        if counter==1:
            if v>=0:x-=16;v=0
            coll&=254
        else:
            if v<=0:x+=16;v=0
            coll&=253
    foot=tile(x//16+3,y+32) or tile(x//16+12,y+32)
    if foot and foot not in (0x24,0x25,0x26) and not rising:
        if y%16>=5:
            impede(m)
            return S(x,v,f,c,m,face,coll,st,run,timer) if st==target_state and y==target_y else None
        y&=240;st=0
    if y!=target_y:return None
    for dx,counter in [(2,2),(13,1)]:
        t=tile(x//16+dx,y+24)
        if not t:continue
        if t in (0x24,0x25,0x26):
            if 6<=x//16%16<10:x=3161*16+x%16;v=0;f=0;face=1;st=3
            break
        impede(counter);break
    return S(x,v,f,c,m,face,coll,st,run,timer) if st==target_state else None

def step(s,saved,index,delayed=True):
    ys=[165,169,173,177]+([176] if delayed else [])+[172,168,164]
    jump_index=5 if delayed else 4
    target=0 if index in ([3,4] if delayed else [3]) else (3 if index==len(ys)-1 else 1)
    nxt=motion(s,saved,jump=index==jump_index)
    if nxt is None:return None
    return background(nxt,ys[index],index>=jump_index,176 if index in ([3,4] if delayed else [3]) else ys[index],target)

def extract(b):
    return S(b[0x6d]*4096+b[0x86]*16+b[0x400]//16,b[0x57] if b[0x57]<128 else b[0x57]-256,b[0x705],b[0x700],b[0x45],b[0x33],b[0x490],b[0x1d],b[0x703],b[0x783])

def walk(s,count=77):
    # Two ordinary timed pole switches: +18px, facing2; old RunningTimer expires.
    s=dataclasses.replace(s,x16=s.x16+18*16,facing=2,state=0,timer=0)
    result=[]
    for _ in range(count):
        s=motion(s,1);result.append(s)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Regenerate compact arithmetic results; default checks them')
    args=parser.parse_args()
    for path,digest in PINS.items():assert hashlib.sha256((ROOT/path).read_bytes()).hexdigest()==digest,path
    trace=ROOT/'local/experiments/E047/pilot-001/trace.csv'
    rows={(r['episode_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in csv.DictReader(trace.open())}
    old={int(r['frame']):r for r in csv.DictReader((ROOT/'local/experiments/E017/physics-baseline-001/trace.csv').open())}
    mapping={'x_speed':0x57,'x_force':0x705,'x_absolute':0x700,'moving':0x45,'facing':0x33,'collision':0x490,'state':0x1d,'running_speed':0x703,'running_timer':0x783,'x_page':0x6d,'x':0x86,'x_sub':0x400}
    def oldstate(frame):
        b=bytearray(2048)
        for k,a in mapping.items():b[a]=int(old[frame][k])
        return extract(b)
    air_checks=0
    for name,F,last in [('baseline',80,0),('grab-right',80,1),('phase-six',168,0),('phase-six-grab-right',168,1)]:
        s=S(3155*16+15,force=F)
        for i,lr in enumerate([0,3,0,1,3,0,last]):
            s=step(s,lr|(128 if i==4 else 0),i,False)
            assert s==extract(rows[name,1282+i]),(name,1282+i,s,extract(rows[name,1282+i]))
            air_checks+=10
    ground_checks=0
    for frame in [1086,1176,1337,1338,1339,1340]:
        s=motion(oldstate(frame-1),int(old[frame]['saved_pad']))
        expected=oldstate(frame)
        for field in ['x16','speed','force','cache','moving','facing','running','timer']:
            assert getattr(s,field)==getattr(expected,field),(frame,field,s,expected);ground_checks+=1
    walk_checks=0
    for name in ['baseline','phase-six-grab-right']:
        result=walk(extract(rows[name,1288]))
        for i,s in enumerate(result):
            frame=1337+i
            if name=='baseline':e=oldstate(frame)
            elif (name,frame) in rows:e=extract(rows[name,frame])
            else:continue
            for k in ['x16','speed','force','cache','moving','facing','running','timer']:
                assert getattr(s,k)==getattr(e,k),(name,frame,k,s,e);walk_checks+=1
    frontier={S(3155*16+15,force=F):(F,()) for F in range(0,256,4)}
    layers=[]
    wait_masks=[lr|b|u|d for lr in range(4) for b in (0,64) for u in (0,8) for d in (0,4)]
    for i in range(8):
        masks=wait_masks if i==4 else list(range(4))
        out={};accepted=0
        for s,(F,path) in frontier.items():
            for mask in masks:
                saved=mask|(128 if i==5 else 0)
                n=step(s,saved,i)
                if n is not None:accepted+=1;out.setdefault(n,(F,path+(saved,)))
        layers.append(dict(frame=1282+i,input_states=len(frontier),evaluations=len(frontier)*len(masks),accepted=accepted,output_states=len(out)))
        frontier=out
    ranked=[]
    for s,(F,path) in frontier.items():
        final=walk(s)[-1]
        ranked.append(dict(grab=dataclasses.asdict(s),force1281=F,masks=path,castle_x1414=final.x16/16,gate_passes=final.x16//16>=3267))
    ranked.sort(key=lambda r:r['castle_x1414'],reverse=True)
    witness=S(3155*16+15,force=80)
    witness_masks=[0,3,0,1,2,128,0,1]
    for i,mask in enumerate(witness_masks):witness=step(witness,mask,i);assert witness is not None
    report=dict(scope='One ground wait1286, freshA1287, fixed originalY through1285, firstY164grab1289; no gameplay.',
        source_sha256=PINS,
        domain=dict(start_forces=list(range(0,256,4)),start_x=3155.9375,frames=list(range(1282,1290)),
                    wait_frame=1286,wait_masks=wait_masks,fresh_A_frame=1287,other_horizontal_masks=[0,1,2,3],
                    possible_sequences_before_pruning=64*4**4*32*4**3),
        validations=dict(air_values=air_checks,ground_values=ground_checks,walk_values=walk_checks),layers=layers,
        enumeration={k:sum(x[k] for x in layers) for k in ['input_states','evaluations','accepted','output_states']},
        survivors=len(ranked),moving1_survivors=sum(r['grab']['moving']==1 for r in ranked),
        passing=sum(r['gate_passes'] for r in ranked),best=ranked[:3],
        maximum_surviving_cached_speed=max(r['grab']['cache'] for r in ranked),
        by_running_moving={str(key):max(r['castle_x1414'] for r in ranked if (r['grab']['running'],r['grab']['moving'])==key) for key in sorted({(r['grab']['running'],r['grab']['moving']) for r in ranked})},
        simple_source_witness=dict(force1281=80,masks1282_through1289=witness_masks,grab=dataclasses.asdict(witness),
                                  x1414=walk(witness)[-1].x16/16,x1415_before_collision=walk(witness,78)[-1].x16/16),
        script_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest())
    encoded=json.dumps(report,indent=2)+'\n'
    if args.write:(HERE/'results.json').write_text(encoded)
    else:assert (HERE/'results.json').read_text()==encoded,'Arithmetic results differ'
    print(json.dumps({k:report[k] for k in ['validations','enumeration','survivors','moving1_survivors','passing','by_running_moving']},indent=2))

if __name__=='__main__':main()
