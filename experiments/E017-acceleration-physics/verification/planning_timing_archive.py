#!/usr/bin/env python3
"""Archive an existing-movie timing observation; no candidate input search."""
import csv, hashlib, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).parent
LOCAL=ROOT/'local/experiments/E017'
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def read(p): return {int(r['frame']):{k:int(v) for k,v in r.items()} for r in csv.DictReader(p.open())}
def matches(r,want): return all(r[k]==v for k,v in want.items())
def main():
    report=[];selected=[]
    for name,expected_pipe,expected_load in [('physics-baseline-001',7723,7779),('planning-retimed-timing-001',7714,7770)]:
        directory=LOCAL/name;meta=json.loads((directory/'validation.json').read_text())
        assert meta['status']=='complete' and sha(directory/'trace.csv')==meta['trace_sha256']
        assert sha(directory/'hooks.csv')==meta['hooks_sha256'] and sha(Path(meta['movie']))==meta['hashes']['movie']
        rows={f:r for f,r in read(directory/'trace.csv').items() if 7700<=f<=7940}
        pipe=next(f for f,r in rows.items() if matches(r,dict(world=7,level=0,mode=1,task=3,engine=3)))
        load=next(f for f,r in rows.items() if r['screen_timer']==7)
        decrement=next(f for f,r in rows.items() if f>load and r['screen_timer']==6)
        ready=next(f for f,r in rows.items() if matches(r,dict(world=7,level=0,mode=1,task=3,engine=8,area_type=1,area_pointer=48,entrance_page=0)))
        assert (pipe,load,decrement,ready)==(expected_pipe,expected_load,7788,7933)
        if name.startswith('planning'):
            assert rows[7766]['interval']==0 and rows[7767]['interval']==20 and rows[7767]['screen_timer']==0
            assert load-pipe==56
        report.append(dict(local_run=str(directory.relative_to(ROOT)),validation=meta,measured=dict(final_warp_pipe_entry=pipe,screen_timer_load=load,first_screen_timer_decrement=decrement,world8_1_ready=ready)))
        keep={7710,7713,7714,7723,7762,7763,7764,7765,7766,7767,7768,7769,7770,7771,7772,7773,7779,7788,7914,7932,7933}
        selected.extend(dict(run=name,**rows[f]) for f in sorted(keep))
    source=ROOT/'external/smb1-disassembly/src/prg.asm'
    result=dict(scope='Planning observation of retained input movies. Zero new candidate trials. This is not a full-run verification of the retimed variant.',runs=report,source=dict(path=str(source.relative_to(ROOT)),sha256=sha(source),timer_order_lines='117-139',screen_load_lines='947-969 and 1210-1220'),conditional_prediction=dict(additional_local_frames=4,final_pipe_at_or_before=7710,screen_timer_load_at_or_before=7766,next_interval_tick=7767,predicted_world8_1_ready=7912,assumptions='Same loading path, +56 pipe-to-screen-load latency, timer phase and remaining setup cost. NMI decrements timers before screen logic, so loading on the tick itself is too late. No input-reachable candidate meeting this target has been demonstrated.'))
    (HERE/'planning-timing.json').write_text(json.dumps(result,indent=2)+'\n')
    with (HERE/'planning-timing-checkpoints.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(selected[0]),lineterminator='\n');w.writeheader();w.writerows(selected)
    print('Measured: pipe7714, timerload7770, missedtick7767, ready7933. Conditional target: pipe7710 -> ready7912.')
if __name__=='__main__': main()
