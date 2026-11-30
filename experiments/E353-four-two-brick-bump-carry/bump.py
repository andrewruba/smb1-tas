#!/usr/bin/env python3
"""Replay the first mutable head contacts excluded by the shelf model."""

import argparse
from concurrent.futures import ProcessPoolExecutor
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E349-four-two-open-shelf-carry"))
import continuous as model

HERE = Path(__file__).resolve().parent
OUT = ROOT / "local/experiments/E353"
BRANCH, END = model.BRANCH, model.END
shelf, carry = model.shelf, model.shelf.carry


def optimistic_hit(previous, pad, frame, tiles):
    grounded = previous.state == 0
    launches = grounded and bool(pad & 128) and not previous.previous_a
    motion = shelf.steer(previous.motion, pad & 127, grounded, launches, previous.sides)
    frozen = shelf.move(tiles, previous, pad)
    x_at_probe = (previous.x + motion[0]) // 16
    tile = (x_at_probe + 8) & ~15, (frozen.y + 18) & ~15
    granted = frozen._replace(x=frozen.x + 16, motion=(max(frozen.motion[0], motion[0]), *frozen.motion[1:]), timer=16)
    steps_left = END - frame
    pace = granted.x + model.maximum_motion(granted.motion[0], steps_left)
    gap = (granted.x + model.maximum_motion(granted.motion[0], min(15, steps_left))) // 16 - granted.camera
    if pace < shelf.TARGET or not model.camera_possible(granted, steps_left):
        return None
    return dict(frame=frame, tile=tile, projected_pace=pace / 16, projected_gap=gap,
                position=model.position_summary(frame, frozen))


def collect(label, state, terrain):
    active = {state: b""}
    moves = excluded = qualified = 0
    winners = {}
    status = None
    for frame in range(BRANCH + 1, END + 1):
        following = {}
        for old, history in active.items():
            for pad in model.options(old.state == 0):
                if moves >= model.ADVANCES:
                    status = "advance limit"
                    break
                moves += 1
                try:
                    new = model.move(terrain, old, pad)
                except model.TerrainChange:
                    excluded += 1
                    hit = optimistic_hit(old, pad, frame, terrain)
                    if hit is not None:
                        qualified += 1
                        hit["root"] = label
                        hit["pads"] = list(history + bytes((pad,)))
                        group = frame, hit["tile"], hit["position"]["y"]
                        rank = hit["projected_gap"], hit["projected_pace"]
                        if group not in winners or rank > winners[group][0]:
                            winners[group] = rank, hit
                    continue
                except KeyError:
                    continue
                remaining = END - frame
                if new.x + model.maximum_motion(new.motion[0], remaining) < shelf.TARGET:
                    continue
                if not model.camera_possible(new, remaining):
                    continue
                following.setdefault(new, history + bytes((pad,)))
                if len(following) > model.WIDTH:
                    status = "layer limit"
                    break
            if status:
                break
        if not following or status:
            break
        active = following
    ranked = [hit for _, hit in sorted(winners.values(), key=lambda item: item[0], reverse=True)]
    return dict(root=label, moves=moves, detected=excluded, granted=qualified, last_frame=frame,
                status=status, distinct=len(ranked), leaders=ranked[:12])


def schedules(selections, original):
    for index, hit in enumerate(selections):
        frame = hit["frame"]
        prefix = tuple(shelf.pad_text(raw) for raw in hit["pads"])
        assert len(prefix) == frame - BRANCH
        yield f"hit-{index:02}-original", prefix + tuple(original[f] for f in range(frame + 1, END + 1))
        yield f"hit-{index:02}-run", prefix + (carry.RIGHT,) * (END - frame)
        early = (carry.RIGHT, carry.BRAKE, "R.....BA")
        if frame + len(early) <= END:
            yield f"hit-{index:02}-relative", prefix + early + (carry.RIGHT,) * (END - frame - len(early))
        for coast, delay, held in product(range(4), range(1, 4), (1, 2, 4)):
            launch = frame + coast + delay
            if launch + held - 1 > END:
                continue
            edits = () if coast == 0 else [(frame + 1, frame + coast, carry.NEUTRAL)]
            masks = carry.route(frame, END, [(launch, held)], edits)
            yield f"hit-{index:02}-c{coast}-d{delay}-h{held}", prefix + masks


def native(roots, screen, play):
    carry.OUT = OUT
    selected = screen["selected"]
    receipts, cases = [], []
    for root, (movie, _, _) in roots.items():
        hits = [hit for hit in selected if hit["root"] == root]
        if not hits:
            continue
        _, lines, indices, _ = carry.fm2.read_movie(movie)
        original = {f: lines[indices[f - 1]].split(b"|")[2].decode("ascii").replace(" ", ".")
                    for f in range(BRANCH + 1, END + 1)}
        plan = list(schedules(hits, original))
        job = carry.job_for(movie, BRANCH, END, plan, ((BRANCH, END),))
        data, receipt = carry.batch(root, movie, job, play)
        assert shelf.observed(data["baseline"][BRANCH]) == roots[root][1]
        receipts.append({key: value for key, value in receipt.items() if key != "candidates"})
        for index, hit in enumerate(hits):
            chosen_frame = hit["frame"]
            identities = [key for key in data if key.startswith(f"hit-{index:02}-")]
            if not identities:
                continue
            first = data[identities[0]][chosen_frame]
            assert all(data[key][chosen_frame] == first for key in identities)
            tile = tuple(hit["tile"])
            exact_tile = shelf.terrain(first).get(tile)
            bumped = first[0x784] == 16 and exact_tile == 0x23
            reachable = [
                (key, carry.pose(END, data[key][END])) for key in identities
                if carry.live(data[key][END])
            ]
            reachable.sort(key=lambda pair: (-pair[1]["separation"], -pair[1]["x"]))
            eligible = [key for key, pose in reachable
                        if pose["separation"] >= shelf.SEPARATION and pose["speed"] == 40
                        and round(16 * pose["x"]) >= shelf.TARGET]
            first_case = carry.keep_movie(
                receipt, identities[0], dict(frame=chosen_frame, tile=tile,
                                             bumped=bumped, metatile=exact_tile,
                                             bounce_timer=first[0x784], pose=carry.pose(chosen_frame, first)))
            cases.append(dict(first_case, continuations=len(identities), live=len(reachable),
                              best=reachable[0][1] if reachable else None,
                              fastest=max((pose for _, pose in reachable), key=lambda pose: pose["x"], default=None),
                              eligible=[carry.keep_movie(receipt, key, dict(endpoint=carry.pose(END, data[key][END])))
                                        for key in eligible]))
    assert sum(row["trials"] for row in receipts) <= 480
    assert sum(row["advances"] for row in receipts) <= 65_000
    return dict(receipts=receipts, cases=cases)


def pin(results, play):
    observations = [case for case in results["cases"] if case["bumped"]]
    if not observations:
        return None
    lead = min(observations, key=lambda case: (case["frame"], -case["pose"]["x"]))
    original = ROOT / lead["path"]
    name = original.stem
    target = HERE / "candidates" / "early-brick-bump.fm2"
    traces = OUT / "pinned-bump"
    if play and not traces.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(original, target)
        subprocess.run([sys.executable, "-B", str(shelf.VERIFY), "--movie", str(target),
                        "--out", str(traces), "--start", str(BRANCH), "--end", str(END)],
                       cwd=ROOT, check=True, stdout=sys.stderr)
    samples, trace = carry.pin_samples(target, traces)
    native_samples = {frame: raw for label, frame, raw in carry.observed(original.parent.parent) if label == name}
    assert samples == native_samples
    return dict(frame=lead["frame"], tile=lead["tile"], movie_sha256=carry.digest(target),
                path=str(target.relative_to(HERE)), samples=len(samples), trace_sha256=trace)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "native", "pin", "report"))
    args = parser.parse_args()
    roots, controls = model.controls()
    if args.stage == "screen":
        with ProcessPoolExecutor(max_workers=2) as pool:
            jobs = [pool.submit(collect, label, state, terrain) for label, (_, state, terrain) in roots.items()]
            complete = [job.result() for job in jobs]
        leaders = sorted((hit for result in complete for hit in result["leaders"]),
                         key=lambda hit: (-hit["projected_gap"], -hit["projected_pace"]))
        print(json.dumps(dict(controls=controls, roots=complete, selected=leaders[:12]), indent=2))
        return
    measured = native(roots, carry.load(OUT / "screen.json"), args.stage == "native")
    if args.stage == "native":
        print(json.dumps(measured, indent=2))
        return
    proof = pin(measured, args.stage == "pin")
    summary = carry.load(OUT / "screen.json")
    for key in summary["roots"]:
        key.pop("leaders")
    print(json.dumps(dict(screen=summary, native=measured, pinned=proof), indent=2))


if __name__ == "__main__":
    main()
