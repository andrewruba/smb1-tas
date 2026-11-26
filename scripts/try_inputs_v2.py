#!/usr/bin/env python3
"""Versioned controller-only milestone screening and bounded live-state continuations."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location('tas_harness_v1', ROOT/'scripts/try_inputs.py')
h = importlib.util.module_from_spec(spec)
spec.loader.exec_module(h)
require = h.require
NAME = re.compile(r'[A-Za-z0-9][A-Za-z0-9_-]{0,63}\Z')
HASH = re.compile(r'[0-9a-f]{64}\Z')
KINDS = {'diagnostic', 'section', 'internal_finish'}
DEFAULT_WATCHES = {
    'world':0x75f, 'level':0x75c, 'mode':0x770, 'task':0x772, 'engine':0xe,
    'area_type':0x74e, 'area_pointer':0x750, 'entrance':0x751,
    'x_page':0x6d, 'x':0x86, 'x_sub':0x400, 'speed':0x57, 'force':0x705,
    'cached_speed':0x700, 'facing':0x33, 'moving':0x45, 'state':0x1d,
    'y':0xce, 'y_high':0xb5, 'y_speed':0x9f, 'y_fraction':0x433, 'y_dummy':0x416,
    'vertical_force':0x709, 'fall_force':0x70a, 'camera_page':0x71a,
    'camera_x':0x71c, 'collision':0x490, 'side_timer':0x785,
    'previous_ab':0xd, 'saved_pad':0x6fc, 'interval':0x77f,
    'change_timer':0x6de, 'screen_timer':0x7a0, 'star_task':0x746,
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def name(value, what):
    require(isinstance(value, str) and NAME.fullmatch(value), 'Invalid '+what)
    return value


def integer(value, low, high, what):
    require(type(value) is int and low <= value <= high, 'Invalid '+what)
    return value


def address(value):
    require(isinstance(value, str) and re.fullmatch(r'0x[0-9a-fA-F]{1,4}', value), 'Use hex RAM addresses')
    return integer(int(value,16), 0, 2047, 'RAM address')


def conditions(value, empty=False):
    require(isinstance(value, dict) and (empty or value), 'Conditions must be a nonempty mapping')
    result, used = [], set()
    for key, condition in value.items():
        addr = address(key)
        require(addr not in used, 'Duplicate RAM condition')
        used.add(addr)
        if type(condition) is int:
            lo = hi = integer(condition,0,255,'condition byte')
        else:
            require(isinstance(condition,dict) and set(condition)=={'min','max'}, 'Invalid byte range')
            lo,hi = condition['min'],condition['max']
            integer(lo,0,255,'range minimum'); integer(hi,lo,255,'range maximum')
        result.append([addr,lo,hi])
    return sorted(result)


def validate_config(config, inputs):
    required = {'schema_version','branch_frame','end_frame','trials','milestones','references','continuations','limits'}
    require(isinstance(config,dict) and required <= set(config) <= required|{'watches','trace_windows'}, 'Invalid v2 config fields')
    require(type(config['schema_version']) is int and config['schema_version']==2, 'Expected schema_version 2')
    root = h.validate_config({k:config[k] for k in ('branch_frame','end_frame','trials')},inputs)
    branch,end = root['branch_frame'],root['end_frame']
    integer(end,branch+1,50000000,'root horizon')
    require(isinstance(config['milestones'],list) and 1 <= len(config['milestones']) <= 64, 'Provide 1..64 milestones')
    require(isinstance(config['continuations'],list) and len(config['continuations']) <= 64, 'Invalid continuation list')
    maximum_end = end
    for family in config['continuations']:
        require(isinstance(family,dict) and set(family)=={'id','from_trial','at_milestone','end_frame','trials'}, 'Invalid continuation fields')
        maximum_end = max(maximum_end,integer(family['end_frame'],branch+1,50000000,'child horizon'))
    require(not any(row[0] for row in inputs[branch:maximum_end]), 'Reset/power in evaluated suffix is unsupported')
    milestones, by_id = [], {}
    for event in config['milestones']:
        require(isinstance(event,dict) and {'id','kind','start_frame','end_frame','when'} <= set(event) <= {'id','kind','start_frame','end_frame','when','previous'}, 'Invalid milestone fields')
        eid = name(event['id'],'milestone ID')
        require(eid not in by_id, 'Duplicate milestone ID')
        require(isinstance(event['kind'],str) and event['kind'] in KINDS, 'Unsupported native milestone kind; displayed finish requires FCEUX')
        first = integer(event['start_frame'],branch+1,maximum_end,'milestone start')
        last = integer(event['end_frame'],first,maximum_end,'milestone end')
        item = dict(id=eid,kind=event['kind'],start_frame=first,end_frame=last,
                    when=conditions(event['when']),previous=conditions(event.get('previous',{}),True))
        milestones.append(item); by_id[eid]=item
    refs = config['references']
    require(isinstance(refs,dict),'References must be a mapping')
    for eid,ref in refs.items():
        require(eid in by_id,'Unknown reference milestone')
        require(isinstance(ref,dict) and set(ref)=={'label','frame','kind','movie_sha256','evidence_path','evidence_sha256'},'Invalid reference fields')
        require(isinstance(ref['label'],str) and 1<=len(ref['label'])<=160
                and ref['label'].strip() and ref['label'].isprintable(),'Invalid reference label')
        integer(ref['frame'],1,50000000,'reference frame')
        require(ref['kind']==by_id[eid]['kind'],'Reference/milestone kind mismatch')
        for key in ('movie_sha256','evidence_sha256'):
            require(isinstance(ref[key],str) and HASH.fullmatch(ref[key]),'Invalid reference hash')
        path = ref['evidence_path']
        require(isinstance(path,str) and path and not Path(path).is_absolute() and '..' not in Path(path).parts,'Reference evidence must be repository-relative')
    root_ids = {'baseline'}|{t['id'] for t in root['trials']}
    families, family_ids, episode_ids = [], set(), set(root_ids)
    episode_bound = len(root_ids)
    control_bound = 1
    frame_bound = branch + (len(root_ids)+1)*(end-branch)
    for family in config['continuations']:
        fid = name(family['id'],'continuation ID')
        require(fid not in family_ids,'Duplicate continuation ID'); family_ids.add(fid)
        source,eid = family['from_trial'],family['at_milestone']
        require(isinstance(source,str) and source in root_ids,'Unknown continuation source')
        require(isinstance(eid,str) and eid in by_id,'Unknown checkpoint milestone')
        checkpoint = by_id[eid]
        require(checkpoint['end_frame']<=min(end,len(inputs)),'Checkpoint window must fit the root movie horizon')
        child = h.validate_config(dict(branch_frame=checkpoint['end_frame'],end_frame=family['end_frame'],trials=family['trials']),inputs)
        integer(family['end_frame'],checkpoint['end_frame']+1,50000000,'child horizon')
        for trial in child['trials']:
            episode_id = source+'--'+fid+'--'+trial['id']
            require(episode_id not in episode_ids,'Duplicate composed episode ID')
            episode_ids.add(episode_id)
            trial['episode_id']=episode_id
        count = len(child['trials'])
        episode_bound += count; control_bound += count
        frame_bound += count*((family['end_frame']-checkpoint['start_frame'])+(family['end_frame']-branch))
        families.append(dict(id=fid,from_trial=source,at_milestone=eid,end_frame=family['end_frame'],trials=child['trials']))
    limits=config['limits']
    require(isinstance(limits,dict) and set(limits)=={'max_episodes','max_emulated_frames'},'Invalid limits')
    integer(limits['max_episodes'],episode_bound,10000,'episode budget')
    integer(limits['max_emulated_frames'],frame_bound,50000000,'frame budget')
    watches=dict(DEFAULT_WATCHES)
    extra=config.get('watches',{})
    require(isinstance(extra,dict),'Watches must be a mapping')
    reserved={'episode_id','parent_episode','checkpoint_id','branch_frame','end_frame','first_failure_frame','first_failure_engine','terminal_ram_hex','milestone_id','frame','ram_hex','reference_frames_earlier','parent_frames_earlier','kind','reference_label','ram_sha256'}
    for key,value in extra.items():
        name(key,'watch name'); require(key not in watches and key not in reserved,'Duplicate/reserved watch name')
        watches[key]=address(value)
    windows=config.get('trace_windows',[])
    require(isinstance(windows,list) and len(windows)<=1000,'Invalid trace windows')
    normalized_windows=[]
    for window in windows:
        require(isinstance(window,dict) and set(window)=={'start_frame','end_frame'},'Invalid trace window')
        first=integer(window['start_frame'],branch,maximum_end,'trace start')
        last=integer(window['end_frame'],first,maximum_end,'trace end')
        normalized_windows.append([first,last])
    normalized_windows.sort()
    require(all(a[1]<b[0] for a,b in zip(normalized_windows,normalized_windows[1:])),'Overlapping trace windows')
    return dict(schema_version=2,branch_frame=branch,end_frame=end,trials=root['trials'],
                milestones=milestones,references=refs,continuations=families,limits=dict(limits),
                watches=[[key,value] for key,value in watches.items()],trace_windows=normalized_windows,
                bounds=dict(max_episodes=episode_bound,max_control_replays=control_bound,max_emulated_frames=frame_bound))


def export_episode(lines,row_indices,root_trial,child_trial=None):
    content=h.edited_movie(lines,row_indices,root_trial)
    if child_trial is not None:
        content=h.edited_movie(content.splitlines(keepends=True),row_indices,child_trial)
    return content


def score_event(frame,reference,parent_frame=None):
    return dict(reference_frames_earlier=reference['frame']-frame if frame is not None and reference is not None else None,
                parent_frames_earlier=parent_frame-frame if frame is not None and parent_frame is not None else None)


def read_rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def write_rows(path,rows,fields):
    with path.open('w',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=fields,lineterminator='\n')
        writer.writeheader(); writer.writerows(rows)


def reference_files(job):
    for ref in job['references'].values():
        path=(ROOT/ref['evidence_path']).resolve()
        require(path.is_relative_to(ROOT) and path.is_file(),'Reference is not a repository file')
        require(sha(path)==ref['evidence_sha256'],'Reference evidence hash mismatch: '+ref['evidence_path'])


def exports(config,lines,indices):
    roots={'baseline':dict(id='baseline',edits=[])}
    roots.update({t['id']:t for t in config['trials']})
    result={key:export_episode(lines,indices,value) for key,value in roots.items()}
    for family in config['continuations']:
        for child in family['trials']:
            eid=family['from_trial']+'--'+family['id']+'--'+child['id']
            result[eid]=export_episode(lines,indices,roots[family['from_trial']],child)
    return result


def run(args):
    raw=args.config.read_bytes(); config=json.loads(raw)
    movie,lines,indices,inputs=h.read_movie(args.movie)
    job=validate_config(config,inputs); reference_files(job)
    candidates=exports(config,lines,indices)
    require(sha(args.rom)==h.ROM_SHA256,'Pinned ROM checksum mismatch')
    require(args.timeout>0 and args.timeout<float('inf'),'Timeout must be finite and positive')
    if args.check:
        require(args.out is None,'--check does not accept --out')
        print(json.dumps(dict(bounds=job['bounds'],possible_movies=len(candidates),distinct_movies=len(set(candidates.values())),emulation=False),sort_keys=True))
        return
    require(args.out is not None,'--out is required')
    args.out.mkdir(parents=True,exist_ok=False)
    worker=Path(__file__).with_suffix('.lua')
    manifest=dict(status='running',schema_version=2,started_at=h.now(),source=h.git_provenance(),
        movie=str(args.movie),rom=str(args.rom),runner=str(args.runner),config=config,bounds=job['bounds'],
        hashes_sha256=dict(movie=h.digest(movie),config=h.digest(raw),rom=sha(args.rom),runner=sha(args.runner),
            driver=sha(Path(__file__)),worker=sha(worker),legacy_helpers=sha(ROOT/'scripts/try_inputs.py')),
        note='Native event/section diagnostics only. No verified displayed finish, complete-state identity or new record claim.')
    started=time.perf_counter()
    try:
        job.update(rom=str(args.rom),out=str(args.out),inputs=inputs)
        job_path=args.out/'job.lua'; job_path.write_text('return '+h.lua_value(job)+'\n')
        with (args.out/'runner.log').open('w') as log:
            subprocess.run([str(args.runner),str(worker)],env=dict(os.environ,SMB1_V2_JOB=str(job_path)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=args.timeout)
        counters=dict(line.split('=',1) for line in (args.out/'complete.txt').read_text().splitlines())
        require(counters.pop('status')=='ok','Native worker did not finish')
        counters={key:int(value) for key,value in counters.items()}
        episodes=read_rows(args.out/'episodes.csv'); events=read_rows(args.out/'milestones-raw.csv')
        families=read_rows(args.out/'families.csv')
        expected=['baseline']+[t['id'] for t in config['trials']]
        require([f['family_id'] for f in families]==[f['id'] for f in config['continuations']],'Family inventory mismatch')
        for family,actual in zip(config['continuations'],families):
            require(actual['status'] in {'hit','skipped'},'Unknown family status')
            n=len(family['trials']) if actual['status']=='hit' else 0
            require(int(actual['children'])==n,'Child count mismatch')
            if n:
                expected += [family['from_trial']+'--'+family['id']+'--'+t['id'] for t in family['trials']]
        require([row['episode_id'] for row in episodes]==expected,'Episode inventory mismatch')
        require(counters['episodes']==len(expected)<=job['bounds']['max_episodes'],'Episode counter mismatch')
        require(counters['control_replays']==1+len(expected)-(len(config['trials'])+1)<=job['bounds']['max_control_replays'],'Control counter mismatch')
        require(counters['emulated_frames']<=job['bounds']['max_emulated_frames'],'Frame counter exceeds derived bound')
        require(counters['comparison_frames']>=0,'Invalid comparison count')
        episode_map={r['episode_id']:r for r in episodes}
        event_times={}; milestones={m['id']:m for m in job['milestones']}
        for row in events:
            key=(row['episode_id'],row['milestone_id'])
            require(key not in event_times and key[0] in episode_map and key[1] in milestones,'Invalid/duplicate event')
            frame=int(row['frame']); definition=milestones[key[1]]; episode=episode_map[key[0]]
            require(max(definition['start_frame'],int(episode['branch_frame'])+1)<=frame<=min(definition['end_frame'],int(episode['end_frame'])),'Event outside episode/window')
            require(len(bytes.fromhex(row['ram_hex']))==2048,'Event lacks full RAM snapshot')
            event_times[key]=frame
        for row in events:
            episode=episode_map[row['episode_id']]
            parent=episode['parent_episode']
            ref=job['references'].get(row['milestone_id'])
            parent_frame=event_times.get((parent,row['milestone_id']))
            # A parent's earlier contact before the child branch is not the
            # same episode event as a later child contact with that label.
            if parent_frame is not None and parent_frame<=int(episode['branch_frame']):
                parent_frame=None
            row.update(score_event(int(row['frame']),ref,parent_frame))
            row['reference_label']=ref['label'] if ref else ''
            row['kind']=milestones[row['milestone_id']]['kind']
            row['ram_sha256']=h.digest(bytes.fromhex(row['ram_hex']))
        raw_fields=['episode_id','milestone_id','frame','ram_hex']+[w[0] for w in job['watches']]
        write_rows(args.out/'milestones.csv',events,raw_fields+['reference_frames_earlier','parent_frames_earlier','reference_label','kind','ram_sha256'])
        out_movies=args.out/'candidates'; out_movies.mkdir()
        for row in episodes:
            require(len(bytes.fromhex(row['terminal_ram_hex']))==2048,'Episode lacks terminal RAM')
            (out_movies/(row['episode_id']+'.fm2')).write_bytes(candidates[row['episode_id']])
        manifest.update(status='complete',counters=counters,
            candidate_sha256={eid+'.fm2':h.digest(candidates[eid]) for eid in expected},
            distinct_movie_count=len({candidates[eid] for eid in expected}),
            reference_evidence_verified=True)
        print(f"Completed {len(episodes)} logical episodes, {counters['control_replays']} replay controls, {len(events)} milestone snapshots.")
        print('Native diagnostic deltas only; original-start FCEUX is required for timing claims.')
    except Exception as error:
        manifest.update(status='failed',error=str(error)); raise
    finally:
        manifest.update(finished_at=h.now(),wall_seconds=round(time.perf_counter()-started,6))
        manifest['outputs_sha256']={p.name:sha(p) for p in args.out.iterdir() if p.is_file() and p.name!='run.json'}
        (args.out/'run.json').write_text(json.dumps(manifest,indent=2)+'\n')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,required=True)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--movie',type=Path,default=ROOT/'movies/reference/happylee-smb-warps-1715M.fm2')
    parser.add_argument('--rom',type=Path,default=ROOT/'roms/Super Mario Bros. (Japan, USA).nes')
    parser.add_argument('--runner',type=Path,default=ROOT/'external/nesl/build/nesl')
    parser.add_argument('--timeout',type=float,default=180)
    args=parser.parse_args()
    for key in ('config','out','movie','rom','runner'):
        value=getattr(args,key)
        if value is not None:setattr(args,key,value.expanduser().resolve())
    try:run(args)
    except (ValueError,KeyError,TypeError,OSError,subprocess.SubprocessError) as error:
        parser.exit(1,f'V2 harness error: {error}\n')


if __name__=='__main__':main()
