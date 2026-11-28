#!/usr/bin/env python3
"""Generate NES controller timing variants at the World 1-2 warp approach."""

import hashlib
from itertools import groupby, product
import json

from floor import OUT, PARENT, ROOM, window


BRANCH, END = 3325, 4010
DOWN, NEUTRAL = "..D.....", "........"
SEEDS = {
    "ground": ("j3113-a28-shift-1-run", "264a1e6f36f4406c2b7700bef6b9785f4da5a8c1f582469c3f1c8538b3c8171b"),
    "air": ("floor-stock-a", "b322eec88f5f0ba7aa819ff170d1926260675cf6850257734979f4cd3a3f3577"),
    "coast": ("j3112-a34-shiftp0-coast", "8ef1dd672a5443f2e68be76cb19037a5f6bf0780d18a86ddaeb249c2f011cd6b"),
}


def edits(first, masks):
    for buttons, block in groupby(masks):
        length = sum(1 for _ in block)
        yield dict(frame=first, length=length, buttons=buttons)
        first += length


def episode(parent, lift, wall, down):
    changes = []
    if lift:
        masks = (parent[frame - 1][:-1] + parent[frame - lift - 1][-1]
                 for frame in range(BRANCH + 1, 3546))
        changes.extend(edits(BRANCH + 1, masks))
    if wall:
        masks = (parent[frame - wall - 1] for frame in range(3546, 3646))
        changes.extend(edits(3546, masks))
    if down != 3766:
        changes.extend([dict(frame=down, length=1, buttons=DOWN),
                        dict(frame=3766, length=1, buttons=NEUTRAL)])
    return dict(id=f"lift{lift}-wall{wall}-down{down}", edits=changes)


def event(event_id, first, last, when, kind="diagnostic"):
    return dict(id=event_id, kind=kind, **window(first, last), when=when)


def config(parent):
    trials = [episode(parent, lift, wall, down)
              for lift, wall, down in product(range(-2, 3), range(-2, 3), (3758, 3766))
              if (lift, wall, down) != (0, 0, 3766)]
    assert len(trials) == 49
    world_four = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3}
    milestones = [
        event("wall-x2688", 3558, 3645,
              {**ROOM, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}),
        event("warp-four", 3680, 3770, {**ROOM, "0x06d6": 4}),
        event("grounded-pipe", 3748, 3770,
              {**ROOM, "0x06d6": 4, "0x006d": 11, "0x0086": {"min": 36, "max": 44},
               "0x00ce": 128, "0x001d": 0}),
        event("world-four-pipe", 3748, 3880,
              {**world_four, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
        event("world-four-playable", 3920, END,
              {**world_four, "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6}, "section"),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[window(3545, 3557), window(3570, 3595), window(3756, 3767)],
                watches={"warp-control": "0x06d6"},
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parent = [line.split("|")[2].replace(" ", ".")
              for line in PARENT.read_text().splitlines() if line.startswith("|")]
    assert parent[3765] == DOWN and parent[3757] == NEUTRAL
    for native_name, expected in SEEDS.values():
        movie = OUT / "floor-001/candidates" / f"{native_name}.fm2"
        data = movie.read_bytes()
        assert hashlib.sha256(data).hexdigest() == expected
        rows = [line.split("|")[2].replace(" ", ".")
                for line in data.decode().splitlines() if line.startswith("|")]
        assert rows[BRANCH - 2:] == parent[BRANCH - 2:]
    (OUT / "carry.json").write_text(json.dumps(config(parent), indent=2) + "\n")


if __name__ == "__main__":
    main()
