#!/usr/bin/env python3
"""Rebuild compact E041 independent evidence from completed, unchanged replays."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NATIVE = ROOT/'local/experiments/E041/pilot-observed-001'
FCEUX = ROOT/'local/experiments/E041/fceux-combined-001'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def build():
    validation = json.loads((FCEUX/'validation.json').read_text())
    assert validation['status'] == 'complete' and validation['original_start']
    assert (validation['first'],validation['last']) == (6758,6791)
    assert validation['new_input_trials'] == 0
    inputs = json.loads((HERE/'inputs.json').read_text())
    expected_movie = next(row['sha256'] for row in inputs['movies'] if row['trial_id']=='combined')
    assert validation['hashes']['movie'] == expected_movie == sha(HERE/'candidates/combined.fm2')
    toolchain = json.loads((ROOT/'toolchain.json').read_text())
    for key,path in dict(driver=HERE/'verify.py',worker=HERE/'verify.lua',
        game_source=ROOT/'external/smb1-disassembly/src/prg.asm',
        game_listing=ROOT/'local/reference/smb1-disassembly/smb1.lst',
        harness=ROOT/'scripts/try_inputs.py',toolchain=ROOT/'toolchain.json',
        emulator=Path(toolchain['fceux']['binary_path']),
        rom=ROOT/toolchain['baseline']['local_rom_path']).items():
        assert validation['hashes'][key] == sha(path),key
    assert validation['hashes']['emulator'] == toolchain['fceux']['binary_sha256']
    assert validation['hashes']['rom'] == toolchain['baseline']['rom_file_sha256']
    assert validation['settings'] == dict(PAL=0,NewPPU=0)
    assert (FCEUX/'complete.txt').read_text() == 'ok\n'
    for name,digest in validation['outputs'].items():
        assert sha(FCEUX/name) == digest,name
    native_report = json.loads((NATIVE/'observation.json').read_text())
    assert native_report['status'] == 'complete' and native_report['job_reconstructed']
    assert native_report['new_input_trials'] == 0
    for name,digest in native_report['outputs_sha256'].items():
        assert sha(NATIVE/name) == digest,name
    observer = ROOT/'experiments/E026-collision-discovery/observe.lua'
    assert sha(observer) == native_report['worker_sha256']
    watch = {name:int(address,16) for name,address in re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}",observer.read_text())}
    assert len(watch)==51
    native = {int(row['frame']):row for row in rows(NATIVE/'checkpoints.csv') if row['trial_id']=='combined'}
    base = {int(row['frame']):row for row in rows(NATIVE/'checkpoints.csv') if row['trial_id']=='base-coin'}
    fceux = {int(row['frame']):bytes.fromhex(row['ram_hex']) for row in rows(FCEUX/'trace.csv')}
    assert set(native)==set(range(6759,6792)) and set(fceux)==set(range(6758,6792))
    assert all(len(memory)==2048 for memory in fceux.values())
    assert fceux[6758] == bytes.fromhex((NATIVE/'branch-ram.hex').read_text().strip())
    terminal = next(row for row in rows(NATIVE/'terminal.csv') if row['trial_id']=='combined')
    assert fceux[6791] == bytes.fromhex(terminal['ram_hex'])
    for frame,row in native.items():
        for name,address in watch.items():
            assert int(row[name]) == fceux[frame][address],(frame,name)
    changes = {str(frame):[name for name in watch if native[frame][name]!=base[frame][name]]
               for frame in range(6759,6765)}
    assert changes['6759'] == ['force','saved_pad']
    assert all(changes[str(frame)]==['force'] for frame in range(6760,6765))
    hooks = rows(FCEUX/'hooks.csv')
    def one(frame,site):
        matches=[row for row in hooks if int(row['frame'])==frame and row['site']==site]
        assert len(matches)==1,(frame,site,len(matches))
        row=matches[0]; memory=bytes.fromhex(row['ram_hex'])
        return row,memory
    _,friction = one(6789,'friction')
    assert [friction[a] for a in (0x57,0x705,0x700,0x703,0x33,0x45,0x701,0x702)] == [0,244,1,39,1,2,1,160]
    head,head_ram=one(6790,'head_probe_result')
    assert int(head['cpu_a'])==82 and head_ram[3]==82
    assert (head_ram[0x6d]*256+head_ram[0x86],head_ram[0x400],head_ram[0xce],head_ram[0x9f]) == (472,0,172,252)
    _,collision=one(6790,'head_collision')
    assert collision[0x6d]*256+collision[0x86]==472 and collision[0xce]==172
    assert (fceux[6789][0x6d]*256+fceux[6789][0x86],fceux[6789][0xce],fceux[6789][0x1d]) == (472,176,0)
    assert (fceux[6790][0x66e],fceux[6790][0x784],fceux[6790][0x9f]) == (35,16,0)
    selected=[]
    for frame,site in ((6789,'friction'),(6789,'head_probe_result'),(6789,'land'),
                       (6789,'impede'),(6790,'head_probe_result'),(6790,'head_collision'),
                       (6790,'impede'),(6791,'head_probe_result')):
        row,memory=one(frame,site)
        selected.append(dict(frame=frame,site=site,cpu_a=int(row['cpu_a']),
            x=memory[0x6d]*256+memory[0x86]+memory[0x400]/256,y=memory[0xce],
            yspeed=memory[0x9f],speed=memory[0x57],force=memory[0x705],
            cached_speed=memory[0x700],running_speed=memory[0x703],facing=memory[0x33],
            moving=memory[0x45],metatile=memory[3],brick=memory[0x66e],bounce_timer=memory[0x784],
            ram_sha256=hashlib.sha256(memory).hexdigest()))
    paths=[FCEUX/'validation.json',FCEUX/'trace.csv',FCEUX/'hooks.csv',NATIVE/'observation.json',
           NATIVE/'checkpoints.csv',NATIVE/'terminal.csv',NATIVE/'branch-ram.hex',HERE/'verification-plan.json']
    return dict(status='verified_local_contact',movie_sha256=expected_movie,original_start=True,
        new_input_trials=0,compared_updates=33,fields_per_update=51,matching_values=1683,
        matching_full_ram_snapshots=2,bytes_per_snapshot=2048,mismatches=0,
        capped_force_prefix_differences=changes,head_collision_frame=6790,
        hook_evidence=selected,fceux_provenance=validation,
        evidence_hashes={str(path.relative_to(ROOT)):sha(path) for path in paths},
        scope='Original-start FCEUX confirms the coupled contact, the exact native updates and the actual brick-head handler. Subsequent ejection still moves backward. No completed passage, earlier warp or full-run saving is established.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args=parser.parse_args()
    result=build(); data=(json.dumps(result,indent=2)+'\n').encode()
    path=HERE/'evidence/verification.json'
    if args.write:
        path.write_bytes(data)
    else:
        assert path.read_bytes()==data
    print('E041 FCEUX: 1683 values and two full RAM snapshots match; brick-head handler observed at6790. No timing gain.')


if __name__=='__main__':
    main()
