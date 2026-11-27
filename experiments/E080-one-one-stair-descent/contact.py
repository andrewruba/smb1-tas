#!/usr/bin/env python3
"""Validate measured 1-1 seeds and run a bounded contact search in native nesl."""

from argparse import ArgumentParser
import csv
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys

from scout import HERE, PARENTS, ROOT


sys.path.insert(0, str(ROOT / 'scripts'))
from try_inputs import ROM_SHA256, git_provenance, lua_value, read_movie  # noqa: E402


WORKER = HERE / 'contact.lua'
PLAN = HERE / 'contact-plan.json'
LOCAL = ROOT / 'local/experiments/E080'
COMMON, BRANCH, LAST = 1077, 1278, 1293
WIDTH = 192
ACTIONS = sorted(sum(bits) for bits in product((0, 128), (0, 64), (0, 2), (0, 1)))
Y_RANGES = ((145, 148), (149, 151), (152, 155), (156, 159), (160, 164), (165, 176))
EXTRA = {
    'stock': ('stair1-j1230-h2', 'stair2-j1232-h1', 'stair1-j0-h0'),
    'phase': ('stair1-j1230-h2', 'stair2-j1232-h1', 'stair1-j0-h0'),
    'lead': ('stair1-j1232-h1', 'stair1-j1230-h2', 'stair1-j0-h0'),
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def relative(path):
    return str(path.relative_to(ROOT))


def point(row):
    ram = bytes.fromhex(row['ram_hex'])
    assert len(ram) == 2048 and ram[0xe] == 8
    x16 = (ram[0x6d] * 256 + ram[0x86]) * 16 + ram[0x400] // 16
    speed = int.from_bytes(ram[0x57:0x58], 'little', signed=True)
    return dict(episode=row['episode_id'], ram=ram, x16=x16, speed=speed, y=ram[0xce])


def select(name):
    folder = LOCAL / f'stair-{name}-001'
    run = json.loads((folder / 'run.json').read_text())
    path = folder / 'trace.csv'
    assert run['status'] == 'complete' and run['outputs_sha256']['trace.csv'] == digest(path)
    assert run['hashes_sha256']['movie'] == PARENTS[name][1]
    with path.open() as stream:
        branch = {row['episode_id']: point(row) for row in csv.DictReader(stream)
                  if int(row['frame']) == BRANCH}
    choices = ['baseline', *EXTRA[name]]
    for low, high in Y_RANGES:
        match = [p for p in branch.values() if p['episode'] != 'baseline' and
                 low <= p['y'] <= high and p['x16'] >= 3146 * 16 and p['speed'] >= 24]
        if match:
            choices.append(min(match, key=lambda p: (-p['x16'], -p['speed'], p['episode']))['episode'])
    selected, seen = [], set()
    for episode in dict.fromkeys(choices):
        p = branch[episode]
        if p['ram'] in seen:
            continue
        seen.add(p['ram'])
        movie = folder / 'candidates' / f'{episode}.fm2'
        assert digest(movie) == run['candidate_sha256'][movie.name]
        selected.append(dict(id=f'{name}-{episode}', path=relative(movie), sha256=digest(movie),
                             branch_ram_hex=p['ram'].hex(), x16=p['x16'], y=p['y'], speed=p['speed']))
    return selected, {relative(p): digest(p) for p in (folder / 'run.json', path)}


def configuration():
    toolchain = json.loads((ROOT / 'toolchain.json').read_text())
    rom = ROOT / toolchain['baseline']['local_rom_path']
    runner = ROOT / toolchain['nesl']['executable_path']
    assert digest(rom) == ROM_SHA256 == toolchain['baseline']['rom_file_sha256']
    source_paths = [Path(__file__), WORKER, HERE / 'scout.py', ROOT / 'scripts/try_inputs.py',
                    ROOT / 'toolchain.json', ROOT / 'external/smb1-disassembly/src/prg.asm', rom, runner]
    pins = {relative(path): digest(path) for path in source_paths}
    seeds = []
    for name in PARENTS:
        chosen, evidence = select(name)
        seeds.extend(chosen)
        pins.update(evidence)
    assert 3 <= len(seeds) <= 30
    return dict(common=COMMON, branch=BRANCH, last=LAST, width=WIDTH, actions=ACTIONS,
                max_expansions=len(seeds) * (LAST - BRANCH) * WIDTH * len(ACTIONS),
                files_sha256=pins, seeds=seeds), rom, runner


def run(plan, rom, runner, out):
    _, _, _, inputs = read_movie(PARENTS['stock'][0])
    seeds = []
    for seed in plan['seeds']:
        raw, _, _, rows = read_movie(ROOT / seed['path'])
        assert sha256(raw).hexdigest() == seed['sha256'] and rows[:COMMON] == inputs[:COMMON]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(rows, inputs))
        assert len(rows) == len(inputs) and not any(row[0] for row in rows[COMMON:LAST])
        assert all(row[1] in ACTIONS for row in rows[BRANCH:LAST])
        seeds.append(dict(id=seed['id'], branch_ram_hex=seed['branch_ram_hex'],
                          masks={frame: rows[frame-1][1] for frame in range(COMMON + 1, LAST + 1)}))
    out = out.resolve()
    assert out.is_relative_to(LOCAL)
    provenance = git_provenance()
    out.mkdir(parents=True, exist_ok=False)
    job_file = out / 'job.lua'
    job = {key: plan[key] for key in ('common', 'branch', 'last', 'width', 'actions', 'max_expansions')}
    job_file.write_text('return ' + lua_value(dict(job, rom=str(rom), out=str(out),
                                                inputs=inputs[:LAST], seeds=seeds)) + '\n')
    report = dict(status='running', source=provenance, definition_sha256=digest(PLAN),
                  job_sha256=digest(job_file))
    try:
        with (out / 'runner.log').open('w') as log:
            subprocess.run([str(runner), str(WORKER)], env={**os.environ,
                           'SMB1_E080_CONTACT_JOB': str(job_file)}, stdout=log,
                           stderr=subprocess.STDOUT, timeout=480, check=True)
        stats = dict(line.split('=', 1) for line in (out / 'complete.txt').read_text().splitlines())
        assert stats.pop('status') == 'ok'
        report.update(status='complete', counters={k: int(v) for k, v in stats.items()})
    except Exception as error:
        report.update(status='failed', error=str(error))
        raise
    finally:
        report['outputs_sha256'] = {p.name: digest(p) for p in sorted(out.iterdir()) if p.is_file()}
        (out / 'run.json').write_text(json.dumps(report, indent=2) + '\n')
    print(json.dumps(report['counters']))


if __name__ == '__main__':
    parser = ArgumentParser(description=__doc__)
    command = parser.add_mutually_exclusive_group(required=True)
    command.add_argument('--freeze', action='store_true')
    command.add_argument('--check', action='store_true')
    command.add_argument('--out', type=Path)
    args = parser.parse_args()
    plan, rom, runner = configuration()
    encoded = json.dumps(plan, indent=2) + '\n'
    if args.freeze:
        with PLAN.open('x') as stream:
            stream.write(encoded)
    else:
        assert PLAN.read_text() == encoded, 'Frozen contact plan differs'
    print(f'{len(plan["seeds"])} contact seeds, up to {plan["max_expansions"]} expansions')
    if args.out:
        run(plan, rom, runner, args.out)
