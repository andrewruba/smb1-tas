#!/usr/bin/env python3
"""Check the 4-2 lift and vine with stock NES controller inputs."""

import importlib.util
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E495"
EARLIER = HERE.parent / "E493-four-two-fast-gap-122-source"
MOVIE = EARLIER / "candidates/fast-gap-122-source.fm2"
BRANCH, LIFT_END, VINE_END = 6969, 7008, 7098
SOURCE_END = 7163
RIGHT_A = "R.....BA"
SELECTED = "release-6981-n1-vine-6999-a18"
SELECTED_MOVIE = HERE / "candidates/plant-free-cap.fm2"
SOURCE_BRANCH, NEAR_END = 7053, 7100

spec = importlib.util.spec_from_file_location("fast_source", EARLIER / "source.py")
previous = importlib.util.module_from_spec(spec)
spec.loader.exec_module(previous)
carry = previous.carry
carry.OUT = OUT


def controller(movie):
    return tuple(line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|"))


def verified_control():
    proof = carry.load(EARLIER / "evidence.json")["pinned"]
    source, source_sha = carry.pin_samples(MOVIE, previous.OUT / "fceux-fast-source")
    assert (source_sha, carry.digest(MOVIE)) == (proof["trace_sha256"], proof["sha256"])
    inherited = previous.verified_shore()
    inherited_movie = previous.MOVIE
    assert carry.fm2.read_movie(MOVIE)[3][:7053] == carry.fm2.read_movie(inherited_movie)[3][:7053]
    assert all(inherited[f] == source[f] for f in range(7051, 7054))
    assert previous.plant_slots(source[7057]) == [] and previous.plant_slots(source[7058]) == [4]
    return inherited | source


def sequence(base, end, edits, start=BRANCH):
    rows = list(base[start:end])
    for first, last, mask in edits:
        assert start < first <= last <= end
        rows[first - start - 1:last - start] = [mask] * (last + 1 - first)
    return tuple(rows)


def run_batch(name, movie, finish, cases, windows, pinned, count, branch=BRANCH):
    job = carry.job_for(movie, branch, finish, cases, windows)
    assert len(job["trials"]) <= count
    data, receipt = carry.batch(name, movie, job, True)
    control = data.pop("baseline")
    assert all(control[f] == pinned[f] for f in control)
    return data, receipt


def lift_index(ram):
    return next((i for i in range(5) if ram[0x0F+i] and ram[0x16+i] == 0x27
                 and 256 * ram[0x6E+i] + ram[0x87+i] == 940), None)


def lift_support(ram):
    index = lift_index(ram)
    return (index is not None and carry.live(ram) and ram[0x1D] == 0
            and ram[0x03A2+index] != 255 and ram[0xCE] == ram[0xCF+index] - 32)


def bump(ram):
    return bool(ram[0x0F+5]) and ram[0x16+5] == 0x2F and 256 * ram[0x6E+5] + ram[0x87+5] == 1024


def occupied(ram):
    return sum(bool(ram[0x0F+i]) for i in range(5))


def lift_cases(base):
    for launch, hold in product(range(6970, 6977), (1, 2, 3, *range(14, 21))):
        edits = ((6973, 6989, carry.RIGHT), (launch, launch + hold - 1, RIGHT_A))
        yield f"lift-{launch}-a{hold}", sequence(base, LIFT_END, edits)
    for width in range(1, 4):
        for start in range(6973, 6991 - width):
            yield f"release-{start}-n{width}", sequence(base, LIFT_END, ((start, start + width - 1, carry.RIGHT),))


def base_movie_for(name, receipt):
    if name == "baseline":
        return MOVIE
    movie = OUT / receipt["batch"] / "candidates" / (name + ".fm2")
    assert carry.digest(movie) == receipt["candidates"][movie.name]
    return movie


def group_lift(data, controls):
    roots, support_rows = {}, []
    for name, rows in data.items():
        for frame, ram in rows.items():
            if not lift_support(ram):
                continue
            release = bool(ram[0x6FC] & 128)
            row = dict(trial=name, release_first=release, pose=carry.pose(frame, ram))
            support_rows.append(row)
            if ram[0x57] != 40 or ram[0xCE] > 154 or release and not lift_support(rows.get(frame + 1, bytes(2048))):
                continue
            key = (frame, carry.x16(ram), ram[0xCE], ram[0x433], ram[0x705], ram[0x33], release)
            roots.setdefault(key, (name, frame, ram, release))
    ordered = sorted(roots.values(), key=lambda r: (carry.x16(controls[r[1]]) - carry.x16(r[2]), r[1], r[3], r[0]))
    return ordered[:24], len(ordered), support_rows


def branch_lift(controls):
    data, receipt = run_batch("lift", MOVIE, LIFT_END, lift_cases(controller(MOVIE)), ((BRANCH, LIFT_END),), controls, 118)
    selected, distinct, rows = group_lift(data, controls)
    summary = {key: value for key, value in receipt.items() if key != "candidates"}
    return selected, receipt, dict(batch=summary, supports=len(rows), all_phases=distinct,
                                   first=min(rows, key=lambda r: r["pose"]["frame"], default=None),
                                   picks=[dict(trial=name, pose=carry.pose(frame, ram), release_first=release)
                                          for name, frame, ram, release in selected])


def vine_cases(roots, lift_receipt):
    base = controller(MOVIE)
    for name, frame, _, release in roots:
        prefix = controller(base_movie_for(name, lift_receipt))[:LIFT_END]
        source = prefix + base[LIFT_END:]
        for hold in (1, 2, 3, 12, 18, 24, 30):
            start = frame + 1 + release
            edits = ((frame + 1, frame + 1, carry.RIGHT),) if release else ()
            edits += ((start, start + hold - 1, RIGHT_A),)
            yield f"{name}-vine-{start}-a{hold}", sequence(source, VINE_END, edits)


def branch_vine(roots, lift_receipt, controls):
    if not roots:
        return {}, None, None
    windows = ((BRANCH, BRANCH), (7007, 7030), (7051, 7062), (7088, VINE_END))
    cases = vine_cases(roots, lift_receipt)
    data, receipt = run_batch("vine", MOVIE, VINE_END, cases, windows, controls, 168)
    def counts(rows):
        hits = [f for f, ram in rows.items() if bump(ram)]
        plants = [f for f, ram in rows.items() if previous.plant_slots(ram)]
        return dict(vine=hits[0] if hits else None, plant=plants[0] if plants else None,
                    ordinary_on_7058=occupied(rows[7058]), shore=carry.pose(7055, rows[7055]),
                    max_vine_height=max(rows[f][0x399] for f in hits) if hits else 0)
    observations = {name: counts(rows) for name, rows in data.items()}
    summary = {key: value for key, value in receipt.items() if key != "candidates"}
    return data, receipt, dict(batch=summary, all_bumps={n: o for n, o in observations.items() if o["vine"]},
                               plant_free={n: o for n, o in observations.items() if not o["plant"]})


def actor_table(ram):
    return [dict(slot=i, id=ram[0x16+i], x=256*ram[0x6E+i]+ram[0x87+i], y=ram[0xCF+i])
            for i in range(6) if ram[0x0F+i]]


def pin_selected(rows, receipt, comparison):
    source = base_movie_for(SELECTED, receipt)
    assert carry.digest(SELECTED_MOVIE) == carry.digest(source)
    control, sha = carry.pin_samples(SELECTED_MOVIE, OUT / "fceux-plant-free-cap")
    assert all(control[f] == raw for f, raw in rows.items())
    assert list(control) == list(range(BRANCH, SOURCE_END + 1))
    assert all(not previous.plant_slots(ram) for ram in control.values())
    original = carry.fm2.read_movie(MOVIE)[3]
    new = carry.fm2.read_movie(SELECTED_MOVIE)[3]
    assert len(new) == len(original)
    assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(original, new))
    edits = [f for f, (a, b) in enumerate(zip(original, new), 1) if a != b]
    assert edits == [6981, *range(6999, 7017)]
    assert all(carry.x16(control[f]) == carry.x16(comparison[f]) for f in range(BRANCH, 7149))
    assert all(control[7058][addr] == comparison[7058][addr] for addr in (0x71A, 0x71C, 0x71F, 0x725))
    assert occupied(comparison[7057]) == 4 and occupied(control[7057]) == 5
    placement = {f: dict(comparison=actor_table(comparison[f]), plant_free=actor_table(control[f])) for f in (7057, 7058)}
    return control, dict(selected=SELECTED, movie_sha256=carry.digest(SELECTED_MOVIE), trace_sha256=sha,
                        matching_native_samples=len(rows), first_changed=edits[0], fresh_a=[6999, 7016],
                        matched_horizontal_through=7148, plant_placement=placement,
                        points=[carry.pose(f, control[f]) for f in (6981, 6995, 6998, 6999, 7019, 7055, 7058,
                                                                    7096, 7146, 7147, 7148, 7149, 7151, 7160, 7163)])


def source_recipe(base, end, jumps):
    edits = [(7054, 7084, carry.RIGHT), (7097, min(end, 7116), carry.RIGHT)]
    edits.extend((frame, frame + hold - 1, RIGHT_A) for frame, hold in jumps)
    return sequence(base, end, edits, start=SOURCE_BRANCH)


def source_near_cases(base, near):
    for name, jump in near.items():
        yield name, source_recipe(base, NEAR_END, (jump,))


def choose_near_sources(data, control, near):
    choices = []
    for name, rows in data.items():
        for f, ram in rows.items():
            if (7093 <= f < NEAR_END and carry.live(ram) and not ram[0x6FC] & 128
                    and (ram[0x1D], ram[0xCE], ram[0x57]) == (0, 112, 40)
                    and carry.x16(ram) >= 1205 * 16 and not previous.plant_slots(ram)):
                choices.append((carry.x16(control[f]) - carry.x16(ram), f, name, near[name], ram))
    ranked = sorted(choices)
    distinct = {}
    for item in ranked:
        distinct.setdefault(item[1], item)
    return list(distinct.values())[:4]


def source_result(rows):
    first_plant = next((f for f, ram in rows.items() if previous.plant_slots(ram)), None)
    safe = [(f, ram) for f, ram in rows.items() if 7138 <= f <= 7160 and previous.safe(ram)]
    best = max(safe, key=lambda p: (carry.x16(p[1]), -p[0]), default=None)
    mouth = [(f, ram) for f, ram in safe if carry.x16(ram) >= previous.MOUTH and (ram[0x1D], ram[0xCE]) == (0, 128)]
    return dict(first_plant=first_plant, best_safe=carry.pose(*best) if best else None,
                at_mouth=[carry.pose(f, ram) for f, ram in mouth],
                cap_at_7160=carry.live(rows[7160]) and rows[7160][0x57] == 40)


def small_source_check(control):
    base = controller(SELECTED_MOVIE)
    near = {f"near-{f}-a{hold}": (f, hold) for f, hold in product(range(7054, 7058), (29, 30, 31, 32))}
    windows = ((7053, 7058), (7093, NEAR_END))
    data, receipt = run_batch("near", SELECTED_MOVIE, NEAR_END, source_near_cases(base, near),
                              windows, control, 16, branch=SOURCE_BRANCH)
    launch = choose_near_sources(data, control, near)
    cases = [(f"{name}-tall-{f+1}-a{hold}", source_recipe(base, SOURCE_END, (inputs, (f+1, hold))))
             for _, f, name, inputs, _ in launch for hold in (16, 18, 20, 22, 24)]
    windows = ((7053, 7058), (7093, NEAR_END), (7138, SOURCE_END))
    variants, late = run_batch("source", SELECTED_MOVIE, SOURCE_END, cases, windows, control, 20, branch=SOURCE_BRANCH)
    scores = {name: source_result(samples) for name, samples in variants.items()}
    for key in scores:
        if scores[key]["at_mouth"]:
            raise RuntimeError(f"A real source mouth was found in {key}. Replay Down and destination from that state.")
    receipt.pop("candidates")
    late.pop("candidates")
    return dict(near=receipt, source=late, launches=[dict(trial=n, pose=carry.pose(f, r)) for _, f, n, _, r in launch],
                plant_free=sum(score["first_plant"] is None for score in scores.values()),
                live_at_cap=sum(score["cap_at_7160"] for score in scores.values()), scores=scores)


def main():
    controls = verified_control()
    roots, receipt, lift = branch_lift(controls)
    trials, receipt, vine = branch_vine(roots, receipt, controls)
    plant_free, pinned = pin_selected(trials[SELECTED], receipt, controls)
    source = small_source_check(plant_free)
    print(json.dumps(dict(lift=lift, vine=vine, pinned=pinned, source=source), indent=2))


if __name__ == "__main__":
    main()
