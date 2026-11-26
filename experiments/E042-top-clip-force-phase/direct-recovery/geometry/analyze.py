#!/usr/bin/env python3
"""Extract compact loaded-terrain/enemy evidence from the unchanged replay."""
import argparse,csv,hashlib,io,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def encode(v):return (json.dumps(v,indent=2)+'\n').encode()
def csv_bytes(rs):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs);return out.getvalue().encode()
def tile(b,x,y):
    address=(0x500 if x//256%2==0 else 0x5d0)+(x%256)//16+(y&0xf0)-32
    return address,b[address]
def build():
    out=ROOT/'local/experiments/E042/direct-geometry-001'
    for path,digest in json.loads((HERE/'definition.json').read_text())['files_sha256'].items():assert sha(ROOT/path)==digest,path
    report=json.loads((out/'observation.json').read_text());assert report['status']=='complete' and report['new_input_trials']==0
    assert report['definition_sha256']==sha(HERE/'definition.json')
    for name,digest in report['outputs_sha256'].items():assert sha(out/name)==digest,name
    allrows=rows(out/'geometry-ram.csv');ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in allrows}
    assert len(ram)==296 and all(len(b)==2048 for b in ram.values())
    for f in range(6843,6917):assert ram['baseline',f]==ram['noop',f]
    selected={f:ram['rba1',f] for f in range(6843,6917)}
    contacts=[];enemies=[];tiles=[]
    for f,b in selected.items():
        assert b[0x754]==1 and b[0x714]==0 and b[0x716]==0
        xi=b[0x6d]*256+b[0x86];x=xi+b[0x400]/256;y=b[0xce]
        probes={name:tile(b,xi+dx,y+dy)[1] for name,dx,dy in [('head',8,18),('left_foot',3,32),('right_foot',12,32),('left_side',2,24),('right_side',13,24)]}
        contacts.append(dict(frame=f,x=x,y=y,state=b[0x1d],speed=b[0x57],vertical_speed=b[0x9f]-256 if b[0x9f]>=128 else b[0x9f],
            camera=256*b[0x71a]+b[0x71c],side_timer=b[0x785],block_bounce=b[0x784],stomp_chain=b[0x484],saved_pad=b[0x6fc],
            parser_x=b[0x725]*256+b[0x726]*16,area_data=b[0xe7]+256*b[0xe8],**probes))
        if f in (6843,6856,6857,6866,6867,6882,6883,6900,6906,6907,6915,6916):
            for i in range(6):
                enemies.append(dict(frame=f,slot=i,active=b[0x0f+i],id=b[0x16+i],state=b[0x1e+i],
                    x=b[0x6e+i]*256+b[0x87+i],y=b[0xcf+i],x_speed=b[0x58+i],y_speed=b[0xa0+i],collision=b[0x491+i]))
        if f in (6843,6856,6857,6867,6883,6900,6916):
            parser=b[0x725]*256+b[0x726]*16
            for tx in range(592,881,16):
                if not parser-512<=tx<parser:continue
                for ty in (64,80,96,112,128,144,160):
                    addr,value=tile(b,tx,ty);tiles.append(dict(frame=f,x=tx,y=ty,ram_address=addr,metatile=value,parser_x=parser))
    byframe={r['frame']:r for r in contacts}
    for f,slot,old_chain,new_chain in ((6867,0,0,1),(6883,2,1,2)):
        before,after=selected[f-1],selected[f]
        assert before[0x16+slot]==after[0x16+slot]==6
        assert (before[0x1e+slot],after[0x1e+slot])==(0,4)
        assert (before[0x491+slot],after[0x491+slot])==(0,1)
        assert (before[0x484],after[0x484])==(old_chain,new_chain)
        assert before[0x9f]==4 and after[0x9f]==252 and not after[0x6fc]&0x80
    assert tile(selected[6856],649,95)[1]==82 and tile(selected[6857],649,95)[1]==35 and selected[6857][0x784]==16
    for f in (6843,6900,6916):
        b=selected[f]
        assert all(tile(b,x,144)[1]==82 for x in range(592,768,16))
        assert all(tile(b,x,144)[1]==0 for x in (768,784))
        assert all(tile(b,x,144)[1]==192 for x in (800,816))
    assert all(byframe[f]['state']==0 for f in range(6900,6907)) and byframe[6907]['state']==2
    assert byframe[6916]['right_side']==192 and byframe[6916]['side_timer']==16 and byframe[6916]['speed']==0
    result=dict(id='E042',arm='direct-recovery-geometry',status='complete_observation',new_input_trials=0,explicit_unchanged_reobservations=3,automatic_controls=2,
        full_snapshots=296,prior_watched_values=246840,terminal_ram_pairs=4,noop_full_snapshot_pairs=74,
        selected_history='k6-h12/rba1',source_run='local/experiments/E042/direct-k6-h12-001',
        probe_offsets=dict(head=[8,18],feet=[[3,32],[12,32]],sides=[[2,24],[13,24]]),
        probe_correction='Small player selects adder14. Earlier Y+8/row128 side explanation used the wrong size row; actualY+24 and topY144 retainY<=119 clearance. The apparent ceiling discrepancy was the wrong headY+2 assumption; actual headY+18 explains the measured6857 brick bump.',
        geometry=dict(floor_y=144,left_support_through_x=767,gap_x=[768,799],right_support_x=[800,831],right_top_metatile=192,
            ceiling_y=80,ceiling_through_x=767,head_bump=dict(frame=6857,x=641.8125,y=77,head_x=649,head_y=95,tile_before=82,tile_after=35,block_bounce=16),
            bounds='Loaded snapshots corroborate these columns. Tiles are read from actual buffers, restricted to already parsed columns; no slower-parent map is substituted.'),
        enemy_contacts=[dict(frame=6867,slot=0,id=6,name='Goomba',enemy_x=665,enemy_y=120,player_x=666.8125,player_y=104,state=[0,4],collision=[0,1],stomp_chain=[0,1],vertical_speed=[4,-4]),
            dict(frame=6883,slot=2,id=6,name='Goomba',enemy_x=705,enemy_y=120,player_x=706.8125,player_y=108,state=[0,4],collision=[0,1],stomp_chain=[1,2],vertical_speed=[4,-4])],
        grounded_window=dict(first=6900,last=6906,first_x=749.3125,last_x=764.3125),
        interpretation='A6848–6850 starts a hop, hits the ceiling, then stomps the first and third of three Goombas. Those bounces postpone grounding to6900. A6875 is airborne and adds no fresh jump on this history. Omitting/retiming the first hop changes enemy contacts and must be tested, not inferred safe from flat floor.',
        next_hypothesis='A separately defined first-hop retime may pass above the first Goomba and land on the middle one, avoiding the second bounce and grounding earlier. That could enable a descending far-face contact without paying an air-braking cost. No new-input outcome is claimed.',
        source_anchors=['prg.asm:11132–11143','prg.asm:12295–12359','prg.asm:10623–10702','ram.asm:431–432','defs.asm:54'],
        files_sha256={str(p.relative_to(ROOT)):sha(p) for p in (out/'observation.json',out/'geometry-ram.csv',out/'checkpoints.csv',out/'terminal.csv',ROOT/'external/smb1-disassembly/src/defs.asm')})
    return {'evidence/summary.json':encode(result),'evidence/probes.csv':csv_bytes(contacts),'evidence/enemies.csv':csv_bytes(enemies),'evidence/tiles.csv':csv_bytes(tiles)}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        q=HERE/name
        if a.write:q.parent.mkdir(parents=True,exist_ok=True);q.write_bytes(raw)
        else:assert q.read_bytes()==raw,name
    print('E042 geometry:296 snapshots, exact repeat controls, two Goomba stomp transitions and loaded gap geometry checked; no gameplay.')
