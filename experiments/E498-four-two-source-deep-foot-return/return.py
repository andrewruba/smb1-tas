#!/usr/bin/env python3
"""Try ordinary NES 4-2 recovery from a source deep foot."""

from importlib.util import module_from_spec, spec_from_file_location
from functools import cache
from itertools import product
import json
from pathlib import Path
import shutil


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E498"
E494 = HERE.parent / "E494-four-two-gap-122-contact-window"
E495 = HERE.parent / "E495-four-two-gap-122-vine"
CONTACT = E494 / "candidates/source-window-contact.fm2"
VINE = E495 / "candidates/plant-free-cap.fm2"
FIRST, DEADLINE, END = 7145, 7160, 7163
MOUTH = 1348 * 16

spec = spec_from_file_location("source_contact_window", E494 / "window.py")
window = module_from_spec(spec)
spec.loader.exec_module(window)
source, carry = window.source, window.carry
PADS = (carry.RIGHT, carry.BRAKE, carry.BOTH, carry.NEUTRAL, "........")


def batch(name, movie, start, tests, windows, control, budget):
    job = carry.job_for(movie, start, END, tests, windows)
    assert job["limits"]["max_emulated_frames"] <= budget
    traces, receipt = carry.batch(name, movie, job, True)
    assert traces.pop("baseline") == {f: control[f] for a, b in windows for f in range(a, b+1)}
    return traces, receipt


def tape_for(trial, receipt):
    tape = OUT / receipt["batch"] / "candidates" / f"{trial}.fm2"
    assert carry.digest(tape) == receipt["candidates"][tape.name]
    return tape


def clean(receipt):
    return {k: v for k, v in receipt.items() if k != "candidates"}


def start_state():
    prior, prior_sha = carry.pin_samples(CONTACT, window.OUT / "fceux-pace-window-contact")
    proof = carry.load(E494 / "evidence.json")["pinned"]
    assert (carry.digest(CONTACT), prior_sha) == (proof["sha256"], proof["trace_sha256"])
    vine, vine_sha = carry.pin_samples(VINE, OUT.parent / "E495/fceux-plant-free-cap")
    assert not any(source.plant_slots(ram) for ram in vine.values())
    assert (vine[7096][0xCE], vine[7096][0x1D], vine[7096][0x57]) == (112, 0, 40)
    branch, label = 7096, "vine-a17"
    trials = [(label, carry.route(branch, END, [(7097, 17)]))]
    changed, receipt = batch("vine-contact", VINE, branch, trials, ((branch, branch), (7144, END)), vine, 7_400)
    plant_free = changed[label]
    original = prior[FIRST]
    assert (carry.x16(original), original[0xCE], original[0x57], original[0x785], original[0x490]) == (21319, 137, 0, 16, 254)
    fields = (0x6D, 0x86, 0x400, 0xCE, 0x9F, 0x433, 0x416, 0x1D, 0x33, 0x45, 0x57,
              0x700, 0x705, 0x71A, 0x71C, 0x785, 0x490, 0x750, 0x751)
    same = (all(original[a] == plant_free[FIRST][a] for a in fields)
            and window.source_terrain(original) == window.source_terrain(plant_free[FIRST])
            and not any(source.plant_slots(ram) for ram in plant_free.values()))
    movie, source_rows = (tape_for(label, receipt), plant_free) if same else (CONTACT, prior)
    return movie, source_rows, dict(vine_movie_sha256=carry.digest(VINE), vine_trace_sha256=vine_sha,
                                   original_trace_sha256=prior_sha, receipt=clean(receipt), plant_free=same,
                                   movie_sha256=carry.digest(movie), checks=[carry.pose(f, source_rows[f]) for f in (7144, 7145, 7146, 7147)])


def post_contact():
    edits = {"p" + "".join(map(str, pattern)): tuple(PADS[i] for i in pattern)
             for pattern in product(range(len(PADS)), repeat=3)}
    return {n: p + (carry.RIGHT,) * (END-FIRST-len(p)) for n, p in edits.items()}


def takeoffs(data, plans):
    supports = [(carry.x16(ram), f, label, ram) for label, tr in data.items() for f, ram in tr.items()
                if FIRST < f <= 7153 and source.safe(ram) and (ram[0xCE], ram[0x1D]) == (144, 0)]
    supports.sort(key=lambda row: (-row[0], row[1], row[2]))
    distinct = {}
    for x, f, label, ram in supports:
        distinct.setdefault((f, x, ram[0x57], ram[0x705], ram[0x33], ram[0x45], ram[0x490]), (f, label, ram))
    chosen = list(distinct.values())[:4]
    cases, expected = {}, {}
    for f, label, ram in chosen:
        for launch, duration, (direction, pad) in product((f+1, f+2), (1, 2, 3, 6, 12),
                                                        (("r", carry.RIGHT), ("l", carry.BRAKE))):
            seq = list(plans[label][:f-FIRST]) + [carry.RIGHT] * (END-f)
            for i in range(launch, min(launch+duration, END+1)):
                seq[i-FIRST-1] = (pad if i == launch else carry.RIGHT)[:-1] + "A"
            case = f"{label}-support{f}-jump{launch}-a{duration}-{direction}"
            cases[case] = tuple(seq)
            expected[case] = f, ram
    return cases, expected, dict(samples=len(supports), distinct=len(distinct),
                                 selected=[carry.pose(f, ram) | {"trial": label} for f, label, ram in chosen])


def inspect(data, receipt):
    east, shallow, safe, mouths = [], [], [], []
    for label, trace in data.items():
        for f in range(FIRST+1, DEADLINE+1):
            ram = trace[f]
            if not source.safe(ram):
                continue
            x = carry.x16(ram)
            item = (x, f, label, trace, receipt)
            safe.append(item)
            if ram[0x785] == 16 and ram[0x490] == 253 and ram[0x57] == 0 and x > carry.x16(trace[f-1]):
                east.append(item)
            if (ram[0xCE], ram[0x1D]) == (128, 0):
                shallow.append(item)
                if x >= MOUTH:
                    mouths.append(item)

    def best(items):
        if not items:
            return None
        _, f, label, trace, _ = max(items, key=lambda row: (row[0], -row[1], row[2]))
        return carry.pose(f, trace[f]) | {"trial": label}

    east_labels = {row[2] for row in east}
    return dict(receipt=clean(receipt), east_samples=len(east), east_histories=len(east_labels),
                shallow_histories=len({r[2] for r in shallow}), best_east=best(east), best_safe=best(safe),
                best_shallow=best(shallow), mouths=len(mouths)), east, shallow, mouths, [r for r in safe if r[2] in east_labels]


@cache
def reach(raw, updates):
    if updates == 0:
        return 0
    next_raw = min(40, raw+2)
    normal = next_raw + reach(next_raw, updates-1)
    return max(normal, 16 + reach(0, updates-1)) if updates > 1 else normal


def bound(ram, date):
    raw = max(0, carry.signed(ram[0x57]))
    x = carry.x16(ram)
    end = x + reach(raw, DEADLINE-date)
    return dict(start_date=date, x16=x, granted_raw=raw, terminal_x16=end, shortfall_x16=MOUTH-end)


def confirm(choices):
    if not choices:
        return None
    _, f, label, trace, receipt = max(choices, key=lambda row: (row[0], -row[1], row[2]))
    tape = tape_for(label, receipt)
    source.window.OUT, source.window.FIRST, source.window.LAST = OUT, FIRST, END
    pinned, sha = source.window.pin(tape, "source-rehop")
    assert pinned == trace
    kept = HERE / "candidates/deep-foot-return.fm2"
    kept.parent.mkdir(exist_ok=True)
    shutil.copyfile(tape, kept)
    dates = sorted({FIRST, FIRST+1, FIRST+2, FIRST+3, FIRST+4, f, DEADLINE})
    return dict(tape=kept.relative_to(HERE).as_posix(), trial=label, movie_sha256=carry.digest(tape),
                trace_sha256=sha, samples=len(pinned), rows=[carry.pose(d, pinned[d]) for d in dates])


def run():
    carry.OUT = OUT
    movie, rows, initial = start_state()
    bounds = ((FIRST, END),)
    plans = post_contact()
    data, receipt = batch("steer", movie, FIRST, plans.items(), bounds, rows, 9_600)
    early, east, shallow, mouths, advance = inspect(data, receipt)
    choices, expected, feet = takeoffs(data, plans)
    late = None
    if choices:
        changed, second = batch("rehop", movie, FIRST, choices.items(), bounds, rows, 10_000)
        for label, trace in changed.items():
            f, ram = expected[label]
            assert trace[f] == ram
        late, added_east, added_shallow, added_mouths, extra_advance = inspect(changed, second)
        east.extend(added_east)
        shallow.extend(added_shallow)
        mouths.extend(added_mouths)
        advance.extend(extra_advance)
    if mouths:
        (OUT / "mouths.json").write_text(json.dumps([(f, str(tape_for(n, re))) for _, f, n, _, re in mouths]))
        raise RuntimeError("Measured 47/0 mouth requires Down and full descent playback")
    cap = bound(rows[FIRST], FIRST)
    assert cap["shortfall_x16"] > 0
    return dict(control=initial, free_correction_bound=cap, steer=early, interior=feet, rehop=late,
                pinned=confirm(shallow or advance or east))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
