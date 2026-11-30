#!/usr/bin/env python3
"""Compare reachable controller inputs for Mario's frame-6943 brick hold."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from time import monotonic


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E448"
sys.path.insert(0, str(HERE.parent / "E444-four-two-later-strip-force-carry"))
from carry_later import UnionComparison, coast, exact, phases


LAUNCH, STOP, CAMERA = 6927, 6943, 745
START, END = exact.START, exact.END
CHECKS, SECONDS = 16_000_000, 150
STOCK = 72
SPREAD = (4, 36, 68, 100, 132, 164, 196, 228)


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    with path.open("x") as stream:
        json.dump(value, stream, indent=2, sort_keys=True)
        stream.write("\n")


def ranking(row):
    return row["held_offset"], row["bridge_x_upper"], row["raw"]


def scan():
    controls, _ = exact.deep.verified_controls()
    sys.path.insert(0, str(HERE.parent / "E423-four-two-late-first-deep-strip-reset"))
    import late

    previous, tiles = late.controls()
    matches = [row for row in load(Path(late.__file__).with_name("evidence.json"))["screen"]["qualifying"]
               if (row["launch"], row["first_frame"], row["camera"]) == (LAUNCH, STOP, CAMERA)]
    assert len(matches) == 1 and matches[0]["a_hold"] == [11]
    source_proof = exact.exact_control(tiles)
    alternate_forces = tuple(force for force in range(0, 256, 4) if force != STOCK)
    base_pose, base_camera, sources = phases.starting_poses(alternate_forces)
    roots = {STOCK: (base_pose, base_camera)} | {force: (pose, base_camera) for force, (pose, _, _) in sources.items()}
    remaining = tuple(force for force in alternate_forces if force not in SPREAD)
    planned = [(STOCK,), SPREAD] + [remaining[i:i + 8] for i in range(0, len(remaining), 8)]
    exact.FIRST_CAMERAS = (CAMERA,)
    deadline = monotonic() + SECONDS
    checks_left = CHECKS
    seen, results, best = set(), [], {}

    while planned and checks_left > 0 and deadline > monotonic():
        cohort = planned.pop(0)
        branch = UnionComparison(tiles, checks_left, deadline - monotonic())
        row = dict(forces=cohort)
        try:
            prepared = branch.opening(LAUNCH, {force: roots[force] for force in cohort})
            fresh = {key: path for key, path in prepared.items() if key not in seen}
            carry = branch.carry(LAUNCH, fresh, branch.backward_bound())
            row.update(contacts=len(prepared), new_contacts=len(fresh), terminal_count=carry["terminal_counts"].get(CAMERA, 0))
            candidates = carry["qualifiers"] or carry["leaders"]
            if CAMERA in candidates:
                leader = candidates[CAMERA]
                leader["force_origin"] = leader["masks"].pop(0)
                row["leader"] = leader
                group = "stock" if cohort == (STOCK,) else "alternate"
                if group not in best or ranking(leader) > ranking(best[group]):
                    best[group] = leader
            seen.update(fresh)
        except exact.deep.LimitReached as error:
            row["interruption"] = str(error)
            if "layer cap" in str(error) and len(cohort) > 1:
                middle = len(cohort) // 2
                planned[:0] = [cohort[:middle], cohort[middle:]]
        row.update(checks=dict(branch.moves), peak_layer=branch.peak)
        checks_left -= branch.moves.total()
        results.append(row)
    completed = sorted({force for row in results if "interruption" not in row for force in row["forces"]})
    return dict(verified_source=source_proof, e423_geometry=matches[0], controls=controls["thin_strip"],
                checked_terrain_cells=previous["tile_cells"], cohorts=results, completed_forces=completed,
                uncompleted_forces=sorted(set(roots) - set(completed)), controller_backed_roots=len(roots),
                distinct_contact_states=len(seen), leaders=best,
                prefixes={force: {"coasts": n, "movie_sha256": digest} for force, (_, n, digest) in sources.items()})


def plans(model, tail=False):
    original = coast.input_rows(coast.PARENT)
    trials = {}
    for label, best in model["leaders"].items():
        if best["held_offset"] < 131:
            continue
        force = best["force_origin"]
        count = 0 if force == STOCK else model["prefixes"][str(force)]["coasts"]
        omitted = coast.CAP_UPDATES[len(coast.CAP_UPDATES) - count:]
        edits = {frame: "." + original[frame - 1][2][1:] for frame in omitted}
        edits.update((frame, phases.mask_text(mask)) for frame, mask in enumerate(best["masks"], START + 1))
        assert max(edits) == best["frame"]
        run = {frame: "R.....B." for frame in range(best["frame"] + 1, END + 1)}
        if tail:
            assert best["frame"] == 6966
            for turn, turn_mask, hold in product(range(6968, 6972), (".L......", ".L....B."), (1, 4, 6)):
                launch = {frame: "R.....BA" for frame in range(turn + 1, turn + 1 + hold)}
                prep = "b" if turn_mask[-2] == "B" else "no-b"
                name = f"{label}-{turn}-{prep}-a{hold}"
                trials[name] = edits | run | {turn: turn_mask} | launch
            continue
        trials[label] = edits | run
        if best["bridge_x_upper"] >= 911.625:
            for delay in (6, 7):
                jump = best["frame"] + delay
                trials[f"{label}-jump-{delay}"] = edits | run | {
                    frame: "R.....BA" for frame in range(jump, min(jump + 6, END + 1))}
    assert len(trials) <= (48 if tail else 6)
    return trials


def replay(model, tail):
    edits = plans(model, tail)
    if not edits:
        return
    config = coast.configuration(edits)
    assert not tail or config["limits"]["max_emulated_frames"] <= 15_000
    label = "native-tail" if tail else "native"
    path = OUT / f"{label}.json"
    save(path, config)
    subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(coast.PARENT),
                    "--config", str(path), "--out", str(OUT / label)], cwd=ROOT, check=True)


def pin_rows(label, movie):
    for suffix in ("", "-retry"):
        archive = f"E448/pin-{label}{suffix}"
        receipt = ROOT / "local/experiments" / archive / "validation.json"
        if receipt.exists() and load(receipt)["status"] == "complete":
            return exact.pinned(archive, movie), load(receipt)["trace_sha256"]
    return None, None


def native_report(model, name, tail):
    edits = plans(model, tail)
    if not edits:
        return None
    folder = OUT / name
    run = load(folder / "run.json")
    trace = folder / "trace.csv"
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["counters"]["episodes"] == len(edits) + 1
    assert run["outputs_sha256"][trace.name] == coast.digest(trace)
    assert run["hashes_sha256"]["movie"] == coast.digest(coast.PARENT)
    assert run["hashes_sha256"]["config"] == coast.digest(OUT / f"{name}.json")
    baseline, films = exact.pinned("E130/fceux-earlier-thin-strip-001", coast.PARENT), {}
    selected = {label: model["leaders"][label.split("-")[0]] for label in edits}
    dates = {START, STOP, END} | {best["frame"] for best in selected.values()}
    observations = {label: {} for label in edits}
    matches, stops = 0, {}
    for label, frame, ram in coast.rows(trace):
        if label == "baseline" and frame in baseline:
            assert baseline[frame] == ram, frame
            matches += 1
        if label not in edits:
            continue
        if frame in dates:
            observations[label][frame] = coast.pose(frame, ram)
        if frame >= 6922 and ram[0x785] == 16 and label not in stops:
            stops[label] = coast.pose(frame, ram)
    assert matches == 46
    parent_inputs = coast.input_rows(coast.PARENT)
    for label, best in selected.items():
        movie = folder / "candidates" / f"{label}.fm2"
        assert coast.digest(movie) == run["candidate_sha256"][movie.name]
        for frame, (changed, parent) in enumerate(zip(coast.input_rows(movie), parent_inputs, strict=True), 1):
            assert changed[:2] == parent[:2] and changed[3:] == parent[3:]
            assert changed[2] == edits[label].get(frame, parent[2]), frame
        held, bridge = observations[label][best["frame"]], observations[label][END]
        stop = stops[label]
        assert (stop["frame"], stop["y"], stop["camera"], stop["speed"], stop["collision"]) == (STOP, 118, CAMERA, 0, 254)
        assert observations[label][START]["force"] == best["force_origin"]
        assert (held["x"], held["camera"], held["speed"], held["side_timer"]) == (best["x"], CAMERA, best["raw"], 1)
        films[label] = dict(movie_sha256=coast.digest(movie), first_stop=stop, held=held, bridge=bridge,
                            bridge_qualifies=bridge["x"] >= 911.625 and bridge["speed"] == 40 and bridge["separation"] >= 132)
        pinned, pinned_sha = pin_rows(label, movie)
        if pinned:
            samples = {f: data for name, f, data in coast.rows(trace) if name == label and STOP <= f <= END}
            assert len(samples) == END - STOP + 1 and all(pinned[f] == data for f, data in samples.items())
            retained = HERE / "candidates" / f"{label}.fm2"
            if retained.exists():
                assert coast.digest(retained) == films[label]["movie_sha256"]
            films[label]["pinned"] = dict(trace_sha256=pinned_sha, verified_native_rows=len(samples))
    result = dict(counters=run["counters"], matched_control_samples=matches, movies=films,
                  trace_sha256=coast.digest(trace))
    if tail:
        leader = max(films, key=lambda label: (films[label]["bridge"]["x"], films[label]["bridge"]["speed"]))
        result.update(best=leader, movies={label: film for label, film in films.items()
                                            if label == leader or "pinned" in film})
    return result


def paired_gain(leader):
    base_label = leader.split("-")[0]
    stock_movie = OUT / "native/candidates" / f"{base_label}.fm2"
    changed_movie = OUT / "native-tail/candidates" / f"{leader}.fm2"
    before, before_hash = pin_rows(base_label, stock_movie)
    after, after_hash = pin_rows(leader, changed_movie)
    if not before or not after:
        return None
    assert set(before) == set(after) == set(range(START, END + 1))
    deltas = {f: coast.world_x(after[f]) - coast.world_x(before[f]) for f in before}
    edits = [f for f, (a, b) in enumerate(zip(coast.input_rows(stock_movie), coast.input_rows(changed_movie),
                                               strict=True), 1) if a != b]
    assert all(before[f] == after[f] for f in before if f < edits[0])
    assert deltas[END] > 0
    return dict(stock_trace_sha256=before_hash, changed_trace_sha256=after_hash,
                changed_rows=edits, first_positive=next(f for f in deltas if deltas[f] > 0),
                bridge_sixteenths=deltas[END], cap_frame=next(f for f in after if f > edits[0] and after[f][0x57] == 40),
                stock_bridge=coast.pose(END, before[END]), changed_bridge=coast.pose(END, after[END]))


def report(model):
    summary = {key: value for key, value in model.items() if key not in ("prefixes", "exact_checks")}
    counted = sum(sum(row["checks"].values()) for row in model["cohorts"])
    summary.update(transition_requests=counted, movement_cap=CHECKS)
    for key, tail in (("native", False), ("native-tail", True)):
        if (OUT / key / "run.json").is_file():
            summary[key] = native_report(model, key, tail)
    if "native-tail" in summary:
        gain = paired_gain(summary["native-tail"]["best"])
        if gain:
            summary["pinned_gain"] = gain
    return summary


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("model", "replay", "replay-tail", "report"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    model_file = OUT / "model.json"
    if args.stage == "model":
        save(model_file, scan())
    elif args.stage != "report":
        replay(load(model_file), args.stage == "replay-tail")
    else:
        print(json.dumps(report(load(model_file)), indent=2, sort_keys=True))
