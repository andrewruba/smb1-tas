#!/usr/bin/env python3
"""E039 bounded turn-back input search; --check never starts an emulator."""
import argparse
import csv
import hashlib
import importlib.util
import json
import os
import re
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
EXPECTED_ANCHORS = {
    'r000': PARENT,
    'grounded': 'experiments/E009-grounded-turn/candidates/fastest-grounded-water.fm2',
    'two-hop': 'experiments/E018-transition-gains/turn/candidates/late-water.fm2',
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_harness():
    spec = importlib.util.spec_from_file_location('h', ROOT/'scripts/try_inputs.py')
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    return harness


def configuration():
    plan = json.loads((HERE/'plan.json').read_text())
    toolchain = json.loads((ROOT/'toolchain.json').read_text())
    rom = ROOT/toolchain['baseline']['local_rom_path']
    runner = ROOT/toolchain['nesl']['executable_path']
    worker = HERE/'search.lua'
    pinned = json.loads((HERE/'definition.json').read_text())['files_sha256']
    required = [HERE/'plan.json', HERE/'search.py', HERE/'export_entry.py', worker,
                ROOT/'scripts/try_inputs.py', ROOT/'toolchain.json', runner]
    assert all(str(path.relative_to(ROOT)) in pinned for path in required)
    for name, digest in pinned.items():
        assert sha(ROOT/name) == digest, name
    # Load the imported harness only after checking its pinned bytes.
    h = load_harness()
    assert plan['parent'] == PARENT and plan['parent_sha256'] == PARENT_SHA
    movie = ROOT/plan['parent']
    assert sha(movie) == PARENT_SHA
    assert sha(rom) == h.ROM_SHA256 == toolchain['baseline']['rom_file_sha256']
    _, lines, indices, inputs = h.read_movie(movie)
    assert (plan['branch'], plan['last'], plan['transition_end']) == (16449, 16560, 16800)
    assert len(inputs) >= plan['transition_end']
    actions = sorted(r+l+d+b+a for r in (0,128) for l in (0,64)
                     for d in (0,32) for b in (0,2) for a in (0,1))
    assert plan['actions'] == actions and len(actions) == 32
    assert plan['width'] == 256 and plan['phase_quota'] == 24 and plan['phases'] == 8
    assert plan['per_bucket'] == 1 and plan['keep_final'] == 32
    assert plan['maximum_expansions'] == (plan['last']-plan['branch'])*256*32 == 909312
    assert plan['continuation_limit'] == 64
    assert plan['maximum_continuation_frames'] == 64*(plan['transition_end']-plan['branch']-1) == 22400
    assert plan['conditional_trials'] == 0
    assert (plan['goal_x_min'], plan['goal_x_max_exclusive'], plan['goal_y'], plan['near_wall_x']) == (3396,3405,80,3424)
    assert (plan['load_camera_goal'],plan['turn_x_goal'],plan['loaded_bonus']) == (3345,3458,1000)
    assert plan['baseline_room_ready'] == 16719
    assert not any(row[0] for row in inputs[plan['branch']-2:plan['transition_end']])
    assert all(row[1] in actions for row in inputs[plan['branch']:plan['last']])
    expected_room = {0x75f:7, 0x75c:3, 0x770:1, 0x772:3, 0xe:8,
                     0x74e:0, 0x750:2, 0x751:0}
    assert {int(k,16):v for k,v in plan['room_predicate'].items()} == expected_room
    assert all(type(a) is int and 0 <= a < 2048 for a in plan['bucket_fields'].values())
    assert {a['id']:a['movie'] for a in plan['anchors']} == EXPECTED_ANCHORS
    assert len(plan['anchors']) == 3
    anchors = []
    for anchor in plan['anchors']:
        path = ROOT/anchor['movie']
        assert sha(path) == anchor['sha256'], anchor['id']
        _, _, _, rows = h.read_movie(path)
        assert len(rows) == len(inputs)
        assert rows[:plan['branch']] == inputs[:plan['branch']], anchor['id']
        assert all((a[0],a[2]) == (b[0],b[2]) for a,b in zip(rows,inputs)), anchor['id']
        assert not any(row[0] for row in rows[plan['branch']:plan['transition_end']])
        assert all(row[1] in actions for row in rows[plan['branch']:plan['last']])
        anchors.append(dict(id=anchor['id'], masks={frame:rows[frame-1][1]
            for frame in range(plan['branch']+1,plan['transition_end']+1)}))
    return h, plan, movie, rom, runner, worker, lines, indices, inputs, anchors


def movie_for_masks(h, lines, indices, branch, masks):
    edits = [dict(frame=frame,length=1,buttons=''.join(
        button if mask & (1 << (7-index)) else '.'
        for index,button in enumerate(h.BUTTONS)))
        for frame,mask in enumerate(masks,branch+1)]
    return h.edited_movie(lines,indices,dict(edits=edits))


def export_paths(h, out, plan, lines, indices):
    destination = out/'candidates'
    destination.mkdir()
    seen, hashes, provenance = {}, {}, {}
    with (out/'paths.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            masks = bytes.fromhex(row['masks_hex'])
            frame, rank = int(row['frame']), int(row['rank'])
            assert plan['branch'] < frame <= plan['last'] and rank >= 1
            assert len(masks) == frame-plan['branch']
            assert all(mask in plan['actions'] for mask in masks)
            assert re.fullmatch(r'[A-Za-z0-9_-]+',row['kind'])
            if masks in seen:
                continue
            name = f"{row['kind']}-{frame}-{rank}.fm2"
            content = movie_for_masks(h,lines,indices,plan['branch'],masks)
            path = destination/name
            assert not path.exists(), name
            path.write_bytes(content)
            seen[masks] = name
            hashes[name] = hashlib.sha256(content).hexdigest()
            provenance[name] = dict(kind=row['kind'], frame=frame, rank=rank,
                edited_rows=len(masks), masks_sha256=hashlib.sha256(masks).hexdigest())
    return hashes, provenance


def output_hashes(out):
    return {path.name:sha(path) for path in sorted(out.glob('*.csv'))}


def partial_progress(out):
    last = None
    path = out/'layers.csv'
    if path.exists():
        with path.open(newline='') as stream:
            for row in csv.DictReader(stream):
                if (row.get('frame') or '').isdigit() and (row.get('expanded') or '').isdigit():
                    last = dict(last_flushed_frame=int(row['frame']),
                                completed_layer_expansions=int(row['expanded']))
    return last


def completion(out, plan):
    fields = (out/'complete.txt').read_text().split('\n')
    if fields and fields[-1] == '':
        fields.pop()
    assert len(fields) == 5, fields
    expanded, count, frames = map(int,fields[:3])
    baseline = int(fields[3])
    best = int(fields[4]) if fields[4] else None
    assert 0 <= expanded <= plan['maximum_expansions']
    assert 0 <= count <= plan['continuation_limit']
    assert 0 <= frames <= plan['maximum_continuation_frames']
    assert baseline == plan['baseline_room_ready']
    if best is not None:
        assert plan['branch'] < best <= plan['transition_end']
    with (out/'controls.csv').open(newline='') as stream:
        controls = list(csv.DictReader(stream))
    assert [row['anchor_id'] for row in controls] == [a['id'] for a in plan['anchors']]
    for row in controls:
        assert len(bytes.fromhex(row['terminal_ram_hex'])) == 2048
        if row['anchor_id'] == 'r000':
            assert int(row['first_entry']) == 16549 and int(row['room_ready']) == baseline
    entries = {}
    with (out/'entries.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            entry, frame = int(row['entry_id']), int(row['frame'])
            assert entry >= 1 and entry not in entries
            assert plan['branch'] < frame <= plan['last']
            masks = bytes.fromhex(row['masks_hex'])
            assert len(masks) == frame-plan['branch']
            assert all(mask in plan['actions'] for mask in masks)
            assert len(bytes.fromhex(row['ram_hex'])) == 2048
            entries[entry] = frame
    selected, room_times, simulated = set(), [], 0
    with (out/'continuations.csv').open(newline='') as stream:
        for row in csv.DictReader(stream):
            entry, frame = int(row['entry_id']), int(row['entry_frame'])
            assert entry in entries and entry not in selected and entries[entry] == frame
            selected.add(entry)
            assert len(bytes.fromhex(row['terminal_ram_hex'])) == 2048
            assert int(row['continuation_frames']) == plan['transition_end']-frame
            simulated += plan['transition_end']-frame
            if row['room_ready']:
                ready = int(row['room_ready'])
                assert frame < ready <= plan['transition_end']
                room_times.append(ready)
    assert len(selected) == count and simulated == frames
    assert (min(room_times) if room_times else None) == best
    return dict(adaptive_expansions=expanded, generated_entry_states=len(entries),
        terminal_continuations=count, continuation_frames=frames,
        baseline_room_ready=baseline, best_room_ready=best,
        observed_room_frames_saved=baseline-best if best is not None else None,
        automatic_anchor_continuations=6)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--out',type=Path)
    args = parser.parse_args()
    h,plan,movie,rom,runner,worker,lines,indices,inputs,anchors = configuration()
    if args.check:
        assert args.out is None
        print('E039 definition checked: 32 masks, three shared-prefix anchors, at most 909312 expansions and 64 bounded entry continuations. No emulation.')
        return
    assert args.out is not None,'--out is required after definition commit and root GO'
    out = args.out.resolve()
    assert out.parent == ROOT/'local/experiments/E039'
    out.mkdir(parents=True,exist_ok=False)
    hashes = {key:sha(path) for key,path in dict(movie=movie,rom=rom,runner=runner,
        driver=HERE/'search.py',worker=worker,exporter=HERE/'export_entry.py',plan=HERE/'plan.json',
        definition=HERE/'definition.json',harness=ROOT/'scripts/try_inputs.py',toolchain=ROOT/'toolchain.json').items()}
    meta = dict(status='running',started_at=h.now(),config=plan,source=h.git_provenance(),hashes=hashes,
        adaptive_expansions=None,terminal_continuations=None,continuation_frames=None,
        note='Heuristic full-savestate controller search. Entries and room times are native observations, not calibrated full-run timing. All generated entry histories remain recoverable.')
    manifest = out/'search.json'
    def save():
        manifest.write_text(json.dumps(meta,indent=2)+'\n')
    save()
    try:
        forwarded = ('branch','last','transition_end','actions','width','phase_quota','phases',
            'per_bucket','keep_final','maximum_expansions','continuation_limit','maximum_continuation_frames',
            'goal_x_min','goal_x_max_exclusive','goal_y','near_wall_x','baseline_room_ready',
            'load_camera_goal','turn_x_goal','loaded_bonus')
        job = {key:plan[key] for key in forwarded}
        job.update(rom=str(rom),out=str(out),inputs=inputs,anchors=anchors,
            bucket_addresses=list(plan['bucket_fields'].values()),
            room_predicate=[[int(address,16),value] for address,value in plan['room_predicate'].items()])
        (out/'job.lua').write_text('return '+h.lua_value(job)+'\n')
        meta['job_sha256'] = sha(out/'job.lua')
        save()
        with (out/'run.log').open('w') as log:
            subprocess.run([str(runner),str(worker)],cwd=ROOT,
                env=dict(os.environ,SMB1_E039_JOB=str(out/'job.lua')),
                stdout=log,stderr=subprocess.STDOUT,check=True,timeout=900)
        meta.update(completion(out,plan))
        meta['status'] = 'worker_complete'
        meta['outputs_sha256'] = output_hashes(out)
        save()
        meta['candidate_sha256'],meta['candidate_provenance'] = export_paths(h,out,plan,lines,indices)
        meta['status'] = 'complete'
        print(json.dumps({key:meta[key] for key in ['adaptive_expansions','generated_entry_states',
            'terminal_continuations','continuation_frames','baseline_room_ready','best_room_ready']}))
    except BaseException as error:
        meta['status'] = 'failed'
        meta['error'] = f'{type(error).__name__}: {error}'
        raise
    finally:
        meta['outputs_sha256'] = output_hashes(out)
        meta['finished_at'] = h.now()
        if meta['status'] == 'failed':
            meta['partial_progress'] = partial_progress(out)
        # Preserve any already-exported movies if a later export was interrupted.
        candidate_dir = out/'candidates'
        if candidate_dir.exists():
            meta['candidate_sha256'] = {path.name:sha(path) for path in sorted(candidate_dir.glob('*.fm2'))}
        save()


if __name__ == '__main__':
    main()
