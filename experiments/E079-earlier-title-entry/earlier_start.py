#!/usr/bin/env python3
"""Define the eight one-frame Start presses preceding the R000 Start press."""

from hashlib import sha256
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / 'local/experiments/E079/generated/earlier-start.json'
PARENT = ROOT / 'movies/reference/happylee-smb-warps-1715M.fm2'
PARENT_SHA = '66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b'
BRANCH, END = 4, 2505


def config():
    trials = [dict(id=f'start{frame}', edits=[
        dict(frame=frame, length=1, buttons='....T...'),
        dict(frame=42, length=1, buttons='........'),
    ]) for frame in range(34, 42)]
    game = {'0x0770': 1, '0x075f': 0, '0x075c': 0}
    play = {**game, '0x0772': 3, '0x000e': 8, '0x0751': 0}
    definitions = [
        ('title_accept', 'diagnostic', 33, 59, {**game, '0x0772': 0}),
        ('lives_timer_load', 'diagnostic', 33, 59,
         {**game, '0x0772': 1, '0x073c': 7, '0x07a0': 7}),
        ('lives_timer_tick', 'diagnostic', 33, 59,
         {**game, '0x0772': 1, '0x073c': 7, '0x07a0': 6, '0x077f': 20}),
        ('one_one_play', 'section', 170, 225, {**play, '0x074e': 1, '0x0750': 194}),
        ('one_two_play', 'section', 2430, END,
         {**play, '0x075c': 1, '0x074e': 2, '0x0750': 192}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind=kind, start_frame=start, end_frame=end, when=when)
                            for name, kind, start, end, when in definitions],
                references={}, continuations=[],
                trace_windows=[dict(start_frame=start, end_frame=end)
                               for start, end in ((30, 58), (188, 200), (2479, 2490))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


if __name__ == '__main__':
    if sha256(PARENT.read_bytes()).hexdigest() != PARENT_SHA:
        raise SystemExit('R000 movie SHA-256 mismatch')
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open('x') as output:
        output.write(json.dumps(config(), indent=2) + '\n')
