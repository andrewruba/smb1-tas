#!/usr/bin/env python3
"""Check the four-tap 4-2 staircase and the earlier roof turns it opens."""

import argparse
import csv
import importlib.util
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = ROOT / "experiments"
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E310"
sys.path[:0] = [str(ROOT / "scripts"), str(EXPERIMENTS / "E131-four-two-interleaved-roof-turn"),
                str(EXPERIMENTS / "E206-four-two-intermediate-roof-phase")]
import screen as roof  # noqa: E402
from falls import signature  # noqa: E402
from try_inputs_v2 import h, validate_config  # noqa: E402

SPEC = importlib.util.spec_from_file_location("stair_wall", EXPERIMENTS / "E155-eight-four-wall-contact-model/screen.py")
wall = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(wall)

R, L, A = 65, 66, 128
BRANCH, ROOF, LOCK, PILOT_END, FOLLOW_END = 7465, 7546, 7596, 7600, 7665
TAPS = (7466, 7513, 7525, 7537)
STAIRS = {7510: (667.0625, 128), 7522: (697.0625, 96), 7534: (727.0625, 64), ROOF: (757.0625, 32)}
AREA = {key: value for key, value in roof.AREA.items() if key != "0x06d6"}
PILOT = OUT / "pilot-001"
PILOT_MOVIE = PILOT / "candidates/four-taps.fm2"
RETAINED = HERE / "candidates"
KNOWN_SIGNATURES = {signature(fraction) for fraction in (0, 48, 112, 136, 144, 192, 200, 216, 240, 248)}


def read_json(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def setup_terrain():
    folder = LOCAL / "E025/fresh-r000-001"
    path = folder / "columns.csv"
    receipt = read_json(folder / "validation.json")
    assert receipt["status"] == "complete" and receipt["output_sha256"][path.name] == roof.digest(path)
    columns = {int(r["world_column"]): bytes.fromhex(r["tiles_hex"]) for r in rows(path) if r["visit"] == "10"}
    assert (columns[47][2], columns[48][2], columns[49][2]) == (0, 0x61, 0x61)

    def solid(x, y):
        tiles = columns.get(x // 16)
        return tiles is not None and 32 <= y < 240 and tiles[(y - 32) // 16] not in (0, 0xC2, 0x5F)

    wall.solid = solid
    return roof.digest(path)


def pose(ram):
    result = wall.observed(ram)
    return result._replace(y=result.y + 256 * (ram[0xB5] - 1))


def trace(path, first, last, episode=None):
    samples = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(path)
               if first <= int(r["frame"]) <= last and (episode is None or r["episode_id"] == episode)}
    assert list(samples) == list(range(first, last + 1)), (path, episode, first, last)
    return samples


def pinned(folder, movie, first, last):
    path = folder / "trace.csv"
    receipt = read_json(folder / "validation.json")
    runtime = read_json(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == roof.digest(path)
    expected = dict(movie=roof.digest(movie), emulator=runtime["fceux"]["binary_sha256"],
                    rom=runtime["baseline"]["rom_file_sha256"])
    assert all(receipt["hashes"][key] == value for key, value in expected.items())
    return trace(path, first, last), receipt["trace_sha256"]


def parent():
    assert roof.digest(roof.MOVIE) == roof.MOVIE_SHA
    samples, pin = pinned(roof.CONTROL, roof.MOVIE, 7420, PILOT_END)
    for f in range(7421, LOCK + 1):
        assert wall.step(pose(samples[f - 1]), samples[f][0x6FC]) == pose(samples[f]), f
    root = pose(samples[BRANCH])
    assert (root.x / 16, root.y, root.state, root.motion) == (554.5625, 32, 0, (40, 88, 40, 1, 1, True, 10))
    assert (pose(samples[7560]).y, pose(samples[7560]).state, samples[LOCK][0x6D6]) == (32, 0, 6)
    return samples, pin


def movie_pads(movie):
    return tuple(line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|"))


def edited_trial(identifier, pads, original):
    edits = []
    changes = [(frame, roof.mask(raw)) for frame, raw in sorted(pads.items()) if roof.mask(raw) != original[frame - 1]]
    for _, items in groupby(enumerate(changes), key=lambda entry: (entry[1][0] - entry[0], entry[1][1])):
        chunk = [value for _, value in items]
        edits.append(dict(frame=chunk[0][0], length=len(chunk), buttons=chunk[0][1]))
    return dict(id=identifier, edits=edits)


def run_native(label, movie, first, last, candidates, budget):
    folder = OUT / f"{label}-001"
    config = dict(schema_version=2, branch_frame=first, end_frame=last, trials=candidates,
                  milestones=[dict(id="warp-at-horizon", kind="diagnostic", start_frame=last, end_frame=last,
                                   when={**AREA, "0x06d6": 6})] if last < 7710 else [], references={}, continuations=[],
                  trace_windows=[dict(start_frame=first, end_frame=last)],
                  limits=dict(max_episodes=len(candidates) + 1, max_emulated_frames=budget))
    validate_config(config, h.read_movie(movie)[3])
    file = OUT / f"{label}.json"
    if not folder.exists():
        OUT.mkdir(parents=True, exist_ok=True)
        with file.open("x") as stream:
            json.dump(config, stream, indent=2)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                        "--config", str(file), "--out", str(folder), "--timeout", "180"], cwd=ROOT,
                       check=True, stdout=sys.stderr)
    run = read_json(folder / "run.json")
    assert run["status"] == "complete" and run["config"] == config and run["counters"]["control_replays"] == 1
    path = folder / "trace.csv"
    assert run["outputs_sha256"][path.name] == roof.digest(path)
    return {case["id"]: trace(path, first, last, case["id"]) for case in candidates}


def pilot():
    base, _ = parent()
    motor = {f: R | (A if f in TAPS else 0) for f in range(BRANCH + 1, 7561)}
    trials = [edited_trial("four-taps", motor, movie_pads(roof.MOVIE))]
    samples = run_native("pilot", roof.MOVIE, BRANCH, PILOT_END, trials, 8_000)["four-taps"]
    assert samples[BRANCH] == base[BRANCH]
    assert all(samples[f][0x6FC] == raw for f, raw in motor.items())
    for f, (x, y) in STAIRS.items():
        p = pose(samples[f])
        assert (p.x / 16, p.y, p.state, p.motion[0]) == (x, y, 0, 40), (f, p)
    assert not samples[LOCK - 1][0x6D6] and samples[LOCK][0x6D6] == 6
    assert samples[LOCK][0x71A] * 256 + samples[LOCK][0x71C] == 770
    assert all(pose(samples[f]).x == pose(base[f]).x for f in range(BRANCH, PILOT_END + 1))
    return samples


def pinned_pilot(samples):
    observed, pin = pinned(OUT / "fceux-pilot-001", PILOT_MOVIE, BRANCH, PILOT_END)
    assert observed == samples
    return pin


def schedule(launch, hold, prepare=R, brake=FOLLOW_END + 1):
    return {f: (prepare if f == launch - 1 else R if f < brake else L) | (A if launch <= f < launch + hold else 0)
            for f in range(ROOF + 1, FOLLOW_END + 1)}


def hops(root, controls, stop=FOLLOW_END):
    current = root
    for frame in range(ROOF + 1, stop + 1):
        current = wall.step(current, controls[frame])
        yield frame, current


def pose_summary(f, p):
    return dict(frame=f, x=p.x / 16, y=p.y, raw_speed=p.motion[0], state=p.state, fraction=p.fraction)


def early_relands(root):
    fractions = set()
    cases = 0
    for launch, hold in product(range(7547, 7560), range(1, 33)):
        cases += 1
        for _, current in hops(root, schedule(launch, hold), stop=7620):
            pass
        if (current.y, current.state) == (32, 0):
            fractions.add(current.fraction)
    # This checks the total fraction space. The planned conditional dry
    # fall comparison has no distinct collision profile to continue.
    assert {signature(fraction) for fraction in range(256)} == KNOWN_SIGNATURES
    return dict(histories=cases, grounded_fractions=sorted(fractions), new_signatures=0, total_signatures=2,
                advances=cases * (7620 - ROOF))


def offer(ranking, kind, frame, current, controls):
    bound = roof.optimistic_x(frame, current.x, current.motion[0])
    result = pose_summary(frame, current) | {"optimistic_x_on_7710": bound / 16, "kind": kind}
    if kind == "near-roof":
        order = frame, -current.x, -current.motion[0]
    else:
        order = bound, frame, current.x
    ranking.setdefault((frame, current), (order, controls, result))


def aerial_turns(root):
    support, near_roof, clearance = {}, {}, {}
    histories = 0
    for launch, hold, prepare, brake in product(range(7568, 7586), range(17, 34), (R, L), range(7614, 7632)):
        histories += 1
        controls = (launch, hold, prepare, brake)
        first_support = first_clearance = None
        for f, current in hops(root, schedule(*controls)):
            if f <= launch:
                continue
            if f >= 7620 and current.y == 32 and current.state == 0 and 954 * 16 <= current.x < 957 * 16:
                offer(near_roof, "near-roof", f, current, controls)
            if first_clearance is None and current.x >= 928 * 16 and 56 <= current.y <= 63 and current.motion[0] < 0:
                first_clearance = (f, current)
                offer(clearance, "clearance", f, current, controls)
            if first_support is None and current.y == 128 and current.state == 0 and 916 * 16 <= current.x < 957 * 16:
                first_support = (f, current)
                offer(support, "right-pipe", f, current, controls)
    assert histories == 11_016
    selected = {}
    rank = lambda group: sorted(group.values(), key=lambda item: (item[0], item[1]))
    for group in (support, near_roof, clearance):
        for _, controls, result in rank(group)[:4]:
            selected.setdefault(controls, result)
    data = dict(histories=histories, advances=histories * (FOLLOW_END - ROOF),
                distinct_right_pipe=len(support), distinct_near_lip_groundings=len(near_roof),
                distinct_clearances=len(clearance))
    assert all(group for group in (support, near_roof, clearance))
    data.update(best_support=rank(support)[0][2], earliest_near_lip=rank(near_roof)[0][2],
                best_clearance=rank(clearance)[0][2])
    return data, selected


def follow(samples):
    pinned_pilot(samples)
    root = pose(samples[ROOF])
    early = early_relands(root)
    aerial, leaders = aerial_turns(root)
    assert early["advances"] + aerial["advances"] <= 1_400_000 and len(leaders) <= 12
    original = movie_pads(PILOT_MOVIE)
    cases = []
    for (launch, hold, prepare, brake), result in leaders.items():
        identifier = f"j{launch}-h{hold}-p{prepare & 3}-b{brake}"
        result.update(id=identifier, controls=[launch, hold, prepare, brake])
        cases.append(edited_trial(identifier, schedule(launch, hold, prepare, brake), original))
    actual = run_native("follow", PILOT_MOVIE, ROOF, FOLLOW_END, cases, 9_600)
    for result in leaders.values():
        frames = actual[result["id"]]
        assert frames[ROOF] == samples[ROOF] and frames[LOCK][0x6D6] == 6
        for f, p in hops(root, schedule(*result["controls"])):
            assert p == pose(frames[f]), (result["id"], f, p, pose(frames[f]))
    return dict(early_relands=early, aerial_turns=aerial, leaders=list(leaders.values()),
                matched_native_updates=len(leaders) * (FOLLOW_END - ROOF)), actual


def first_support(frames, after, height):
    return next(pose_summary(f, pose(frames[f])) for f in range(after + 1, FOLLOW_END + 1)
                if (pose(frames[f]).y, frames[f][0x1D], frames[f - 1][0x1D]) == (height, 0, 1))


def report(terrain):
    samples = pilot()
    summary, native = follow(samples)
    _, original = parent()
    pilot_pin = pinned_pilot(samples)
    assert roof.digest(RETAINED / "early-main-roof.fm2") == roof.digest(PILOT_MOVIE)
    pin_results = {}
    for kind, marker in (("support", "best_support"), ("near-lip", "earliest_near_lip")):
        chosen = summary["aerial_turns"][marker]
        identifier = chosen["id"]
        movie = OUT / "follow-001/candidates" / f"{identifier}.fm2"
        assert roof.digest(RETAINED / f"{kind}.fm2") == roof.digest(movie)
        after = chosen["controls"][0]
        observed, pin = pinned(OUT / f"fceux-{kind}-001", movie, ROOF, FOLLOW_END)
        assert observed == native[identifier]
        ground = first_support(observed, after, 128 if kind == "support" else 32)
        pin_results[kind] = dict(movie_sha256=roof.digest(movie), trace_sha256=pin, matched_full_ram_updates=len(observed),
                                 first_support=ground, outcome=chosen)

    limit = roof.MOUTH / 16
    support = summary["aerial_turns"]["best_support"]
    assert support["optimistic_x_on_7710"] > limit
    clearance = summary["aerial_turns"]["best_clearance"]
    after_clearance = first_support(native[clearance["id"]], clearance["frame"], 128)
    after_clearance["optimistic_x_on_7710"] = roof.optimistic_x(
        after_clearance["frame"], round(16 * after_clearance["x"]), after_clearance["raw_speed"]) / 16
    assert after_clearance["optimistic_x_on_7710"] > limit
    return dict(parent_movie_sha256=roof.MOVIE_SHA, parent_trace_sha256=original, terrain_sha256=terrain,
                checked_parent_updates=176, pilot_movie_sha256=roof.digest(PILOT_MOVIE),
                pilot_trace_sha256=pilot_pin, pilot_full_ram_updates=len(samples),
                pilot_contacts=[pose_summary(f, pose(samples[f])) for f in (*STAIRS, LOCK)],
                later=summary, verified_follow_ups=pin_results, best_clearance_landing=after_clearance,
                eligible_right_pipe_return=False, earlier_world_eight_x_limit=limit)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("pilot", "follow", "report"))
    args = parser.parse_args()
    terrain = setup_terrain()
    if args.action == "pilot":
        samples = pilot()
        for frame in (*STAIRS, LOCK):
            point = pose(samples[frame])
            print(frame, point.x / 16, point.y, point.motion[0], point.fraction)
    elif args.action == "follow":
        print(json.dumps(follow(pilot())[0], indent=2))
    else:
        print(json.dumps(report(terrain), indent=2))


if __name__ == "__main__":
    main()
