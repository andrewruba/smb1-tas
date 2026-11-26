#!/usr/bin/env python3
"""Two-entry diagnostic of the missing acceleration-force residue class."""
import argparse
from pathlib import Path
from common import PREFIX, compress, pads, write_config

SEED = PREFIX


def generate():
    source = pads(SEED)
    assert source[7066] == 'R.....BA'
    trial = dict(id='omit-right-7067', edits=compress({7067: '.' + source[7066][1:]}))
    return dict(branch_frame=7066, end_frame=7109,
                trials=[dict(id='noop', edits=[]), trial])


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--out', type=Path, required=True)
    args = parser.parse_args()
    write_config(args.out, generate())
