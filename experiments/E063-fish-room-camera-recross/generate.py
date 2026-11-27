#!/usr/bin/env python3
"""Generate a finite controller-only camera re-cross experiment."""
import argparse
import hashlib
from itertools import product
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GENERATED = ROOT / "local/experiments/E063/generated"
DONOR = ROOT / "local/reference/maru-rtarules-6456-related.fm2"
DONOR_SHA = "270f0c3ddcbedd110fb1eb76b23eccfa80a5e4f07183eb35efdeed250599c2cd"
NORMALIZED = DONOR.with_name("maru-rtarules-e063-neutral-p2.fm2")
TRACE = "local/experiments/E025/fresh-r000-001/trace.csv"
TRACE_SHA = "558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c"
BASE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
B = "......B."
L = ".L....B."
R = "R.....B."
LR = "RL....B."
RA = "R.....BA"


def unpack_donor():
    raw = DONOR.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == DONOR_SHA
    headers, masks, commands = [], [], []
    for line in raw.splitlines():
        if line.startswith(b"|"):
            empty, command, mask, port2, extra1, extra2 = line.decode("ascii").split("|")
            assert not any((empty, port2, extra1, extra2))
            masks.append(mask)
            commands.append(command)
        else:
            assert not masks
            headers.append(line)
    assert len(masks) == 17882
    assert headers.count(b"port1 0") == 1
    headers[headers.index(b"port1 0")] = b"port1 1"
    rows = [f"|{command}|{mask}|........||".encode("ascii")
            for command, mask in zip(commands, masks)]
    return masks, b"\n".join(headers + rows) + b"\n"


def mask_edits(commands, first):
    edits = []
    for index, buttons in enumerate(commands):
        if edits and buttons == edits[-1]["buttons"]:
            edits[-1]["length"] += 1
        else:
            edits.append(dict(frame=first+index, length=1, buttons=buttons))
    return edits


def trial_grid(masks):
    source = dict(enumerate(masks[16464:16560], 16465))
    assert [source[f] for f in range(16495, 16499)] == [L, B, R, B]
    assert [source[f] for f in range(16517, 16521)] == [L, R, RA, L]
    assert source[16557] == "..D....."
    trials = []
    for offset, preparation, recross, pulse in product(
        range(2, 7), range(-2, 3), range(-2, 3), (R, LR)
    ):
        edited = source.copy()
        edited.update((f, L) for f in range(16493, 16501))
        edited.update(enumerate((L, B, R, B), 16495+preparation))
        edited.update((f, L) for f in range(16516, 16522))
        edited.update(enumerate((pulse, RA), 16518+recross))
        name = f"o{offset}-setup{preparation+2}-turn{recross+2}-{'r' if pulse == R else 'lr'}"
        trials.append(dict(id=name, edits=mask_edits([edited[f] for f in range(16465, 16561)], 16465-offset)))
    return trials


def config(trials, branch):
    end = 16755
    room = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
    active = {**room, "0x000e": 8, "0x0750": 2, "0x0751": 0}
    cam = {"0x071a": 13, "0x071c": 17}
    marks = [
        dict(id="water_destination", kind="diagnostic", start_frame=branch+1, end_frame=16540,
             when=active),
        dict(id="boundary_recross_candidate", kind="diagnostic", start_frame=16496, end_frame=16534,
             when={**active, **cam, "0x006d": 13, "0x0086": 128, "0x0775": 1},
             previous={"0x006d":13, "0x0086":127, "0x071a":13, "0x071c":16}),
        dict(id="water_pipe_entry", kind="diagnostic", start_frame=16530, end_frame=16575,
             when={**active, "0x000e":3, "0x006d":13, "0x0086":{"min":68,"max":76},
                   "0x00ce":80, "0x00b5":1}, previous={"0x000e":8}),
        dict(id="water_ready", kind="section", start_frame=16610, end_frame=end,
             when={**active, "0x074e":0}),
    ]
    return dict(schema_version=3, branch_frame=branch, end_frame=end, trials=trials,
                milestones=marks, references={"water_ready": {
                    "label":"Original-start FCEUX R000", "frame":16719, "kind":"section",
                    "movie_sha256":BASE_SHA, "evidence_path":TRACE, "evidence_sha256":TRACE_SHA}},
                continuations=[],
                limits=dict(max_episodes=len(trials)+1,
                            max_emulated_frames=branch+(len(trials)+2)*(end-branch)),
                trace_windows=[dict(start_frame=16490, end_frame=16534)],
                watches={"scroll_amount":"0x0775", "player_scroll":"0x06ff",
                         "player_scroll_x":"0x0755", "scroll_lock":"0x0723",
                         "parser_task":"0x071f", "enemy_data_offset":"0x0739",
                         "running_timer":"0x0783", "running_speed_flag":"0x0703"},
                event_context=dict(before_frames=3, after_frames=3, first_failure=False,
                                   milestones=[m["id"] for m in marks],
                                   max_snapshots=(len(trials)+1)*7*len(marks)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    masks, donor = unpack_donor()
    if not args.check:
        GENERATED.mkdir(parents=True, exist_ok=True)
    outputs = {
        NORMALIZED: donor,
        GENERATED / "donor.json": (json.dumps(config([dict(id="unchanged_control", edits=[])], 16463),
                                         indent=2)+"\n").encode(),
        GENERATED / "pilot.json": (json.dumps(config(trial_grid(masks), 16457),
                                        indent=2)+"\n").encode(),
    }
    for path, data in outputs.items():
        if args.check:
            assert path.read_bytes() == data, path
        else:
            with path.open("xb") as stream:
                stream.write(data)


if __name__ == "__main__":
    main()
