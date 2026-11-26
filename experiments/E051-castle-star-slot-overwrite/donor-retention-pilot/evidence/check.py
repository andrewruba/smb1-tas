#!/usr/bin/env python3
"""Revalidate the two retained observations offline; do not launch FCEUX."""
import csv
import hashlib
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
import observe


def main():
    plan, pins = observe.check()
    evidence = json.loads((HERE / 'evidence.json').read_text())
    for name, digest in evidence['verified_source_hashes'].items():
        assert hashlib.sha256((observe.ROOT / name).read_bytes()).hexdigest() == digest, name
    histories = []
    frames = samples = pairs = 0
    for wait in (512, 768):
        out = observe.ROOT / f'local/experiments/E051/donor-retention{wait}-001'
        report = json.loads((out / 'run.json').read_text())
        start = json.loads((out / 'start.json').read_text())
        assert report['status'] == 'complete' and report['actual_completed_frames_verified']
        assert start['source'] == {'commit': '1a82b100380a9dbb28489559e3e1ff2d294af349', 'dirty': False}
        assert hashlib.sha256((out / 'start.json').read_bytes()).hexdigest() == report['start_sha256']
        for name, digest in report['outputs_sha256'].items():
            assert hashlib.sha256((out / name).read_bytes()).hexdigest() == digest, name
        validated = observe.validate(out, wait, plan)
        assert all(report[k] == v for k, v in validated.items())
        frames += validated['actual_completed_frames']
        samples += validated['trace_rows']
        pairs += validated['historical_full_ram_pairs']
        with (out / 'trace.csv').open() as stream:
            ram = {int(row['frame']): bytes.fromhex(row['ram_hex']) for row in csv.DictReader(stream)}
        compact = next(item for item in evidence['runs'] if item['wait'] == wait)
        assert compact['run_sha256'] == hashlib.sha256((out / 'run.json').read_bytes()).hexdigest()
        for checkpoint in compact['checkpoints']:
            b = ram[checkpoint['frame']]
            assert hashlib.sha256(b).hexdigest() == checkpoint['ram_sha256']
            if 'ram_hex' in checkpoint:
                assert b.hex() == checkpoint['ram_hex']
            assert b[14] == checkpoint['engine'] and b[0xce] == checkpoint['player_y']
            assert list(b[0x4ac:0x4b0]) == checkpoint['player_bbox']
            assert list(b[0x4c0:0x4c4]) == checkpoint['spiny4']['bbox']
        first_death = next(f for f, b in ram.items() if f >= 7469 and b[14] == 11)
        assert first_death == 7689
        assert ram[7688][14] == 8 and ram[7688][0xce] == 60 and ram[7688][0x9f] == 252
        assert list(ram[7689][0x4ac:0x4b0]) == [241, 76, 251, 88]
        assert list(ram[7689][0x4c0:0x4c4]) == [246, 70, 255, 76]
        assert all(all(ram[f][15+s] for s in range(5)) and ram[f][14] == 8 for f in range(7624, 7689))
        assert all(ram[f][20] == 0 and ram[f][0x746] == 0 for f in range(7469, 7690))
        histories.append(ram)
    compared = [f for f in histories[0] if f <= 7689]
    assert len(compared) == 422
    assert all(histories[0][f] == histories[1][f] for f in compared)
    assert (frames, samples, pairs) == (19600, 5066, 840)
    print(f'E051 retention: {pins} definition pins, {frames} completed frames, '
          f'{samples} RAM samples and {pairs} historical pairs pass; no emulator executed.')


if __name__ == '__main__':
    main()
