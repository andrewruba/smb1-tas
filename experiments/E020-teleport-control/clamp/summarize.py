#!/usr/bin/env python3
"""Check and retain compact native clamp evidence; never launches an emulator."""
import argparse
from collections import defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / 'local/experiments/E020'
BRANCHES = {'facing3-low':7499, 'facing3-high':7497,
            'facing0-low':7503, 'facing0-high':7522}
FIELDS = ['frame','x_page','x','x_sub','y_high','y','facing','engine','state',
          'camera_page','camera_x','screen_right_page','pause','frame_counter',
          'mode','task','area_type','destination','entrance','scroll_lock',
          'current_page','area_offset','enemy_offset','area_parser_task',
          'scroll_amount','player_scroll','side_timer','saved_pad']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def csv_text(data):
    stream = io.StringIO(newline='')
    writer = csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(data)
    return stream.getvalue()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true',help='create artifacts; refuse replacements')
    args = parser.parse_args()
    screening,checkpoints,runs = [],[],[]
    unique_hashes = set()
    for parent,branch in BRANCHES.items():
        directory = LOCAL / ('clamp-' + parent + '-001')
        config_path = LOCAL / ('clamp-' + parent + '.json')
        manifest = json.loads((directory/'run.json').read_text())
        config = json.loads(config_path.read_text())
        assert manifest['status'] == 'complete'
        assert manifest['explicit_trials'] == len(config['trials']) == 66
        assert manifest['branch_frame'] == branch and manifest['end_frame'] == branch+90
        assert manifest['hashes']['config'] == sha(config_path)
        assert manifest['hashes']['movie'] == sha(Path(manifest['movie']))
        assert manifest['results_sha256'] == sha(directory/'results.csv')
        assert manifest['trace_sha256'] == sha(directory/'trace.csv')
        assert (directory/'complete.txt').read_text() == 'ok\n'
        result = {r['id']:r for r in rows(directory/'results.csv')}
        assert result['baseline']['ram_hex'] == result['inherited-noop']['ram_hex']
        assert len(result) == 67
        observed = defaultdict(list)
        for row in rows(directory/'trace.csv'):
            observed[row['id']].append(row)
        hashes = {trial['id']:sha(directory/'candidates'/(trial['id']+'.fm2')) for trial in config['trials']}
        assert hashes['inherited-noop'] == manifest['hashes']['movie']
        unique_hashes.update(hashes.values())
        base_counter = (int(observed['baseline'][0]['frame_counter'])-1)&255
        for trial,trace in observed.items():
            assert [int(r['frame']) for r in trace] == list(range(branch+1,branch+91))
            paused = [r for r in trace if int(r['pause'])&1]
            active = [r for r in trace if not(int(r['pause'])&1)]
            assert active
            assert active[0]['x_page'] == '3' and active[0]['x'] == '183'
            assert not any(int(r['x_page'])>8 for r in active)
            if trial == 'pause-45-resume':
                assert [int(r['frame']) for r in paused] == list(range(branch+1,branch+46))
                assert int(active[0]['frame']) == branch+46
                assert int(active[0]['frame_counter']) == (base_counter+1)&255
                expected_page,expected_x = ('28','255') if 'facing3' in parent else ('11','138')
                assert all(r['x_page']==expected_page and r['x']==expected_x for r in paused)
                assert all(int(r['frame_counter'])==base_counter for r in paused)
                assert all(r['camera_page']=='3' and r['camera_x']=='183' for r in paused)
            else:
                assert not paused and int(active[0]['frame']) == branch+1
            raw_ram = bytes.fromhex(result[trial]['ram_hex'])
            assert len(raw_ram)==2048
            screening.append(dict(parent=parent,id=trial,
                entry_kind='automatic_direct_baseline' if trial=='baseline' else 'explicit',
                movie_sha256=manifest['hashes']['movie'] if trial=='baseline' else hashes[trial],
                branch_frame=branch,end_frame=branch+90,paused_frames=len(paused),
                first_active_frame=int(active[0]['frame']),first_active_page=active[0]['x_page'],
                first_active_x=active[0]['x'],large_page_active_frames=0,
                final_page=trace[-1]['x_page'],final_x=trace[-1]['x'],
                final_engine=trace[-1]['engine'],final_task=trace[-1]['task'],
                final_ram_sha256=hashlib.sha256(raw_ram).hexdigest()))
            if trial in ['inherited-noop','mask-00','mask-63','pause-45-resume']:
                chosen={branch+1,branch+2,branch+44,branch+45,branch+46,branch+47,branch+90}
                checkpoints.extend(dict(parent=parent,id=trial,**{k:r[k] for k in FIELDS})
                                   for r in trace if int(r['frame']) in chosen)
        runs.append(dict(parent=parent,local_output=str(directory.relative_to(ROOT)),
                         manifest=manifest,config=config,distinct_explicit_movie_hashes=len(set(hashes.values())),
                         inherited_noop_matches_baseline=True,pause_frames=45,
                         gameplay_masks_clamp_first_active_frame=64,
                         pause_resume_clamp_frame=branch+46))

    selected = [('pause-facing3-low','facing3-low','pause-45-resume'),
                ('all-buttons-facing3-low','facing3-low','mask-63')]
    movies = {}
    selected_meta=[]
    for name,parent,trial in selected:
        source=LOCAL/('clamp-'+parent+'-001')/'candidates'/(trial+'.fm2')
        target=HERE/'candidates'/(name+'.fm2')
        movies[target]=source.read_bytes()
        selected_meta.append(dict(path=str(target.relative_to(HERE)),source=str(source.relative_to(ROOT)),sha256=sha(source)))
    summary=dict(status='native_complete',explicit_entries=264,gameplay_mask_entries=256,
                 explicit_inherited_noops=4,pause_resume_entries=4,
                 distinct_explicit_movie_hashes=len(unique_hashes),
                 automatic_direct_baselines=4,automatic_restoration_repeats=4,
                 all_restore_and_inherited_noop_checks='passed',runs=runs,selected_movies=selected_meta,
                 scope='Four fixed E019 post-teleport states; no gameplay mask retains the large page through the next active frame. Pause retains it only while game state is frozen. No full-run or global-impossibility claim.',
                 fceux_validation='Coordinated separately by root; this catalog contains native observations only.')
    outputs={HERE/'evidence/screening.csv':csv_text(screening).encode(),
             HERE/'evidence/checkpoints.csv':csv_text(checkpoints).encode(),
             HERE/'evidence/summary.json':(json.dumps(summary,indent=2)+'\n').encode(),**movies}
    if args.write:
        assert not any(path.exists() for path in outputs)
        for path,data in outputs.items():
            path.parent.mkdir(parents=True,exist_ok=True)
            path.write_bytes(data)
    else:
        for path,data in outputs.items():
            assert path.read_bytes()==data,path
    print(f'Verified264 entries, {len(unique_hashes)} distinct movies;256 immediate clamps and4 exact45-frame pauses.')


if __name__=='__main__':
    main()
