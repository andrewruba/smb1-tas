#!/usr/bin/env python3
"""Compare independent controller masks from the two measured Y112 pipe footholds."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E270"
SOURCE = ROOT / "experiments/E165-eight-four-raised-pipe-approach"
MODEL = ROOT / "experiments/E155-eight-four-wall-contact-model"
sys.path[:0] = [str(MODEL), str(ROOT / "scripts")]
import screen as movement  # noqa: E402
from try_inputs import edited_movie, read_movie  # noqa: E402


START, END, FIRST_DOWN = 16163, 16183, 16177
COMPARATOR, MOUTH = 38854, 2436 * 16
MAX_LIVE, MAX_ADVANCES = 350_000, 12_000_000
AIR = (0, 1, 2, 3, 128, 129, 130, 131)
FIRST = (128, 129, 130, 131)
AIR_DOWN = tuple(mask | 4 for mask in AIR)
PINS = {
    "forward": "de8cc926f5f13c513e2220247988e28b4ab885d84c75476b457bbe570c32bda4",
    "reverse": "85c434784ab9d7a0e8e3f42063bf00a26eb980164907b3ec2db512771b6e2b15",
}


def digest(data):
    return sha256(data).hexdigest()


def button_text(mask):
    return "".join(button if mask & (1 << bit) else "." for bit, button in enumerate("RLDUTSBA"))


def top(pose):
    return (pose.y, pose.state) == (64, 0)


def matching_tiles(pose):
    x = pose.x // 16
    return (top(pose) and 2436 <= x <= 2444 and
            tuple(movement.TILES[(x + offset) // 16][4] for offset in (3, 12)) == (16, 17))


def state_fields(pose):
    speed, force, cached, facing, direction, _, _ = pose.motion
    return dict(x=pose.x / 16, y=pose.y, raw_speed=speed, force=force, cached_speed=cached,
                facing=facing, moving=direction, state=pose.state, side_bits=pose.sides)


def calibration():
    archived = json.loads((SOURCE / "evidence.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    roots, checked = {}, {}
    for name, root_hash in PINS.items():
        folder = ROOT / f"local/experiments/E165/fceux-{name}-001"
        path = folder / "trace.csv"
        validation = json.loads((folder / "validation.json").read_text())
        movie = SOURCE / "candidates" / f"{name}-footing.fm2"
        assert validation["status"] == "complete"
        assert digest(path.read_bytes()) == validation["trace_sha256"] == archived[name]["fceux"]["trace_sha256"]
        assert digest(movie.read_bytes()) == validation["hashes"]["movie"] == archived[name]["closest_movie_sha256"]
        assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in movement.rows(path)
                   if START <= int(row["frame"]) <= END}
        assert list(samples) == list(range(START, END + 1))
        assert all(len(ram) == 2048 and ram[0xE] == 8 for ram in samples.values())
        assert digest(samples[START]) == root_hash
        root = movement.observed(samples[START])
        assert (root.y, root.state, root.motion[0], root.motion[2], root.previous_a) == (112, 0, 0, 40, False)
        pose = root
        for frame in range(START + 1, END + 1):
            ram = samples[frame]
            pose = movement.step(pose, ram[0x6FC])
            assert pose == movement.observed(ram), (name, frame, pose)
        assert top(pose) and samples[END][0x0B] & 4
        assert pose.x == round(16 * archived[name]["closest_on_deadline"]["x"])
        if name == "reverse":
            assert pose.x == COMPARATOR
        roots[name] = root
        checked[name] = dict(root=state_fields(root), root_ram_sha256=root_hash,
                             movie_sha256=validation["hashes"]["movie"], trace_sha256=validation["trace_sha256"],
                             matching_updates=len(samples) - 1, at_deadline=state_fields(pose))
    return roots, checked


def trajectory(root, pads):
    pose = root
    first_support = first_above = first_west = None
    right_contacts = []
    for frame, mask in enumerate(pads, START + 1):
        pose = movement.step(pose, mask)
        if pose.y <= 71 and first_above is None:
            first_above = dict(frame=frame, **state_fields(pose))
        if pose.x < 2419 * 16 and first_west is None:
            first_west = dict(frame=frame, **state_fields(pose))
        if not pose.sides & 1:
            right_contacts.append(frame)
        if top(pose) and first_support is None:
            first_support = dict(frame=frame, **state_fields(pose))
    return dict(frame=START + len(pads), **state_fields(pose), mouth_tiles=matching_tiles(pose),
                first_above_pipe_side=first_above, first_west_of_side=first_west,
                right_side_contact_frames=right_contacts, first_support=first_support,
                inputs=[button_text(mask) for mask in pads])


def search(root):
    frontier = {root: b""}
    history, advances = [], 0
    best = earliest = earliest_body = None
    for frame in range(START + 1, END + 1):
        following = {}
        for before, inputs in frontier.items():
            grounded = before.state == 0
            moves = FIRST if frame == START + 1 else movement.GROUND if grounded else AIR
            body_possible = before.x + movement.forward_bound(before.motion[0], 1) >= MOUTH
            # On a grounded update only a Down input without a horizontal direction stays effective.
            down_masks = ()
            if frame >= FIRST_DOWN:
                down_masks = (4,) if grounded else AIR_DOWN
            ordinary_moves = moves if frame < END or body_possible else ()
            advances += len(down_masks) + len(ordinary_moves)
            assert advances <= MAX_ADVANCES, (frame, advances)
            for mask in down_masks:
                after = movement.step(before, mask)
                if not top(after):
                    continue
                if best is None or (after.x, -frame) > (best[0].x, -best[1]):
                    best = after, frame, inputs + bytes((mask,))
                if matching_tiles(after) and (earliest is None or frame < earliest[1]):
                    earliest = after, frame, inputs + bytes((mask,))
            if ordinary_moves:
                for mask in ordinary_moves:
                    after = movement.step(before, mask)
                    if earliest_body is None and body_possible and matching_tiles(after):
                        earliest_body = inputs + bytes((mask,))
                    if frame == END:
                        continue
                    # E155 grants ordinary acceleration or an extra one-pixel correction on every update.
                    if after.x + movement.forward_bound(after.motion[0], END - frame) < COMPARATOR:
                        continue
                    if after not in following:
                        assert len(following) < MAX_LIVE, (frame, len(following))
                        following[after] = inputs + bytes((mask,))
        frontier = following
        history.append(dict(frame=frame, states=len(frontier), advances=advances))
    return dict(advances=advances, peak_states=max(row["states"] for row in history), layers=history,
                best=trajectory(root, best[2]) if best else None,
                earliest_mouth=trajectory(root, earliest[2]) if earliest else None,
                earliest_body=trajectory(root, earliest_body) if earliest_body else None)


def report():
    roots, checked = calibration()
    result = {name: search(root) for name, root in roots.items()}
    reverse = result["reverse"]["best"]
    assert reverse is not None and reverse["x"] * 16 >= COMPARATOR, "Known reverse comparator disappeared"
    return dict(model_sha256=digest((MODEL / "screen.py").read_bytes()),
                geometry_sha256=digest((movement.GEOMETRY / "columns.csv").read_bytes()), calibration=checked,
                comparison_x=COMPARATOR / 16, bound_per_root=dict(states=MAX_LIVE, advances=MAX_ADVANCES),
                searches=result, original_start_replays=confirm(roots, result))


def confirm(roots, searches):
    reports = {}
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    for name, result in searches.items():
        folder = LOCAL / f"fceux-{name}-001"
        path, record = folder / "trace.csv", folder / "validation.json"
        if not record.exists():
            continue
        witness = result["earliest_mouth"] or result["earliest_body"] or result["best"]
        assert witness is not None
        validation = json.loads(record.read_text())
        trace_hash = digest(path.read_bytes())
        movie_hash = digest((LOCAL / f"{name}-witness.fm2").read_bytes())
        assert validation["status"] == "complete" and validation["trace_sha256"] == trace_hash
        assert validation["hashes"]["movie"] == movie_hash
        assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert validation["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in movement.rows(path)}
        assert digest(frames[START]) == PINS[name]
        pose = roots[name]
        for frame, buttons in enumerate(witness["inputs"], START + 1):
            ram = frames[frame]
            assert button_text(ram[0x6FC]) == buttons
            pose = movement.step(pose, ram[0x6FC])
            assert pose == movement.observed(ram), (name, frame, pose)
        latch = next((frame for frame, ram in frames.items() if ram[0xE] == 3), None)
        deadline = frames[witness["frame"]]
        reports[name] = dict(movie_sha256=movie_hash, trace_sha256=trace_hash,
                             matching_model_updates=len(witness["inputs"]),
                             effective_down=bool(deadline[0x0B] & 4), actual_latch=latch,
                             replayed_through=max(frames), endpoint=state_fields(pose))
    return reports


def export(evidence):
    witnesses = []
    for name, result in evidence["searches"].items():
        witness = result["earliest_mouth"] or result["earliest_body"] or result["best"]
        if witness and (witness["mouth_tiles"] or witness["x"] * 16 > COMPARATOR):
            witnesses.append((name, witness))
    LOCAL.mkdir(parents=True, exist_ok=True)
    for name, witness in witnesses:
        parent = SOURCE / "candidates" / f"{name}-footing.fm2"
        raw, lines, indexes, _ = read_movie(parent)
        assert digest(raw) == evidence["calibration"][name]["movie_sha256"]
        edit = dict(edits=[dict(frame=frame, length=1, buttons=buttons)
                           for frame, buttons in enumerate(witness["inputs"], START + 1)])
        data = edited_movie(lines, indexes, edit)
        first, last = indexes[START], indexes[witness["frame"] - 1] + 1
        changed = data.splitlines(keepends=True)
        assert changed[:first] == lines[:first] and changed[last:] == lines[last:]
        for new, old in zip(changed[first:last], lines[first:last], strict=True):
            new, old = new.split(b"|"), old.split(b"|")
            assert new[:2] == old[:2] and new[3:] == old[3:]
        path = LOCAL / f"{name}-witness.fm2"
        if path.exists():
            assert path.read_bytes() == data
        else:
            path.write_bytes(data)
        print(f"{path} {digest(data)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "report", "export"))
    args = parser.parse_args()
    if args.stage == "check":
        _, checked = calibration()
        print(json.dumps(checked, indent=2))
    elif args.stage == "report":
        print(json.dumps(report(), indent=2))
    else:
        export(json.loads((HERE / "evidence.json").read_text()))


if __name__ == "__main__":
    main()
