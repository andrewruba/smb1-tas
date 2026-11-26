#!/usr/bin/env python3
"""Couple roof-edge braking with the translated warp-zone return sequence."""
import argparse
from pathlib import Path
from common import RETIMED, TARGET, compress, pads, write_config

SEED = RETIMED


def changes_for(turn, gap, shift):
    boost = 7663 - shift
    changes = {frame: '........' for frame in range(7622, 7715)}
    changes.update({frame: 'R.....B.' for frame in range(7622, turn)})
    changes[turn] = 'RL......'
    changes.update({frame: '.L......' for frame in range(turn + gap, boost - 3)})
    # Preserve three neutral frames boost-3 .. boost-1 before the ground boost.
    changes[boost] = '.L....B.'
    changes[boost + 1] = 'R.......'
    changes.update({frame: '.L.....A' for frame in range(boost + 2, boost + 5)})
    changes.update({frame: '.L......' for frame in range(boost + 5, boost + 10)})
    changes[boost + 26] = '.L....B.'
    changes[boost + 27] = '.L......'
    changes.update({frame: '.......A' for frame in range(boost + 28, boost + 31)})
    changes.update({frame: '..D.....' for frame in range(7702, 7715)})
    return changes


def generate():
    source = pads(SEED)
    anchor = changes_for(7625, 10, 0)
    assert all(anchor[frame] == source[frame - 1] for frame in range(7622, 7702))
    assert all(anchor[frame] == '........' for frame in range(7660, 7663))
    trials = [dict(id='noop', edits=[])]
    for turn in range(7623, 7629):
        for gap in range(4, 11):
            for shift in range(7):
                trials.append(dict(id=f't{turn}-g{gap}-s{shift}',
                                   edits=compress(changes_for(turn, gap, shift))))
    assert len(trials) == 295
    return dict(branch_frame=7621, end_frame=8000, target=TARGET, trials=trials)


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    write_config(args.out, generate())
