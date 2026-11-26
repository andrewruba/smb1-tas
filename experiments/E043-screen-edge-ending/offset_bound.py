#!/usr/bin/env python3
"""Read-only source/trace and exact-arithmetic audit; no emulator or input search."""
import argparse,csv,hashlib,json,math
from fractions import Fraction as F
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open()as f:return list(csv.DictReader(f))
def build():
    pins=json.loads((HERE/'offset-cost-bound-pins.json').read_text())
    for path,digest in pins['files_sha256'].items():assert sha(ROOT/path)==digest,path
    base=ROOT/'local/experiments/E043/r000-001'
    trace={int(r['frame']):r for r in rows(base/'trace.csv')}
    ram={int(r['frame']):bytes.fromhex(r['ram_hex'])for r in rows(base/'ram.csv')}
    start=ram[3981];assert (start[0x6d],start[0x86],start[0x400],start[0x57],start[0x754])==(0,40,0,0,1)
    for frame in range(3981,5424):
        r=trace[frame];b=ram[frame]
        assert b[0x747]==b[0x79e]==b[0x723]==b[0x3a1]==b[0x47d]==0
        assert 100*b[0x7f8]+10*b[0x7f9]+b[0x7fa]==400-(frame-3981)//24
        assert int(r['player_scroll_position'])==int(r['relative_x'])
    columns=[r for r in rows(ROOT/'local/experiments/E025/fresh-r000-001/columns.csv')if r['visit']=='7']
    early={int(r['world_column']):bytes.fromhex(r['tiles_hex'])for r in columns if int(r['world_column'])<=21}
    assert len(early)==22
    for col in range(21):assert early[col]==bytes(11)+bytes((0x54,0x54))
    assert early[21][8:11]==bytes((0x12,0x14,0x14))
    assert all(F(k*(k+1),16)<=k and F((k-1)*k,16)+1<=k for k in range(1,16))
    startup=sum(F(2*i,16)for i in range(1,21));assert startup==F(105,4)
    startup_loss=50-startup;assert startup_loss==F(95,4) and 40+startup<80
    normal_k,target_k=113,239;charged=target_k-normal_k;offset_loss=F(3,2)*charged
    updates=math.ceil((3590-40+startup_loss+offset_loss)/F(5,2));contact=3981+updates
    assert updates==1506 and contact==5487
    clock=400-(contact-1-3981)//24;assert clock==338
    # Closed-form monotonicity: adjacent C raises1 and the clock decreases at most1.
    assert F(456,256)<2
    task4=contact+62+clock+33;assert task4==5920
    donor=ROOT/'local/experiments/E043/fceux-donor-001'
    d={int(r['frame']):bytes.fromhex(r['ram_hex'])for r in rows(donor/'trace.csv')}
    assert d[7585][0xe]==4 and d[7646][0xe]==5 and d[7647][0x746]==2
    assert d[7946][0x746]==3 and d[7978][0x746]==4 and 7978-7946==32
    assert ram[5923][0x746]==4 and ram[5923][0x798]==6
    ticks=[frame for frame in range(5890,6042)if ram[frame][0x77f]==20]
    assert ticks==[5894,5915,5936,5957,5978,5999,6020,6041]
    actual=[]
    for frame in (5936,5957,5978,5999,6020,6041):actual.append(ram[frame][0x798])
    assert actual==[5,4,3,2,1,0] and ram[6041][0x746]==5
    gate=5914;assert task4-gate==6
    return dict(id='E043',kind='scoped source bound; no gameplay',scope='Ordinary small-Mario4-1, unchanged startup/interval phase, no powerup/injury/other position-camera writer, donor-style high-grab ending.',
        baseline_control_frame=3981,baseline_start_x=40,first_above_floor_solid_x=336,ordinary_side_timer_reset=16,locked_updates_after_reset=15,
        acceleration_envelope_raw_per_update=2,actual_maximum_friction_raw_per_update='456/256',motion_block_real_bound='k(k+1)/16 <= k for1<=k<=15',positive_ending_block_real_bound='(k-1)k/16+1 <= k',individual_updates_may_exceed_one_pixel=True,
        normal_integer_separation_grant=normal_k,required_pregrab_x=3590,required_pregrab_integer_separation=target_k,minimum_charged_frames=charged,minimum_offset_loss_pixels=float(offset_loss),maximum_first20_displacement=float(startup),minimum_startup_loss_pixels=float(startup_loss),earliest_grab=contact,optimistic_clock_at_earliest_grab=clock,later_contact_clock_sum_nondecreasing=True,
        earliest_high_grab_task4=task4,baseline_task4=5923,latest_task4_for_prior_boundary=gate,miss_frames=6,interval_ticks=ticks,baseline_six_decrements=actual,
        donor_observed_flag_frame=7585,donor_observed_star2=7647,donor_observed_flag_to_star2=62,donor_observed_star3_to_star4=32,
        limitations=['Not a replayed or globally optimal route.','Requires TimerControl=0; injury can keep side timer frozen during motion.','Different ending gates, including the165–167 band, are not closed here.','No transport/room or startup-phase changes.','NormalK proof relies on ordinary graphics refreshing the scroll-position cache.'],
        source_files_sha256=pins['files_sha256'])
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--write',action='store_true');a=ap.parse_args()
    data=(json.dumps(build(),indent=2)+'\n').encode();path=HERE/'evidence/offset-cost-bound.json'
    if a.write:path.write_bytes(data)
    else:assert path.read_bytes()==data
    print('E043 scoped bound: earliest high grab5487, task4>=5920, misses5914 gate by6; source/trace arithmetic only.')
