"""Narrow source calculation for one Right-braking prefix, not an emulator."""
import csv, copy, json
from pathlib import Path
ROOT=next(p for p in Path(__file__).resolve().parents if (p/'toolchain.json').is_file())
PATH=ROOT/'local/experiments/E056/retreat48-002/trace.csv'
RAM={int(a['frame']):bytes.fromhex(a['ram_hex']) for a in csv.DictReader(PATH.open())}
def signed(v): return v-256 if v>=128 else v
def decode(r):
    return dict(x=r[0x6d]*256+r[0x86]+r[0x400]/256,y=r[0xce],
        v=signed(r[0x57]),force=r[0x705],cache=r[0x700],face=r[0x33],moving=r[0x45],
        state=r[0x1d],vy=signed(r[0x9f]),yf=r[0x433],yd=r[0x416],collision=r[0x490])
def tile(x,y):
    r=RAM[7717];x=int(x);y=int(y)
    base=(0x500 if x//256%2==0 else 0x5d0)+(x%256)//16
    return r[base+(y//16)*16-32]
def step(s,lr):
    friction=152*(1 if s['face']==s['moving'] else 2)
    ground=s['state']==0
    if ground and lr and lr!=s['moving'] and s['cache']<11:
        s['moving']=s['face'];s['v']=s['force']=0
    if ground and lr:s['face']=lr
    if ground or lr:
        eff=lr&s['collision']
        if eff or s['v']:
            add=bool(eff&1) if eff else s['v']<0
            q=s['force']+(friction if add else -friction)
            s['force']=q%256;s['v']+=q//256
            s['v']=min(24,s['v']) if add else max(-24,s['v'])
        s['cache']=abs(s['v'])
    s['x']+=s['v']/16
    if not ground:
        q=s['yd']+s['yf'];s['yd']=q%256;s['y']+=s['vy']+q//256
        q=s['yf']+96;s['yf']=q%256;s['vy']+=q//256
        if s['vy']>=4 and s['yf']>=128:s['vy']=4;s['yf']=0
    if s['v']:s['moving']=1 if s['v']>0 else 2
    if ground:s['state']=2
    s['collision']=255
    foot=tile(s['x']+3,s['y']+32) or tile(s['x']+12,s['y']+32)
    if foot and s['vy']>=0:
        if s['y']%16<5:
            s['y']-=s['y']%16;s['vy']=s['yf']=0;s['state']=0
        else: raise AssertionError('Unmodeled invalid-foot contact')
    for dx,side in ((2,2),(13,1)):
        if tile(s['x']+dx,s['y']+24):
            if side==2 and s['v']<=0: raise AssertionError('Unmodeled positive ejection')
            if side==1 and s['v']>=0: raise AssertionError('Unmodeled negative ejection')
            s['collision']&=255-side
            break
    return s
def run():
    s=decode(RAM[7710]);checks=0
    for f in range(7711,7742):
        step(s,2 if f<=7717 else 0);actual=decode(RAM[f])
        assert s==actual,(f,s,actual)
        checks+=len(s)
    s=decode(RAM[7710]);pred=[]
    for f in range(7711,7741):
        step(s,1 if f<=7730 else 0)
        pred.append({'frame':f,**s})
    return {'historical_field_checks':checks,'historical_frames':[7711,7741],
            'predicted_right':[7711,7730],'predicted_neutral':[7731,7740],
            'prediction':pred,'new_emulated_frames':0}
if __name__=='__main__':print(json.dumps(run(),indent=2))
