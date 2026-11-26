#!/usr/bin/env python3
"""E043: unchanged original-start movie observation; never edits or exports inputs."""
import argparse, csv, hashlib, importlib.util, json, os, subprocess
from datetime import datetime, timezone
from pathlib import Path
HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def read_movie(path, harness):
    # Small local extension of the pinned harness parser: disconnected P2 is empty.
    raw = path.read_bytes(); headers = {}; inputs = []
    for line in raw.splitlines():
        if line.startswith(b'|'):
            fields = line.decode('ascii').split('|')
            assert len(fields) == 6 and fields[0] == fields[4] == fields[5] == '', 'FM2 row shape'
            assert fields[1] in ('0','1','2'), 'unsupported movie command'
            p2 = harness.button_mask(fields[3], True) if headers.get('port1') == '1' else 0
            if headers.get('port1') == '0': assert fields[3] == '', 'disconnected P2 input'
            inputs.append([int(fields[1]), harness.button_mask(fields[2], True), p2])
        elif line.strip():
            assert not inputs, 'header after inputs'
            key, _, value = line.decode('utf-8').partition(' ')
            assert key not in headers or key == 'comment', 'duplicate header'
            headers[key] = value
    for key, value in {'version':'3','palFlag':'0','fourscore':'0','port0':'1','port2':'0','romChecksum':'base64:jjYwGG411HcjG/j9UOVM3Q=='}.items():
        assert headers.get(key) == value, key
    assert headers['port1'] in ('0','1') and inputs
    assert 'savestate' not in headers
    for key in ('binary','FDS','NewPPU','RAMInitOption','RAMInitSeed','microphone'):
        assert headers.get(key, '0') == '0', key
    if headers['port1'] == '1': assert inputs == harness.read_movie(path)[3]
    return headers, inputs

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--parent', choices=('donor','r000'), default='donor')
    ap.add_argument('--out', type=Path)
    ap.add_argument('--check', action='store_true')
    args=ap.parse_args()
    definition=json.loads((HERE/'definition.json').read_text())
    for path, digest in definition['files_sha256'].items(): assert sha(ROOT/path)==digest, path
    plan=json.loads((HERE/'plan.json').read_text())
    spec=importlib.util.spec_from_file_location('e043_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    parsed={}
    for name, parent in plan['parents'].items():
        path=ROOT/parent['path'];headers, inputs=read_movie(path,h)
        assert len(inputs)==parent['input_rows'] and sha(path)==parent['sha256']
        assert not any(row[0] for row in inputs[2:plan['end_frame']]), 'reset after initial startup'
        assert len(inputs)>=plan['end_frame']
        parsed[name]=(headers,inputs)
    headers,inputs=parsed[args.parent]
    job=dict(rom=str(ROOT/plan['rom']),inputs=inputs,end_frame=plan['end_frame'],parent=args.parent)
    serialized='return '+h.lua_value(job)+'\n'
    if args.check:
        print(f"{len(definition['files_sha256'])} pins; both unchanged movie parsers and exact job serialization pass; no gameplay.")
        return
    assert args.out, '--out required for execution'
    out=args.out.resolve();assert out.parent==ROOT/'local/experiments/E043'
    out.mkdir(parents=True,exist_ok=False)
    (out/'job.lua').write_text(serialized)
    report=dict(status='running',source=h.git_provenance(),created_at=datetime.now(timezone.utc).isoformat(),parent=args.parent,parent_path=plan['parents'][args.parent]['path'],
        parent_sha256=plan['parents'][args.parent]['sha256'],movie_header=headers,unchanged_original_inputs=True,
        changed_input_histories=0,explicit_unchanged_histories=1,automatic_full_state_repeats=1,
        end_frame_bound=plan['end_frame'],definition_sha256=sha(HERE/'definition.json'),job_sha256=sha(out/'job.lua'))
    (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    try:
        command=[str(ROOT/plan['runner']),str(HERE/'observe.lua')]
        report['command']=command
        with (out/'runner.log').open('w') as log:
            subprocess.run(command,env=dict(os.environ,E043_JOB=str(out/'job.lua'),E043_OUT=str(out)),stdout=log,stderr=subprocess.STDOUT,check=True,timeout=240)
        assert (out/'complete.txt').read_text()=='ok\n'
        with (out/'summary.csv').open() as f: summary=next(csv.DictReader(f))
        with (out/'trace.csv').open() as f: rows=list(csv.DictReader(f))
        branch,terminal=int(summary['branch_frame']),int(summary['terminal_frame'])
        assert len(rows)==terminal-branch+1
        assert (out/'branch-ram.hex').read_text().strip()==next(csv.DictReader((out/'ram.csv').open()))['ram_hex']
        with (out/'ram.csv').open() as f:
            snapshots=list(csv.DictReader(f))
        assert len(snapshots)==len(rows) and all(len(bytes.fromhex(r['ram_hex']))==2048 for r in snapshots)
        events=[]
        previous=None
        for row in rows:
            x=int(row['xpage'])*256+int(row['x'])+int(row['xsub'])/256
            camera=int(row['camera_page'])*256+int(row['camera_x'])
            reasons=[]
            if row['world']=='3' and row['level']=='0' and row['side_timer']=='16': reasons.append('after_frame_timer16')
            if previous:
                for field in ('engine','star_task','world','level','pointer'):
                    if row[field]!=previous[field]: reasons.append(field+'_change')
                if abs(int(row['relative_x'])-int(previous['relative_x']))>128: reasons.append('relative_x_wrap_candidate')
            if reasons: events.append(dict(frame=row['frame'],reasons=';'.join(reasons),x=x,camera=camera,separation=x-camera,engine=row['engine'],star_task=row['star_task'],side_timer=row['side_timer'],collision=row['collision']))
            previous=row
        with (out/'events.csv').open('w') as f:
            writer=csv.DictWriter(f,fieldnames=('frame','reasons','x','camera','separation','engine','star_task','side_timer','collision'))
            writer.writeheader();writer.writerows(events)
        if args.parent=='r000':
            assert branch==3981 and summary['target_frame']=='6584', 'R000 section calibration'
        report.update(status='complete',branch_frame=branch,terminal_frame=terminal,
            target_frame=int(summary['target_frame']) if summary['target_frame'] else None,
            full_state_repeat_passed=True,trace_rows=len(rows),watched_fields=len(rows[0])-1,
            full_ram_pairs=len(snapshots),terminal_ram_repeat=True,
            outputs_sha256={p.name:sha(p) for p in out.iterdir() if p.name!='observation.json'})
    except Exception as error:
        report.update(status='failed',error=str(error));raise
    finally:
        (out/'observation.json').write_text(json.dumps(report,indent=2)+'\n')
    print(json.dumps({k:report[k] for k in ('status','parent','branch_frame','target_frame','trace_rows','full_ram_pairs')}))
if __name__=='__main__':main()
