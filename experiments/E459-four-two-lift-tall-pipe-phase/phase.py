#!/usr/bin/env python3
"""Compose two measured NES Mario routes and compare their source-pipe approaches."""

from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E459"
PARENT = HERE.parent / "E455-four-two-descending-source-phase/candidates/late-tall-pipe-clearance.fm2"
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
FIRST, PREP, CLEAR, LAST = 6968, 7099, 7112, 7163
COASTS = tuple(range(7089, 7099))
HOLDS = (12, 13, 14, 18, 22, 23, 24, 25, 26, 27)
MASKS = (65, 64, 66)


def module(name, relative):
    spec = spec_from_file_location(name, HERE.parent / relative)
    result = module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


contact = module("e459_source", "E450-four-two-plant-free-source-camera-hold/contact.py")
motion = module("e459_motion", "E108-eight-four-final-acceleration-bound/model.py")
carry = contact.carry
carry.OUT = OUT


def edited(source, edits):
    _, lines, indices, _ = carry.fm2.read_movie(source)
    recipe = {"edits": [dict(frame=f, length=1, buttons=mask) for f, mask in sorted(edits.items())]}
    return carry.fm2.edited_movie(lines, indices, recipe)


def pin(movie, label, first, last):
    folder = OUT / f"pin-{label}"
    for attempt in (folder, OUT / f"pin-{label}-retry"):
        receipt = attempt / "validation.json"
        if receipt.exists() and carry.load(receipt)["status"] == "complete":
            return carry.pin_samples(movie, attempt)
        if not attempt.exists():
            result = subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie),
                                     "--out", str(attempt), "--start", str(first), "--end", str(last)],
                                    cwd=ROOT, stdout=sys.stderr,
                                    env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
            if result.returncode == 0:
                return carry.pin_samples(movie, attempt)
    raise RuntimeError(f"No completed original-start FCEUX replay for {label}")


def measurement(ram):
    sample = {name: ram[addr] for name, addr in motion.FIELDS.items()}
    return motion.position(sample), motion.key_for(sample)


def move(state, button, grounded):
    x16, previous = state
    new = motion.step(previous, *motion.input_class(button, grounded, grounded))
    return (x16 + new[0], new)


def label_state(f, ram):
    return contact.point(f, ram) | dict(force=ram[0x705], state=ram[0x1D], actor=ram[0x3A5])


def controls():
    earlier = OUT / "earlier-lift.fm2"
    earlier.write_bytes(edited(PARENT, {6975: "R.....B."}))
    control, control_sha = pin(PARENT, "control", FIRST, LAST)
    changed, changed_sha = pin(earlier, "earlier-lift", FIRST, LAST)
    archive, archive_sha = carry.pin_samples(PARENT, OUT.parent / "E455/fceux-five-sixteenth-clearance")
    assert all(control[f] == ram for f, ram in archive.items())
    assert all(control[f] == changed[f] for f in range(FIRST, 6975))
    assert {i for i, (old, new) in enumerate(zip(control[PREP], changed[PREP], strict=True))
            if old != new} == {0x705}
    assert changed[PREP][0x705] == (control[PREP][0x705] + 28) % 256
    assert carry.x16(control[7109]) == 19759 and control[7109][0x785] == 0
    assert changed[7109][0x785] == 16
    for f in COASTS:
        before, after = control[f - 1], control[f]
        assert before[0x1D] != 0 and before[0x57] == after[0x57] == 40
        assert before[0x33] == before[0x45] == 1 and after[0x705] == (before[0x705] + 228) % 256
        assert after[0x6FC] & 127 == 65 and not after[0x785]
    tile = contact.recovery.audit.tile
    assert [(tile(control[f], 1248, 96), tile(control[f], 1248, 80)) for f in (7109, 7110)] == [
        (0x12, 0), (0x12, 0)]
    for trace, through in ((control, CLEAR), (changed, 7108)):
        current = measurement(trace[PREP])
        for f in range(PREP + 1, through + 1):
            current = move(current, trace[f][0x6FC], f == 7100)
            assert current == measurement(trace[f]), (f, current, measurement(trace[f]))
    dates = (6986, 7044, PREP, 7100, 7101, 7108, 7109, 7110, CLEAR, 7154, LAST)
    comparison = dict(parent_sha=carry.digest(PARENT), archive_matches=len(archive), archive_sha=archive_sha,
                      original_trace=control_sha, changed_trace=changed_sha, matching_motion_updates=21,
                      original=[label_state(f, control[f]) for f in dates],
                      changed=[label_state(f, changed[f]) for f in dates])
    return control, changed, comparison


def replay(name, start, end, schedules, windows, control):
    _, lines, indices, _ = carry.fm2.read_movie(PARENT)
    baseline = [lines[i].decode("ascii").split("|")[2].replace(" ", ".")
                for i in indices[start:end]]
    named = []
    for label, recipe in schedules.items():
        pads = baseline.copy()
        for f, mask in recipe.items():
            pads[f - start - 1] = mask
        named.append((label, tuple(pads)))
    job = carry.job_for(PARENT, start, end, named, windows)
    rows, receipt = carry.batch(name, PARENT, job, True)
    assert rows.pop("baseline") == {f: control[f] for a, b in windows for f in range(a, b + 1)}
    assert set(rows) == set(schedules)
    del receipt["candidates"]
    return rows, receipt


def roots(stock, changed):
    recipes = {}
    for lift in range(2):
        for n in range(11):
            recipe = {6975: "R.....B."} if lift else {}
            recipe.update({f: "......BA" if stock[f][0x6FC] & 128 else "......B."
                           for f in COASTS[len(COASTS) - n:]})
            recipes[f"lift-{lift}-coast-{n}"] = recipe
    rows, receipt = replay("cap-phase", FIRST, PREP, recipes, ((FIRST, FIRST), (PREP, PREP)), stock)
    unique, phases = {}, {}
    for name, frames in rows.items():
        ram = frames[PREP]
        lift, n = map(int, (name.split("-")[1], name.split("-")[3]))
        reference = changed if lift else stock
        differences = {i for i, (old, new) in enumerate(zip(reference[PREP], ram, strict=True)) if old != new}
        assert differences <= {0x705}, (name, differences)
        assert ram[0x705] == (reference[PREP][0x705] + 28 * n) % 256
        key = measurement(ram)
        assert key[0] == 19364
        if key not in unique or (lift and not unique[key].startswith("lift-1")):
            unique[key] = name
        phases[name] = ram[0x705]
    return unique, recipes, dict(receipt=receipt, force_phases=phases, distinct_states=len(unique))


def project(initial, stock):
    # The approach is flat on 7100. The fixed high-speed jump begins on
    # 7101. At the first possible tall-pipe side check 7109, Mario must
    # still occupy X1234 or earlier. On 7110 its side row is already clear.
    cap_line = lambda frame: 19364 + 40 * (frame - PREP)
    frontier = {(root, 0): (name, (), 0) for root, name in initial.items()}
    layers, advances = {}, 0
    for f in range(PREP + 1, CLEAR + 1):
        following = {}
        for (state, left), (root, path, cost) in frontier.items():
            for button in MASKS:
                advances += 1
                count = left + (button == 66)
                if count > 4:
                    continue
                new = move(state, button | (128 if f >= 7101 else 0), f == 7100)
                if cap_line(f) - new[0] > 8:
                    continue
                if f == 7109 and new[0] >= 1235 * 16:
                    continue
                key = new, count
                item = root, (*path, button), cost + (button != (stock[f][0x6FC] & 127))
                if key not in following or (item[2], item[0], item[1]) < (
                    following[key][2], following[key][0], following[key][1]
                ):
                    following[key] = item
        frontier = following
        layers[f] = len(frontier)
        assert advances <= 4_000_000 and len(frontier) <= 140_000
    distinct = {}
    for (key, _), (root, path, cost) in frontier.items():
        item = dict(x16=key[0], motion=key[1], root=root, path=path, changes=cost)
        if key not in distinct or cost < distinct[key]["changes"]:
            distinct[key] = item
    ranked = sorted(distinct.values(), key=lambda item: (-item["x16"], -item["motion"][0],
                                                         item["changes"], item["root"], item["path"]))
    return ranked, dict(advances=advances, layers=layers, distinct=len(ranked),
                        terminal_losses=Counter(cap_line(CLEAR) - item["x16"] for item in ranked))


def route(projection, phases, hold):
    symbols = {65: "R.....B.", 64: "......B.", 66: ".L....B."}
    recipe = phases[projection["root"]].copy()
    for f, raw in enumerate(projection["path"], PREP + 1):
        mask = symbols[raw]
        recipe[f] = mask[:-1] + "A" if 7101 <= f < 7101 + hold else mask
    for f in range(CLEAR + 1, LAST + 1):
        recipe[f] = "R.....BA" if f < 7101 + hold else "R.....B."
    return recipe


def compare_clearances(ranked, phases, stock):
    selected, covered = {}, set()
    for row in ranked:
        # Keep distinct cap approach positions and force residues, including
        # multiple real 6975-release representatives near their control.
        family = row["root"].startswith("lift-1"), row["motion"][1] // 32
        if family in covered:
            continue
        covered.add(family)
        selected[f"clear-{len(selected) + 1:02}"] = row
        if len(selected) == 12:
            break
    edits = {name: {f: pad for f, pad in route(row, phases, 24).items() if f <= CLEAR}
             for name, row in selected.items()}
    rows, receipt = replay("clearance", FIRST, CLEAR, edits, ((PREP, CLEAR),), stock)
    for name, trace in rows.items():
        assert all(not ram[0x785] and carry.live(ram) for ram in trace.values())
        m = selected[name]
        current = measurement(trace[PREP])
        for f in range(PREP + 1, CLEAR + 1):
            current = move(current, trace[f][0x6FC], f == 7100)
            assert current == measurement(trace[f]), (name, f)
        assert current == (m["x16"], m["motion"])
        m["clearance_samples"] = [label_state(f, trace[f]) for f in (7109, 7110, CLEAR)]
    return selected, dict(receipt=receipt, matching_motion_updates=len(rows) * (CLEAR - PREP),
                          verified_leaders=selected)


def score(trace):
    good = [f for f, ram in trace.items() if carry.live(ram) and 7146 <= f <= 7160]
    stopped = next((f for f in good if trace[f][0x785] == 16), None)
    close = [f for f in good if trace[f][0x750:0x752] == bytes((47, 0)) and
             carry.camera(trace[f]) <= 1216 and trace[f][0x1D] == 0 and trace[f][0xCE] == 128]
    best = max(close, default=None, key=lambda f: (carry.x16(trace[f]), -f))
    limit = [] if best is None else [best]
    return dict(first_source_stop=label_state(stopped, trace[stopped]) if stopped else None,
                safe_support=label_state(best, trace[best]) if best else None,
                checkpoints=[label_state(f, trace[f]) for f in sorted(set(limit + [7148, 7152, 7154, 7155, 7160]))])


def rank_score(item):
    point = item["safe_support"]
    return (point["x16"], -point["frame"]) if point else (0, 0)


def compare_source(selected, phases, stock):
    chosen = dict(list(selected.items())[:8])
    edits = {f"{name}-a{hold}": route(row, phases, hold) for name, row in chosen.items() for hold in HOLDS}
    rows, receipt = replay("source-heights", FIRST, LAST, edits, ((7145, LAST),), stock)
    scores = {name: score(trace) for name, trace in rows.items()}
    leaders = sorted(scores, key=lambda label: rank_score(scores[label]), reverse=True)
    terrain_groups, seeds = set(), []
    for name in leaders:
        point = scores[name]["safe_support"]
        if not point:
            continue
        group = name.rsplit("-a", 1)[1]
        if group not in terrain_groups:
            seeds.append(name)
            terrain_groups.add(group)
        if len(seeds) == 2:
            break
    single_rows = {f"{name}-{f}-{label}": edits[name] | {f: mask}
                   for name in seeds for f in range(7148, 7159)
                   for label, mask in (("left", ".L....B."), ("both", "RL....B."),
                                       ("left-no-b", ".L......"), ("coast", "......B."))}
    trims, trim_receipt = replay("source-brake", FIRST, LAST, single_rows, ((7145, LAST),), stock)
    # Move the best measured one-row brake to the other verified lift phases.
    trim_best = max(trims, key=lambda name: rank_score(score(trims[name])))
    lead, date, mask_name = trim_best.rsplit("-", 2)
    assert lead.endswith("-a13") and (date, mask_name) == ("7151", "both")
    transferred = {f"{name}-a{hold}-carry-brake": route(row, phases, hold) | {int(date): "RL....B."}
                   for name, row in chosen.items() if row["root"].startswith("lift-1")
                   for hold in (13, 14)}
    repeats, transfer_receipt = replay("lift-brake-carry", FIRST, LAST, transferred,
                                       ((7145, LAST),), stock)
    pairs = {f"{name}-a13-late-pair": route(row, phases, 13) | {7154: "RL....B.", 7155: "RL....B."}
             for name, row in chosen.items()}
    late, late_receipt = replay("late-brake-pair", FIRST, LAST, pairs, ((7145, LAST),), stock)
    combined = scores | {name: score(trace) for name, trace in (trims | repeats | late).items()}
    all_recipes = edits | single_rows | transferred | pairs
    highest = sorted(combined, key=lambda label: (*rank_score(combined[label]), 6975 in all_recipes[label]),
                     reverse=True)
    earliest_lift = next(name for name in highest if 6975 in all_recipes[name])
    highest_score = combined[highest[0]]
    if highest_score["safe_support"]["x16"] >= 1348 * 16:
        raise RuntimeError(f"Qualifying source geometry needs an immediate Down replay: {highest[0]}")
    best_lift = combined[earliest_lift]["safe_support"]
    down_name = "immediate-down"
    down, down_receipt = replay("late-pair-down", FIRST, LAST,
                                {down_name: all_recipes[earliest_lift] | {best_lift["frame"] + 1: "..D....."}},
                                ((7145, LAST),), stock)
    down_trace = down[down_name]
    return (earliest_lift, all_recipes[earliest_lift], rows | trims | repeats | late,
            best_lift["frame"] + 1, down_trace), dict(
        heights=receipt, trims=trim_receipt, trim_parents=seeds, transfer=transfer_receipt,
        late_pair=late_receipt, down=down_receipt,
        down_samples=[label_state(f, down_trace[f]) for f in range(best_lift["frame"], LAST + 1)],
        first_stops=Counter(str(v["first_source_stop"]["frame"]) for v in combined.values() if v["first_source_stop"]),
        best={name: combined[name] for name in highest[:7]}, best_earlier_lift=combined[earliest_lift])


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    stock, changed, control_proof = controls()
    starts, phases, roots_proof = roots(stock, changed)
    ranked, model_proof = project(starts, stock)
    selected, clear_proof = compare_clearances(ranked, phases, stock)
    (name, recipe, sampled, down_frame, native_down), source_proof = compare_source(selected, phases, stock)
    receipts = [roots_proof["receipt"], clear_proof["receipt"]] + [
        source_proof[key] for key in ("heights", "trims", "transfer", "late_pair", "down")]
    assert sum(proof["advances"] for proof in receipts) <= 100_000
    assert sum(proof["trials"] for proof in receipts) <= 230
    movie = OUT / f"{name}.fm2"
    movie.write_bytes(edited(PARENT, recipe))
    actual, sha = pin(movie, name, 7145, LAST)
    assert actual == sampled[name]
    retained = HERE / "candidates" / "lift-tall-pipe-phase.fm2"
    retained.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, retained)
    source_proof["pin"] = dict(label=name, movie=retained.relative_to(HERE).as_posix(), trace_sha256=sha,
                               movie_sha256=carry.digest(movie), matching_samples=len(actual),
                               retained_earlier_lift=6975 in recipe)
    down_movie = OUT / "earlier-safe-pose-down.fm2"
    down_movie.write_bytes(edited(PARENT, recipe | {down_frame: "..D....."}))
    down_rows, down_sha = pin(down_movie, "earlier-safe-pose-down-room", 7145, 7290)
    assert all(down_rows[f] == ram for f, ram in native_down.items())
    load = next(f for f, ram in down_rows.items()
                if f > LAST and ram[0x0E] == 7 and ram[0x750:0x752] == bytes((66, 8)))
    ready = next(f for f, ram in down_rows.items() if f > load and carry.live(ram))
    assert down_rows[down_frame + 1][0x750:0x752] == bytes((66, 8))
    source_proof["down_pin"] = dict(trace_sha256=down_sha, movie_sha256=carry.digest(down_movie),
                                    native_matches=len(native_down), load_frame=load, ready_frame=ready,
                                    area_type=down_rows[load][0x74E],
                                    latch=label_state(down_frame, down_rows[down_frame]),
                                    changed_destination=label_state(down_frame + 1, down_rows[down_frame + 1]))
    return dict(comparison=control_proof, roots=roots_proof, model=model_proof, clearance=clear_proof,
                source=source_proof)


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
