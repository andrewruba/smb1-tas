#!/usr/bin/env python3
"""Pinned input helpers for E018's finite raised-pipe searches."""
import hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[3]
BASE = ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2'
BASE_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
TARGET = {'0x075f': 7, '0x075c': 3, '0x0770': 1, '0x0772': 3,
          '0x000e': 8, '0x074e': 3, '0x0750': 101, '0x0751': 12, '0x006d': 12}
def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()
def pads():
    assert sha(BASE) == BASE_SHA
    return [r.split('|')[2] for r in BASE.read_text().splitlines() if r.startswith('|')]
def compress(masks):
    out = []
    for frame, buttons in sorted(masks.items()):
        if out and out[-1]['buttons'] == buttons and out[-1]['frame'] + out[-1]['length'] == frame:
            out[-1]['length'] += 1
        else:
            out.append(dict(frame=frame, length=1, buttons=buttons))
    return out
