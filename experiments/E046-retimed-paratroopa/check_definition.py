#!/usr/bin/env python3
"""Build/check the exact E046 input definition. Never launch an emulator."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
REFERENCE = 'local/experiments/E044/pilot-001/results.csv'
REFERENCE_SHA = '8066c3f82d135be4a01a319d74d469f53d5e99c7d99af2a2d3bc7b242373bc04'
CASES = [('noop', []), ('j16036-h1-j16065-h32', [(16036,1),(16065,32)]),
         ('j16037-h1-j16066-h32', [(16037,1),(16066,32)])]


def sha(raw): return hashlib.sha256(raw).hexdigest()
def encode(value): return (json.dumps(value, indent=2)+'\n').encode()


def build():
    spec = importlib.util.spec_from_file_location('e046_v2', ROOT/'scripts/try_inputs_v2.py')
    v2 = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v2)
    h = v2.h
    raw, lines, indices, inputs = h.read_movie(ROOT/PARENT)
    assert sha(raw) == PARENT_SHA and len(inputs) == 17868
    assert sha((ROOT/REFERENCE).read_bytes()) == REFERENCE_SHA
    trials, movies = [], []
    for name, holds in CASES:
        edits = []
        if name != 'noop':
            for frame in range(16036, 16134):
                # Whole-mask edits preserve U/D/Start/Select. P2/commands are untouched.
                mask = (inputs[frame-1][1] & ~0xc3) | 0x82
                if any(jump <= frame < jump+hold for jump,hold in holds):
                    mask |= 1
                buttons = ''.join(c if mask & (1 << (7-i)) else '.'
                                  for i, c in enumerate(h.BUTTONS))
                if edits and edits[-1]['buttons'] == buttons:
                    edits[-1]['length'] += 1
                else:
                    edits.append(dict(frame=frame, length=1, buttons=buttons))
        trial = dict(id=name, edits=edits)
        trials.append(trial)
        movie = v2.export_episode(lines, indices, trial)
        result = movie.splitlines(keepends=True)
        assert len(result) == len(lines)
        changed = []
        row_frames = {index: frame for frame, index in enumerate(indices, 1)}
        for index, (before, after) in enumerate(zip(lines, result)):
            if before == after:
                continue
            frame = row_frames[index]
            assert name != 'noop' and 16036 <= frame <= 16133
            a, b = before.split(b'|'), after.split(b'|')
            assert a[:2] == b[:2] and a[3:] == b[3:]
            old_mask, new_mask = h.button_mask(a[2].decode(), True), h.button_mask(b[2].decode(), True)
            expected = (old_mask & ~0xc3) | 0x82 | int(any(jump <= frame < jump+hold for jump,hold in holds))
            assert new_mask == expected
            changed.append(frame)
        assert (movie == raw) == (name == 'noop')
        movies.append(dict(episode_id=name, sha256=sha(movie),
                           changed_frame_count=len(changed),
                           first_changed_frame=changed[0] if changed else None,
                           last_changed_frame=changed[-1] if changed else None))
    room = {'0x075f':7,'0x075c':3,'0x0770':1,'0x0772':3,
            '0x000e':8,'0x074e':3,'0x0750':101,'0x0751':1}
    target = {**room,'0x0751':12,'0x006d':12}
    milestones = [
        dict(id='floor_support', kind='diagnostic', start_frame=16051, end_frame=16065,
             when={**room,'0x001d':0,'0x0057':40,'0x00b5':1,'0x00ce':176,
                   '0x006d':8,'0x0086':dict(min=96,max=160)}),
        dict(id='retained_gravity_stomp', kind='diagnostic', start_frame=16069, end_frame=16069,
             previous={'0x000f':1,'0x0016':14,'0x009f':dict(min=128,max=255),'0x0709':40},
             when={**room,'0x000f':1,'0x0016':0,'0x001d':1,'0x009f':252,'0x0709':40,
                   '0x006d':8,'0x0086':138,'0x00b5':1,'0x00ce':dict(min=152,max=156)}),
        dict(id='slot1_stomp', kind='diagnostic', start_frame=16070, end_frame=16100,
             previous={'0x0010':1,'0x0017':14},
             when={**room,'0x0010':1,'0x0017':0,'0x009f':252}),
        dict(id='pipe_support', kind='diagnostic', start_frame=16099, end_frame=16133,
             when={**room,'0x001d':0,'0x00b5':1,'0x00ce':128,
                   '0x006d':8,'0x0086':dict(min=212,max=252)}),
        dict(id='fullspeed_pipe_support', kind='diagnostic', start_frame=16099, end_frame=16133,
             when={**room,'0x001d':0,'0x0057':40,'0x00b5':1,'0x00ce':128,
                   '0x006d':8,'0x0086':dict(min=212,max=252)}),
        dict(id='interior_support', kind='diagnostic', start_frame=16099, end_frame=16133,
             when={**room,'0x001d':0,'0x00b5':1,'0x00ce':144,
                   '0x006d':8,'0x0086':dict(min=212,max=252)}),
        dict(id='checkpoint16069',kind='diagnostic',start_frame=16069,end_frame=16069,when=room),
        dict(id='checkpoint16099',kind='diagnostic',start_frame=16099,end_frame=16099,when=room),
        dict(id='correct_room', kind='section', start_frame=16036, end_frame=16420, when=target),
    ]
    config = dict(schema_version=2, branch_frame=16035, end_frame=16420,
        trials=trials, milestones=milestones,
        references={'correct_room':dict(label='R000 correct room from existing E044 observation',
            frame=16354, kind='section', movie_sha256=PARENT_SHA,
            evidence_path=REFERENCE, evidence_sha256=REFERENCE_SHA)},
        continuations=[], limits=dict(max_episodes=4,max_emulated_frames=17960),
        watches={'frame_counter':'0x0009','enemy0_flag':'0x000f','enemy0_id':'0x0016',
                 'enemy0_state':'0x001e','enemy0_x_page':'0x006e','enemy0_x':'0x0087',
                 'enemy0_y':'0x00cf','enemy0_collision':'0x0491',
                 'enemy1_flag':'0x0010','enemy1_id':'0x0017','enemy1_state':'0x001f',
                 'enemy1_x_page':'0x006f','enemy1_x':'0x0088','enemy1_y':'0x00d0',
                 'enemy1_collision':'0x0492','stomp_timer':'0x0791',
                 'enemy2_flag':'0x0011','enemy2_id':'0x0018','enemy2_y':'0x00d1',
                 'enemy2_collision':'0x0493'},
        trace_windows=[dict(start_frame=16035,end_frame=16135),
                       dict(start_frame=16160,end_frame=16185)])
    job = v2.validate_config(config,inputs)
    assert job['bounds'] == dict(max_episodes=4,max_control_replays=1,max_emulated_frames=17960)
    assert len(trials) == 3 and len({m['sha256'] for m in movies}) == 3
    manifest = dict(id='E046',parent=PARENT,parent_sha256=PARENT_SHA,
        explicit_entries=3,logical_episodes=4,distinct_full_movies=3,
        automatic_baseline_sha256=PARENT_SHA,movies=movies)
    return {'config.json':encode(config),'inputs.json':encode(manifest)}


def pin_paths():
    return sorted([PARENT, REFERENCE, 'scripts/try_inputs.py','scripts/try_inputs_v2.py',
        'scripts/try_inputs_v2.lua','toolchain.json','external/nesl/build/nesl',
        'roms/Super Mario Bros. (Japan, USA).nes','external/smb1-disassembly/src/prg.asm',
        'external/smb1-disassembly/src/ram.asm','local/reference/smb1-disassembly/smb1.lst',
        'local/experiments/E044/observed-001/branch-ram.hex',
        'local/experiments/E044/observed-001/geometry-ram.csv',
        'local/experiments/E025/fresh-r000-001/columns.csv',
        'local/experiments/E025/fresh-r000-001/trace.csv',
        *[str((HERE/name).relative_to(ROOT)) for name in
          ('plan.json','source-audit.md','config.json','inputs.json','check_definition.py')]])


if __name__ == '__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freeze',action='store_true')
    args=parser.parse_args()
    generated=build()
    for name, data in generated.items():
        path=HERE/name
        if args.freeze:
            assert not path.exists(),path
            path.write_bytes(data)
        else:
            assert path.read_bytes() == data,name
    plan=json.loads((HERE/'plan.json').read_text())
    assert (plan['branch_frame'],plan['mutation_end_frame'],plan['end_frame']) == (16035,16133,16420)
    assert plan['bounds'] == dict(logical_episodes=4,control_replays=1,emulated_frames=17960)
    pins={p:sha((ROOT/p).read_bytes()) for p in pin_paths()}
    definition=dict(id='E046',status='frozen_definition_not_execution',files_sha256=pins)
    if args.freeze:
        assert not (HERE/'definition.json').exists()
        (HERE/'definition.json').write_bytes(encode(definition))
    else:
        assert json.loads((HERE/'definition.json').read_text()) == definition
    print(f'E046: {len(pins)} pins; exact 3 entries / 4 episodes / 1 control / 17960 updates; no gameplay.')
