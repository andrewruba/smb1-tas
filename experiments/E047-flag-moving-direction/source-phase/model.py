"""Read ../source-phase-audit.md for the conditional domain. No emulator calls."""
import argparse
import csv
import dataclasses
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PINS = {
    'external/smb1-disassembly/src/prg.asm':'01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137',
    'external/smb1-disassembly/src/ram.asm':'c1a7eb70dc551df7a92c03daaad9f0177368a802e34823de39c0f1d3af0ca164',
    'local/reference/smb1-disassembly/smb1.lst':'7632fbed440361dad1e447dbbdc9bd3896b1540e541504e7de195b6a1084eee3',
    'movies/reference/happylee-smb-warps-1715M.fm2':'66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b',
    'local/experiments/E017/physics-baseline-001/trace.csv':'551204508b9b531f15a69e2222653daab85caa1a2b6a32d34d6af648e37aced1',
    'local/experiments/E025/fresh-r000-001/columns.csv':'4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477',
    'local/experiments/E047/pilot-001/run.json':'0a844b4606c134de4f6036f8e022650df38e843a191baafa1d09a15f338fdfac',
    'local/experiments/E047/pilot-001/trace.csv':'3739690499ffdfdc513bd529de413a60f6be39a1b70c7c645f4f0383eba5db75',
}
PRE_Y = (165,169,173,177,172,168,164)
POST_Y = (165,169,173,176,172,168,164)
POST_STATE = (1,1,1,0,1,1,3)

@dataclasses.dataclass(frozen=True)
class S:
    x16:int
    speed:int=40
    force:int=80
    cache:int=40
    moving:int=1
    collision:int=255
    state:int=1

def tile(x,y):
    if 208 <= y < 240:return 0x54
    if 3168 <= x < 3184:
        if 32 <= y < 48:return 0x24
        if 48 <= y < 192:return 0x25
        if 192 <= y < 208:return 0x61
    return 0

def step(s,lr,index):
    """Return next conditioned state, or None when the vertical/contact domain fails."""
    x,v,f,c,m,coll,st=dataclasses.astuple(s)
    if index==4:
        if st!=0 or c>=25:return None
        st=1  # fresh A1286 changes state before physics/movement dispatch
    elif st!=1:return None
    friction=(228 if c>=25 else 208)*(1 if m==1 else 2)
    cap=40 if c>=25 else 24
    if lr:
        effective=lr&coll
        direction=(1 if effective&1 else -1) if effective else (1 if v<0 else -1)
        if effective or v:
            total=v*256+f+direction*friction
            v,f=divmod(total,256)
            v=min(v,cap) if direction>0 else max(v,-cap)
        c=abs(v)
    x+=v
    if v:m=1 if v>0 else 2
    coll=255
    y=PRE_Y[index]
    rising=index>=4
    # A solid/climb head hit changes the prescribed rising trajectory.
    if rising and y%16>=4 and tile(x//16+8,y+18):return None

    def impede(counter):
        nonlocal x,v,coll
        if counter==1:
            if v>=0:x-=16;v=0
            coll &= 254
        else:
            if v<=0:x+=16;v=0
            coll &= 253

    foot=tile(x//16+3,y+32) or tile(x//16+12,y+32)
    if foot and foot not in (0x24,0x25,0x26) and not rising:
        if y%16>=5:
            impede(m)
            return S(x,v,f,c,m,coll,st) if st==POST_STATE[index] else None
        y &= 240
        st=0
    if y!=POST_Y[index]:return None
    for dx,counter in [(2,2),(13,1)]:
        t=tile(x//16+dx,y+24)
        if not t:continue
        if t in (0x24,0x25,0x26):
            if 6<=x//16%16<10:
                x=3161*16+x%16;v=0;f=0;st=3
            # First nonempty side probe returns, including failed thin-pole test.
            break
        impede(counter)
        break
    if st!=POST_STATE[index]:return None
    return S(x,v,f,c,m,coll,st)

def run(initial_force,loss16,masks):
    s=S(3155*16+15-loss16,force=initial_force)
    result=[]
    for i,lr in enumerate(masks):
        s=step(s,lr,i)
        if s is None:return None
        result.append(s)
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true',help='Write compact arithmetic results; default verifies them')
    args=parser.parse_args()
    for name,digest in PINS.items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    # Force-only preparations preserve every inherited non-horizontal bit.
    fm=[line for line in (ROOT/'movies/reference/happylee-smb-warps-1715M.fm2').read_text().splitlines() if line.startswith('|')]
    old={int(r['frame']):r for r in csv.DictReader((ROOT/'local/experiments/E017/physics-baseline-001/trace.csv').open())}
    for a,b,face in [(1214,1230,2),(1234,1280,1)]:
        for frame in range(a,b+1):
            assert fm[frame-1].split('|')[2][:2]=='..',frame
            assert all(int(old[frame][k])==v for k,v in [('state',1),('x_speed',40),('x_absolute',40),('facing',face),('moving',1),('collision',255)]),frame
    assert {(80-56*k-28*n)%256 for k in range(18) for n in range(48)}==set(range(0,256,4))
    trace=ROOT/'local/experiments/E047/pilot-001/trace.csv'
    rows={(r['episode_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in csv.DictReader(trace.open())}
    checks=0
    for name,force,last in [('baseline',80,0),('grab-right',80,1),('phase-six',168,0),('phase-six-grab-right',168,1)]:
        result=run(force,0,[0,3,0,1,3,0,last])
        assert result is not None,name
        for i,s in enumerate(result):
            b=rows[name,1282+i]
            expected=(b[0x6d]*4096+b[0x86]*16+b[0x400]//16,
                      b[0x57] if b[0x57]<128 else b[0x57]-256,b[0x705],b[0x700],b[0x45],b[0x490],b[0x1d])
            assert dataclasses.astuple(s)==expected,(name,1282+i,s,expected)
            assert b[0x33]==1 and b[0x703]==40 and b[0xce]==POST_Y[i]
            checks+=10
    summaries=[]
    layers=[dict(frame=1282+i,expanded_states=0,mask_evaluations=0,accepted_transitions=0,distinct_outputs=0) for i in range(7)]
    for loss in range(16):
        frontier={S(3155*16+15-loss,force=f):(f,()) for f in range(0,256,4)}
        sizes=[len(frontier)]
        for index in range(7):
            following={}
            layers[index]['expanded_states']+=len(frontier)
            layers[index]['mask_evaluations']+=4*len(frontier)
            for s,(f,path) in frontier.items():
                for lr in range(4):
                    nxt=step(s,lr,index)
                    if nxt is not None:
                        layers[index]['accepted_transitions']+=1
                        following.setdefault(nxt,(f,path+(lr,)))
            layers[index]['distinct_outputs']+=len(following)
            frontier=following;sizes.append(len(frontier))
        eligible=[(s,w) for s,w in frontier.items() if s.moving==1]
        best=sorted(eligible,key=lambda sw:sw[0].x16,reverse=True)
        summaries.append(dict(loss_sixteenths=loss,layer_states=sizes,
            final_distinct_states=len(frontier),moving1_states=len(best),
            maximum_fraction=(best[0][0].x16%16)/16 if best else None,
            best_witness=dict(state=dataclasses.asdict(best[0][0]),start_force=best[0][1][0],masks=best[0][1][1]) if best else None))
    report=dict(scope='Conditional source arithmetic only; fixed Y/contact schedule and freshA1286. Nonzero-loss/force joint start tuples are granted. No new emulator histories.',
        model_sha256=hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        source_sha256=PINS,
        domain=dict(loss_sixteenths=list(range(16)),force_residues=list(range(0,256,4)),start_tuples=16*64,
                    frames=list(range(1282,1289)),horizontal_masks=[0,1,2,3],fixed_A_frames=[1286],
                    possible_mask_sequences_per_start=4**7,cartesian_sequences_before_pruning=16*64*4**7),
        validation_histories=4,validation_frames=28,validation_values=checks,
        validation_fields=['x_in_sixteenths','signed_speed','force','cached_speed','moving','collision','state','facing','running_speed','y'],
        enumeration=dict(layers=layers,expanded_states=sum(x['expanded_states'] for x in layers),
                         mask_evaluations=sum(x['mask_evaluations'] for x in layers),
                         accepted_transitions=sum(x['accepted_transitions'] for x in layers)),results=summaries)
    encoded=json.dumps(report,indent=2)+'\n'
    if args.write:(HERE/'results.json').write_text(encoded)
    else:assert (HERE/'results.json').read_text()==encoded,'Arithmetic results differ'
    print('Validated',checks,'existing values across28 frames; no emulation.')
    print('Enumeration counts:',json.dumps({k:v for k,v in report['enumeration'].items() if k!='layers'}))
    print('Maximum fractions by loss:',[r['maximum_fraction'] for r in summaries])

if __name__=='__main__':main()
