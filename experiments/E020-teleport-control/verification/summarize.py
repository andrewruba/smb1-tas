#!/usr/bin/env python3
"""Check retained FCEUX observations and create compact E020 evidence."""
import argparse
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
LOCAL=ROOT/'local/experiments/E020'
HERE=Path(__file__).resolve().parent
RUNS={
    'fceux-durable-001': [7893,7894,7895,7896,7900,7913,7914,7915,8250],
    'fceux-pause-clamp-001': [7499,7500,7501,7543,7544,7545,7546,7547],
    'fceux-pole-normalization-001': list(range(14487,14493)),
    'video-durable-001': [7890,7894,7895,7896,7897,7914,7945],
}
FIELDS=['frame','world','level','mode','task','engine','state','area_type',
        'area_pointer','entrance_page','x_page','x','x_sub','x_speed','x_force',
        'facing','moving','y','y_high','camera_page','camera_x','right_page',
        'right_x','saved_pad','pause','frame_counter','climb_timer','scratch4',
        'scratch6','scratch7','current_page','area_offset','enemy_offset',
        'area_parser_task','scroll_lock']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as source:return list(csv.DictReader(source))


def csv_text(data):
    out=io.StringIO(newline='');w=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n')
    w.writeheader();w.writerows(data);return out.getvalue()


def main():
    p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');a=p.parse_args()
    records=[];checkpoints=[];snapshots=[];traces={}
    for name,frames in RUNS.items():
        directory=LOCAL/name;m=json.loads((directory/'validation.json').read_text())
        assert m['status']=='complete' and (directory/'complete.txt').read_text()=='ok\n'
        assert sha(directory/'trace.csv')==m['trace_sha256']
        assert sha(directory/'hooks.csv')==m['hooks_sha256']
        assert sha(Path(m['movie']))==m['hashes']['movie']
        trace=rows(directory/'trace.csv');traces[name]={int(r['frame']):r for r in trace}
        assert [int(r['frame']) for r in trace]==list(range(m['start_frame'],m['end_frame']+1))
        for r in trace:
            if int(r['frame']) in frames:checkpoints.append(dict(run=name,**{k:r[k] for k in FIELDS}))
        for r in rows(directory/'hooks.csv'):
            if int(r['frame']) in frames and r['site'] not in ['pause_skip','rng_rotate']:
                snapshots.append(dict(run=name,**{k:r[k] for k in ['site','cpu_a','cpu_x','cpu_y']+FIELDS}))
        records.append(dict(local_output=str(directory.relative_to(ROOT)),validation=m))
    durable=traces['fceux-durable-001']
    assert durable[7894]['x']=='57' and durable[7895]['x']=='202' and durable[7895]['facing']=='0'
    assert all(r['x']=='202' and r['x_page']=='0' and r['camera_x']=='0' for f,r in durable.items() if f>=7895)
    assert durable[7914]['state']=='0' and durable[7914]['y']=='176'
    pause=traces['fceux-pause-clamp-001']
    assert all(int(pause[f]['pause'])&1 and pause[f]['x_page']=='28' and pause[f]['x']=='255' and pause[f]['frame_counter']=='188' for f in range(7500,7545))
    assert pause[7545]['x_page']=='3' and pause[7545]['x']=='183' and not int(pause[7545]['pause'])&1
    assert traces['fceux-pole-normalization-001'][14489]['facing']=='1'
    for f,r in traces['video-durable-001'].items():
        if f in durable:
            assert all(r[k]==durable[f][k] for k in FIELDS),(f,'capture mismatch')
    video=LOCAL/'video-durable-001/durable-teleport.mp4'
    summary=dict(status='verified_bounded_mechanisms',new_input_trials=0,
                 original_start_mechanism_replays=3,additional_media_replays=1,
                 full_run_improvement_claimed=False,runs=records,
                 local_only_media=dict(path=str(video.relative_to(ROOT)),sha256=sha(video),
                   input_frames=[7890,7945],source_frame_rate=12,output_frame_rate=60,
                   scale='768x720 nearest neighbor',hold_before_after_seconds=0.5,audio=False),
                 limitations='Selected fields and bounded horizons. The persistent displacement lands on ordinary floor; no unsupported wall/gap or full-run gain claim.')
    files={'summary.json':json.dumps(summary,indent=2)+'\n','checkpoints.csv':csv_text(checkpoints),'hooks.csv':csv_text(snapshots)}
    out=HERE/'evidence'
    if a.write:
        out.mkdir(exist_ok=True)
        assert not any((out/k).exists() for k in files)
        for k,v in files.items():(out/k).write_text(v)
    else:
        for k,v in files.items():assert (out/k).read_text()==v,k
    print('Verified persistent placement, pause clamp, pole normalization and media provenance.')


if __name__=='__main__':main()
