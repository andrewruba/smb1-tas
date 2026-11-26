#!/usr/bin/env python3
"""Capture screenshots of verified FM2 playback using pinned, read-only FCEUX."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parents[3]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--start', type=int, default=7460)
    parser.add_argument('--end', type=int, default=7543)
    parser.add_argument('--variant', choices=['facing3-high','facing0-high'], default='facing3-high')
    args = parser.parse_args()
    assert 1 <= args.start < args.end
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    (out / 'frames').mkdir()
    tc = json.loads((ROOT / 'toolchain.json').read_text())
    binary = Path(tc['fceux']['binary_path'])
    rom = ROOT / tc['baseline']['local_rom_path']
    movie = ROOT / f'experiments/E019-code-inconsistencies/vine/candidates/{args.variant}.fm2'
    worker = Path(__file__).with_suffix('.lua')
    assert sha(binary) == tc['fceux']['binary_sha256']
    assert sha(rom) == 'f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de'
    movie_hashes = {
        'facing3-high': 'e28efff0e07b0362575287a1cff34e00df86562cf9f7a883a3ca2772a9fd5902',
        'facing0-high': '7291959eb94b2d8617edcc0f99ef371375b6b44953af1dba399bc29de1af1e77',
    }
    assert sha(movie) == movie_hashes[args.variant]
    config = out / 'config'
    config.mkdir()
    (config / 'fceux.cfg').write_text('SDL.VideoDriver = 2\nSDL.PAL = 0\nSDL.NewPPU = 0\n')
    qt = out / 'qt-config/TasEmulators.org'
    qt.mkdir(parents=True)
    (qt / 'fceux.ini').write_text('[Application]\nLanguage=en\nNativeSettingsMigrated=true\n')
    cmd = [str(binary),'--sound','0','--pal','0','--newppu','0','--no-config','1',
           '--playmov',str(movie),'--loadlua',str(worker),str(rom)]
    manifest = dict(status='running', movie=str(movie), start_frame=args.start,
                    end_frame=args.end, command=cmd, hashes={k:sha(v) for k,v in
                    dict(movie=movie,rom=rom,emulator=binary,worker=worker,driver=Path(__file__)).items()})
    try:
        with (out / 'run.log').open('w') as log:
            subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=True, timeout=55,
                env=dict(os.environ,SMB1_E019_VIDEO_OUT=str(out),SMB1_E019_VIDEO_START=str(args.start),
                         SMB1_E019_VIDEO_END=str(args.end),FCEUX_CONFIG_DIR=str(config),
                         XDG_CONFIG_HOME=str(out / 'qt-config')))
        assert (out / 'complete.txt').read_text() == 'ok\n'
        rows = list(csv.DictReader((out / 'trace.csv').open()))
        assert [int(row['frame']) for row in rows] == list(range(args.start,args.end+1))
        frames = sorted((out / 'frames').glob('*.png'))
        assert len(frames) == args.end-args.start+1
        manifest.update(status='complete',trace_sha256=sha(out / 'trace.csv'),
                        frame_sha256={p.name:sha(p) for p in frames})
    except Exception as error:
        manifest.update(status='failed',error=str(error))
        raise
    finally:
        (out / 'capture.json').write_text(json.dumps(manifest,indent=2)+'\n')
    print(json.dumps(dict(status=manifest['status'],frames=len(frames),output=str(out))))


if __name__ == '__main__':
    main()
