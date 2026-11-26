"""Pinned input/evidence helpers for the E042 interior beam; no gameplay."""
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = 'experiments/E042-top-clip-force-phase/direct-pipe/candidates/contact-a.fm2'
PARENT_SHA = '687e85ae95d3e85c9d6a5f33736d22f42c863888e46ee4bcdfda114c22809471'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def actions():
    return sorted(r+l+u+d+b+a for r in (0,128) for l in (0,64)
                  for u in (0,16) for d in (0,32) for b in (0,2) for a in (0,1))


def configuration():
    pins = json.loads((HERE/'definition.json').read_text())['files_sha256']
    evidence = json.loads((HERE/'source-evidence.json').read_text())
    for name, digest in {**pins, **evidence['files_sha256']}.items():
        assert sha(ROOT/name) == digest, name
    required = ['common.py','search.py','search.lua','export_prefix.py','plan.json',
                'README.md','source-evidence.json','evidence/branch.json',
                'evidence/parent-controls.csv','evidence/e017-reference.csv','evidence/geometry.csv']
    assert all(str((HERE/name).relative_to(ROOT)) in pins for name in required)
    plan = json.loads((HERE/'plan.json').read_text())
    assert (plan['parent'],plan['parent_sha256']) == (PARENT,PARENT_SHA)
    assert (plan['branch'],plan['last'],plan['width'],plan['keep_final']) == (7065,7141,256,32)
    assert plan['actions'] == actions() and len(actions()) == 64
    assert plan['maximum_expansions'] == 76*256*64 == 1245184
    assert (plan['phases'],plan['phase_quota'],plan['phase_progress'],plan['phase_offset']) == (16,8,4,4)
    assert plan['region_boundaries'] == [1182,1236,1278]
    assert plan['height_targets'] == [144,112,64,112]
    assert plan['separation_goal'] == 132 and plan['offset_rank_cap'] == 150
    assert plan['phase_progress_velocity_horizon'] == 20
    assert plan['phase_progress_separation_penalty'] == 0
    assert plan['strong_x7141'] == 1305.5 and plan['continuation_trials'] == 0
    assert plan['active_predicate'] == {'world':3,'level':1,'mode':1,'task':3,'engine':8,'area_type':2,'yhigh':1}
    toolchain = json.loads((ROOT/'toolchain.json').read_text())
    runner = ROOT/toolchain['nesl']['executable_path']
    rom = ROOT/toolchain['baseline']['local_rom_path']
    for path in (ROOT/'scripts/try_inputs.py', ROOT/'toolchain.json', runner, rom):
        assert str(path.relative_to(ROOT)) in pins
    # Import shared code only after its hash has been checked.
    spec = importlib.util.spec_from_file_location('e042_interior_harness',ROOT/'scripts/try_inputs.py')
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    assert sha(rom) == h.ROM_SHA256 == toolchain['baseline']['rom_file_sha256']
    raw, lines, indices, inputs = h.read_movie(ROOT/PARENT)
    assert sha(ROOT/PARENT) == PARENT_SHA and len(inputs) == 17868
    assert not any(row[0] for row in inputs[7063:7141])
    assert all(row[1] in actions() for row in inputs[7065:7141])
    prior = ROOT/evidence['parent_observation']
    parent_rows = {int(r['frame']):r for r in rows(prior/'checkpoints.csv')
                   if r['trial_id']=='contact-a' and 7065<=int(r['frame'])<=7141}
    controls = rows(HERE/'evidence/parent-controls.csv')
    assert len(controls) == len(parent_rows) == 77
    assert controls == [parent_rows[f] for f in range(7065,7142)]
    fields = [k for k in controls[0] if k not in ('trial_id','frame')]
    assert len(fields) == len(plan['watches']) == 51
    assert set(fields) == set(plan['watches'])
    prior_ram = {int(r['frame']):r['ram_hex'] for r in rows(prior/'geometry-ram.csv')
                 if r['trial_id']=='contact-a' and 7065<=int(r['frame'])<=7110}
    assert len(prior_ram) == 46 and all(len(bytes.fromhex(s))==2048 for s in prior_ram.values())
    branch = json.loads((HERE/'evidence/branch.json').read_text())
    assert branch['state'] == parent_rows[7065]
    assert hashlib.sha256(bytes.fromhex(prior_ram[7065])).hexdigest() == branch['ram_sha256']
    b = bytes.fromhex(prior_ram[7065])
    assert (b[0x6d]*256+b[0x86]+b[0x400]/256,b[0xce],b[0x57],b[0x700],b[0x705],b[0x785]) == (1151.25,144,0,0,252,16)
    assert (b[0x71a]*256+b[0x71c],b[0x33],b[0x45],b[0x490]) == (1034,2,2,253)
    # Confirm the soft height preferences against the actual loaded block buffer.
    for tile in rows(HERE/'evidence/geometry.csv'):
        x,y,address,value = (int(tile[k]) for k in ('x','y','address','metatile'))
        col = x//16%32
        assert address == (0x500 if col<16 else 0x5d0)+col%16+y-32
        assert b[address] == value
    for x,y,value in ((1152,176,20),(1168,176,21),(1216,144,82),(1232,144,93),
                      (1248,96,18),(1264,96,19),(1280,144,82),(1296,144,92)):
        col=x//16%32;address=(0x500 if col<16 else 0x5d0)+col%16+y-32
        assert b[address] == value
    old = {int(r['frame']):r for r in rows(ROOT/evidence['e017_trace'])
           if r['trial_id']=='k0' and 7065<=int(r['frame'])<=7141}
    reference = rows(HERE/'evidence/e017-reference.csv')
    assert len(reference)==77 and reference==[old[f] for f in range(7065,7142)]
    def point(r):
        x=int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256
        camera=int(r['camera_page'])*256+int(r['camera_x'])
        return dict(x=x,camera=camera,separation=x-camera,y=int(r['y']),speed=int(r['speed']),state=int(r['state']))
    assert point(old[7141]) == plan['e017_at7141']
    # Confirm the reference really is the unchanged retimed parent, not a displaced suffix.
    ref_run=json.loads((ROOT/evidence['e017_run']).read_text())
    assert ref_run['hashes_sha256']['movie']==evidence['e017_movie_sha256']
    assert sha(Path(ref_run['movie']))==evidence['e017_movie_sha256']
    assert next(t for t in ref_run['config']['trials'] if t['id']=='k0')['edits']==[]
    return h,plan,runner,rom,lines,indices,inputs,prior_ram,parent_rows,{f:point(r) for f,r in old.items()}


def movie_for_masks(h,lines,indices,branch,masks):
    assert all(mask in actions() for mask in masks)
    edits=[dict(frame=f,length=1,buttons=''.join(button if mask&(1<<(7-i)) else '.'
            for i,button in enumerate(h.BUTTONS))) for f,mask in enumerate(masks,branch+1)]
    content=h.edited_movie(lines,indices,dict(edits=edits))
    after=content.splitlines(keepends=True)
    assert len(after)==len(lines)
    allowed=set(indices[branch:branch+len(masks)])
    for i,(a,b) in enumerate(zip(lines,after)):
        if i not in allowed:
            assert a==b
        else:
            aa,bb=a.split(b'|'),b.split(b'|')
            assert aa[:2]==bb[:2] and aa[3:]==bb[3:]
            assert aa[2][4:6]==bb[2][4:6]  # Start/Select unchanged.
    return content
