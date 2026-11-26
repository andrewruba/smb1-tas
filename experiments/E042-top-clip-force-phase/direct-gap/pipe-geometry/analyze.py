#!/usr/bin/env python3
"""Extract measured pipe/plant evidence from an unchanged completed input job."""
import argparse,csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def encode(x):return (json.dumps(x,indent=2)+'\n').encode()
def csv_bytes(rs):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs);return s.getvalue().encode()
def tile(b,x,y):
    a=(0x500 if x//256%2==0 else 0x5d0)+(x%256)//16+(y&0xf0)-32
    return a,b[a]
def signed(v):return v-256 if v>=128 else v
def build():
    out=ROOT/'local/experiments/E042/direct-pipe-geometry-001';old=ROOT/'local/experiments/E042/direct-gap-observed-001';run=ROOT/'local/experiments/E042/direct-gap-001'
    for path,digest in json.loads((HERE/'definition.json').read_text())['files_sha256'].items():assert sha(ROOT/path)==digest,path
    report=json.loads((out/'observation.json').read_text());assert report['status']=='complete' and report['new_input_trials']==0
    assert report['definition_sha256']==sha(HERE/'definition.json')
    for name,digest in report['outputs_sha256'].items():assert sha(out/name)==digest,name
    for name in ('checkpoints.csv','summary.csv','terminal.csv','branch-ram.hex'):assert (out/name).read_bytes()==(old/name).read_bytes(),name
    assert {r['trial_id']:r['ram_hex'] for r in rows(out/'terminal.csv')}=={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
    raw=rows(out/'geometry-ram.csv');ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in raw}
    assert len(raw)==len(ram)==639 and all(len(b)==2048 for b in ram.values())
    for f in range(7040,7111):assert ram['baseline',f]==ram['noop',f]
    selected={f:ram['upper-a6901',f] for f in range(7040,7111)}
    trace={int(r['frame']):r for r in rows(out/'checkpoints.csv') if r['trial_id']=='upper-a6901' and 7040<=int(r['frame'])<=7110}
    plants=[];enemies=[];tiles=[];players=[]
    sample=(7044,7045,7056,7059,7065,7077,7078,7085,7091,7093,7099,7102,7105,7110)
    for f,b in selected.items():
        assert b[0x754]==1 and b[0xe]==8
        x=b[0x6d]*256+b[0x86]+b[0x400]/256;cam=b[0x71a]*256+b[0x71c]
        p=dict(frame=f,x=x,camera=cam,separation=x-cam,y=b[0xce],state=b[0x1d],raw_speed=signed(b[0x57]),force=b[0x705],cached=b[0x700],facing=b[0x33],moving=int(trace[f]['moving']),y_speed=signed(b[0x9f]),y_dummy=int(trace[f]['y_dummy']),collision=int(trace[f]['collision']),side_timer=b[0x785],saved_pad=b[0x6fc],previous_ab=b[0xd],frame_counter=b[9],player_bbox=','.join(str(v) for v in b[0x4ac:0x4b0]))
        assert b[0xd]==int(trace[f]['previous_ab'])
        players.append(p)
        for i in range(6):
            r=dict(frame=f,slot=i,active=b[0xf+i],id=b[0x16+i],state=b[0x1e+i],x=b[0x6e+i]*256+b[0x87+i],y=b[0xcf+i],speed=signed(b[0x58+i]),move_flag=b[0xa0+i],up_y=b[0x417+i],down_y=b[0x434+i],timer=b[0x78a+i],offscreen_mask=b[0x3d8+i],collision=b[0x491+i],bbox=','.join(str(v) for v in b[0x4b0+4*i:0x4b4+4*i]),frame_counter=b[9])
            if i==0:plants.append(r)
            if f in sample:enemies.append(r)
        if f in (7044,7059,7065,7085,7110):
            parser=b[0x725]*256+b[0x726]*16
            for tx in range(1120,1217,16):
                assert parser-512<=tx<parser
                for ty in (128,144,160,176,192,208,224):
                    address,value=tile(b,tx,ty);tiles.append(dict(frame=f,x=tx,y=ty,address=address,metatile=value,parser_x=parser))
            for tx,top,body in ((1152,18,20),(1168,19,21)):
                assert tile(b,tx,160)[1]==top and all(tile(b,tx,y)[1]==body for y in (176,192))
                assert tile(b,tx,144)[1]==0
    byframe={r['frame']:r for r in plants}
    for f,r in byframe.items():
        assert (r['active'],r['id'],r['state'],r['x'],r['up_y'],r['down_y'],r['offscreen_mask'],r['collision'])==(1,13,0,1160,136,160,0,0)
        assert r['y']==(136 if f<7078 else 137+(f-7078)//2)
        assert (r['speed'],r['move_flag'],r['timer'])==((-1,0,7078-f) if f<7078 else (1,1,0))
        if f%2:
            assert r['frame_counter']%2==0
            assert [int(v) for v in r['bbox'].split(',')][1::2]==[r['y']+14,r['y']+20]
    result=dict(id='E042',arm='direct-gap-pipe-geometry',status='complete_observation',new_input_trials=0,explicit_unchanged_reobservations=8,automatic_controls=2,full_snapshots=639,prior_watched_values=509949,terminal_ram_pairs=9,noop_full_snapshot_pairs=71,selected_history='upper-a6901',source_run=str(run.relative_to(ROOT)),observation=str(out.relative_to(ROOT)),
        geometry=dict(pipe_columns=[1152,1168],top_y=160,top_metatiles=[18,19],body_rows=[176,192],body_metatiles=[20,21],floor_rows=[208,224],floor_metatile=84,empty_row144=True,small_probe_offsets=dict(head=[8,18],feet=[[3,32],[12,32]],sides=[[2,24],[13,24]]),predicted_side_clear_max_y=135,predicted_near_apex_foot_band=[133,135],predicted_body_foothold_player_y=144),
        measured_plant=dict(slot=0,id=13,x=1160,up_y=136,down_y=160,paused_through=7077,pause_y=136,first_descending_frame=7078,descending_pixels_per_two_frames=1,samples={str(f):{k:byframe[f][k] for k in ('y','speed','move_flag','timer','bbox')} for f in sample},enemy_collision_movie_frame_parity='odd (FrameCounter even)',movement_movie_frame_parity='even (FrameCounter odd)',bbox_source_offsets=[3,14,13,20],bbox_note='Saved boxes are screen-relative and computed before movement/background correction; even-frame plant boxes can reflect the priorY. Collision occurs on odd frames. Do not compare post-background playerX to a saved pre-background box without the source-order correction.'),
        measured_approach={str(f):next(r for r in players if r['frame']==f) for f in (7044,7045,7046,7047,7055,7056,7102,7105)},
        scope='These are exact unchanged-history observations. New near-apex launch, inward ejections and lower-foothold traversal remain source-derived hypotheses requiring a separately committed controller test. Plant initial descent is not prevented by proximity while already raised; proximity guards starting ascent from the lower endpoint.',
        source_anchors=['prg.asm:7836–7850','prg.asm:9717–9774','prg.asm:10467–10518','prg.asm:12025–12040','prg.asm:12117–12148','prg.asm:12295–12359','ram.asm:387','ram.asm:418–420','ram.asm:476–479'],
        files_sha256={str(p.relative_to(ROOT)):sha(p) for p in (out/'observation.json',out/'geometry-ram.csv',out/'checkpoints.csv',out/'terminal.csv',ROOT/'external/smb1-disassembly/src/prg.asm',ROOT/'external/smb1-disassembly/src/ram.asm')})
    return {'evidence/summary.json':encode(result),'evidence/player.csv':csv_bytes(players),'evidence/plant.csv':csv_bytes(plants),'evidence/enemies.csv':csv_bytes(enemies),'evidence/tiles.csv':csv_bytes(tiles)}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        q=HERE/name
        if a.write:q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
        else:assert q.read_bytes()==raw,name
    print('E042 pipe geometry:639 snapshots,509949 old watched values,9 terminal states, loaded pipe and actual plant phase checked; zero new inputs.')
