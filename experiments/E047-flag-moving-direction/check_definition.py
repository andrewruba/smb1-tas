#!/usr/bin/env python3
"""Freeze/check E047's five exact Right overlays; no emulator execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
REFERENCE = 'local/experiments/E028/bonus-001/results.csv'
REFERENCE_SHA = '967c02898d771c348941337f7a5c57b3651a0123a4142ffbbf81f4cab5461169'
CASES = [('noop', []), ('grab-right', [1288]), ('phase-six', list(range(1234,1240))),
         ('phase-six-grab-right', [*range(1234,1240),1288]),
         ('early-phase-four-grab-right', [1078,*range(1234,1238),1288])]


def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return (json.dumps(value,indent=2)+'\n').encode()


def build():
    spec=importlib.util.spec_from_file_location('e047_v2',ROOT/'scripts/try_inputs_v2.py')
    v2=importlib.util.module_from_spec(spec);spec.loader.exec_module(v2);h=v2.h
    raw,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    assert sha(raw)==PARENT_SHA and len(inputs)==17868
    assert sha((ROOT/REFERENCE).read_bytes())==REFERENCE_SHA
    trials,movies=[],[]
    for name,frames in CASES:
        edits=[];expected=list(lines)
        for frame in frames:
            assert inputs[frame-1][1]==0,('expected neutral parent P1',frame)
            parts=expected[indices[frame-1]].split(b'|')
            parts[2]=b'R'+parts[2][1:]
            expected[indices[frame-1]]=b'|'.join(parts)
            buttons=parts[2].decode('ascii')
            if edits and edits[-1]['frame']+edits[-1]['length']==frame and edits[-1]['buttons']==buttons:
                edits[-1]['length']+=1
            else:edits.append(dict(frame=frame,length=1,buttons=buttons))
        trial=dict(id=name,edits=edits);trials.append(trial)
        movie=v2.export_episode(lines,indices,trial)
        assert movie==b''.join(expected)
        assert [f for f,i in enumerate(indices,1) if expected[i]!=lines[i]]==frames
        for frame in frames:
            a=lines[indices[frame-1]].split(b'|');b=expected[indices[frame-1]].split(b'|')
            assert a[:2]==b[:2] and a[3:]==b[3:] and a[2][1:]==b[2][1:]
        movies.append(dict(episode_id=name,sha256=sha(movie),changed_frames=frames))
    area={'0x075f':0,'0x075c':0,'0x0770':1,'0x0772':3,
          '0x074e':1,'0x0750':194,'0x0751':0}
    milestones=[
        dict(id='first_base_ground',kind='diagnostic',start_frame=1280,end_frame=1286,
             when={**area,'0x000e':8,'0x001d':0,'0x006d':12,
                   '0x0086':dict(min=84,max=95),'0x00b5':1,'0x00ce':dict(min=160,max=176)}),
        dict(id='flag_engine4',kind='diagnostic',start_frame=1280,end_frame=1400,
             when={**area,'0x000e':4,'0x001d':3}),
        dict(id='flag_engine5',kind='diagnostic',start_frame=1280,end_frame=1400,
             when={**area,'0x000e':5}),
        dict(id='first_star2',kind='diagnostic',start_frame=1280,end_frame=1600,
             when={**area,'0x000e':5,'0x0746':2}),
        dict(id='timer6_task4',kind='diagnostic',start_frame=1750,end_frame=2000,
             previous={'0x0746':3},
             when={**area,'0x000e':5,'0x0746':4,'0x000f':1,'0x0016':49,'0x0796':6}),
        dict(id='correct_1_2',kind='section',start_frame=1078,end_frame=2600,
             when={'0x075f':0,'0x075c':1,'0x0770':1,'0x0772':3,'0x000e':8,
                   '0x074e':2,'0x0750':192,'0x0751':0,'0x006d':0}),
    ]
    config=dict(schema_version=2,branch_frame=1077,end_frame=2600,trials=trials,
        milestones=milestones,references={'correct_1_2':dict(
            label='R000 correct 1-2 control from existing E028 bonus observation',
            frame=2486,kind='section',movie_sha256=PARENT_SHA,
            evidence_path=REFERENCE,evidence_sha256=REFERENCE_SHA)},
        continuations=[],limits=dict(max_episodes=6,max_emulated_frames=11738),
        watches={'frame_counter':'0x0009','running_speed':'0x0703','running_timer':'0x0783',
                 'climb_timer':'0x0789','flag_contact_y':'0x070f',
                 'star_flag0':'0x000f','star_id0':'0x0016','star_interval0':'0x0796',
                 'clock_hundreds':'0x07f8','clock_tens':'0x07f9','clock_ones':'0x07fa',
                 'clock_timer':'0x0787','fireworks':'0x06d7'},
        trace_windows=[dict(start_frame=a,end_frame=b) for a,b in
            [(1077,1086),(1175,1177),(1230,1235),(1280,1340),(1411,1415),(1814,1818)]])
    job=v2.validate_config(config,inputs)
    assert job['bounds']==dict(max_episodes=6,max_control_replays=1,max_emulated_frames=11738)
    assert len(trials)==5 and len({m['sha256'] for m in movies})==5
    return {'config.json':encode(config),'inputs.json':encode(dict(id='E047',parent=PARENT,
        parent_sha256=PARENT_SHA,explicit_entries=5,logical_episodes=6,distinct_full_movies=5,
        automatic_baseline_sha256=PARENT_SHA,movies=movies))}


def pin_paths():
    return sorted([PARENT,REFERENCE,'scripts/try_inputs.py','scripts/try_inputs_v2.py',
        'scripts/try_inputs_v2.lua','toolchain.json','external/nesl/build/nesl',
        'roms/Super Mario Bros. (Japan, USA).nes','external/smb1-disassembly/src/prg.asm',
        'external/smb1-disassembly/src/ram.asm','local/reference/smb1-disassembly/smb1.lst',
        'local/experiments/E017/physics-baseline-001/trace.csv',
        'local/experiments/E025/fresh-r000-001/columns.csv',
        'local/experiments/E025/fresh-r000-001/trace.csv',
        *[str((HERE/n).relative_to(ROOT)) for n in
          ('plan.md','check_definition.py','config.json','inputs.json')]])


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--freeze',action='store_true');args=p.parse_args()
    for name,data in build().items():
        path=HERE/name
        if args.freeze:assert not path.exists();path.write_bytes(data)
        else:assert path.read_bytes()==data,name
    definition=dict(id='E047',status='frozen_definition_not_execution',
                    files_sha256={name:sha((ROOT/name).read_bytes()) for name in pin_paths()})
    path=HERE/'definition.json'
    if args.freeze:assert not path.exists();path.write_bytes(encode(definition))
    else:assert json.loads(path.read_text())==definition
    print(f'E047: {len(pin_paths())} pins; exact5 entries /6 episodes /1 control /11738 updates; no gameplay.')
