#!/usr/bin/env python3
"""Check source/retained-evidence audits offline. No emulator imports or calls."""
import csv
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))

definition = json.loads((HERE / 'definition-v2.json').read_text())
for name, digest in definition['audit_inputs_and_scripts_sha256'].items():
    assert sha(ROOT / name) == digest, name

pins = {}
for name in definition['fact_files']:
    facts = json.loads((HERE / name).read_text())
    for source, digest in facts.get('pins', facts.get('sha256', {})).items():
        assert sha(ROOT / source) == digest, source
        assert pins.get(source, digest) == digest, source
        pins[source] = digest

for script, outputs in definition['reproduction_scripts'].items():
    with tempfile.TemporaryDirectory(prefix='smb-e055-') as directory:
        result = subprocess.run([sys.executable, str(HERE / script), directory],
                                cwd=ROOT, capture_output=True, text=True)
        assert result.returncode == 0, result.stdout + result.stderr
        for output in outputs:
            assert (Path(directory) / Path(output).name).read_bytes() == (HERE / output).read_bytes(), output
    print(script + ': exact reproduction')

for script in definition['verification_scripts']:
    result = subprocess.run([sys.executable, str(HERE / script)], cwd=ROOT,
                            capture_output=True, text=True)
    assert result.returncode == 0, result.stdout + result.stderr
    print(script + ': retained evidence and source bound pass')

# Independently rederive the entrance arm's selected RAM values and source records.
entrance = HERE / 'entrance-pose-route'
facts = json.loads((entrance / 'facts-corrected.json').read_text())
for name, digest in facts['outputs'].items():
    assert sha(entrance / name) == digest, name
baseline = {int(r['frame']): r for r in rows(ROOT / 'local/experiments/E025/fresh-r000-001/trace.csv')}
selected = rows(entrance / 'selected-states.csv')
field_checks = 0
for row in selected:
    old = baseline[int(row['frame'])]
    for key, value in row.items():
        if key == 'world_x':
            assert float(value) == int(old['x_page'])*256 + int(old['x']) + int(old['x_sub'])/256
        elif key == 'camera':
            assert int(value) == int(old['camera_page'])*256 + int(old['camera_x'])
        else:
            assert int(value) == int(old[key]), (row['frame'], key)
        field_checks += 1
assert len(selected) == facts['historical_selected_states'] == 35

source = (ROOT / 'external/smb1-disassembly/src/levels/enemies.asm').read_text()
decoded = []
for label in ['E_CastleArea6', 'E_WaterArea3']:
    body = re.split(r'^\w+:', source.split(label + ':', 1)[1], maxsplit=1, flags=re.M)[0]
    raw = [int(v, 16) for line in body.splitlines() if '.db' in line
           for v in re.findall(r'\$([0-9a-fA-F]{2})', line.split(';')[0])]
    offset = page = 0
    page_selected = False
    while raw[offset] != 255:
        a, b = raw[offset:offset+2]
        row = a & 15
        length = 3 if row == 14 else 2
        if b & 128 and not page_selected:
            page += 1
            page_selected = True
        if row == 15 and not page_selected:
            page = b & 63
            page_selected = True
        if row == 14:
            x = page*256 + (a & 240)
            decoded.append(dict(stream=label, offset=str(offset),
                bytes=' '.join(f'{v:02x}' for v in raw[offset:offset+length]),
                x=str(x), pointer=str(b), world_index=str(raw[offset+2] >> 5),
                entrance=str(raw[offset+2] & 31), minimum_camera=str(max(0, x-303))))
        offset += length
        if row != 15:
            page_selected = False
assert decoded == rows(entrance / 'route-records-corrected.csv')
assert len(decoded) == facts['route_records'] == 8
# Actual destination selection while the camera is still4096 confirms the page.
r = baseline[17497]
assert (int(r['camera_page'])*256 + int(r['camera_x']), int(r['area_pointer']), int(r['entrance']), int(r['enemy_offset'])) == (4096, 229, 1, 49)
assert (4096+303)//16*16 >= 4336 and (4096+303)//16*16 < 4592

entries = rows(ROOT / 'experiments/E039-turnback-input-beam/evidence/entry-selection.csv')
assert len(entries) == facts['e039_checked_entries'] == 64
assert sorted({int(r['room_ready'])-int(r['frame']) for r in entries}) == facts['e039_readiness_minus_entry_values']
assert sorted({int(r['facing']) for r in entries}) == facts['e039_entry_facing_values']
assert sorted({int(r['signed_speed']) for r in entries}) == facts['e039_entry_speed_values']
assert min(float(r['x']) for r in entries) == facts['e039_entry_x_min']
assert max(float(r['x']) for r in entries) == facts['e039_entry_x_max']
print(json.dumps(dict(unique_pins=len(pins), entrance_selected_fields=field_checks,
                      destination_records=len(decoded), retained_entries=len(entries),
                      new_input_histories=0, new_emulator_runs=0)))
