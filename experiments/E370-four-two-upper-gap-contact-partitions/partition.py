#!/usr/bin/env python3
"""Partition the first X480 wall contacts using the dry upper-gap motion."""

from collections import Counter, defaultdict
import argparse
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E366-four-two-upper-gap-steering"))
import upper


model, shelf, carry, gap = upper.model, upper.shelf, upper.carry, upper.gap
FIRST, END, FIRST_DEPARTURE, LAST_DEPARTURE = 6775, 6794, 6782, 6789
CAP, TICKS = 40, 16
MAX_ADVANCES, MAX_WIDTH, MAX_REVERSE = 48_000_000, 350_000, 250_000
SPEED_BITS = (1 << (2 * CAP + 1)) - 1
GAP_FIRST, BANK_FIRST = 461, 468
OUT = ROOT / "local/experiments/E370"


def permits(layer, pose):
    return bool(layer.get(pose.x // TICKS, 0) & (1 << (CAP + pose.motion[0])))


def inverse(layer, x_range, counts, reverse_limit):
    result = {}
    first_x, last_x = x_range
    for x, mask in layer.items():
        while mask:
            bit = mask & -mask
            mask ^= bit
            raw = bit.bit_length() - 1 - CAP
            counts["reverse"] += 1
            if counts["reverse"] > reverse_limit:
                raise RuntimeError("reverse geometry limit")
            if raw > 2:
                predecessors = SPEED_BITS ^ ((1 << (CAP + raw - 2)) - 1)
            elif raw < -2:
                predecessors = (1 << (CAP + raw + 3)) - 1
            else:
                predecessors = SPEED_BITS
            step = raw // TICKS
            prior = x - step
            if first_x <= prior <= last_x:
                result[prior] = result.get(prior, 0) | predecessors
            if raw % TICKS and first_x <= prior - 1 <= last_x:
                result[prior - 1] = result.get(prior - 1, 0) | predecessors
    return result


def maximum_raw(age):
    return (111 + age * (age - 1)) // (age - 1)


def with_contact(layer, age, frame, fixed=False):
    result = dict(layer)
    if age < 5:
        return result
    # At the first correction only nonnegative actual speed is useful;
    # permit zero and every fractional X that can cross the named faces.
    possible_speeds = ((1 << (maximum_raw(age) + 1)) - 1) << CAP
    for x in range(467 if frame <= 6793 and (not fixed or age > 5) else 468, 470):
        result[x] = result.get(x, 0) | possible_speeds
    return result


def reverse_tables(counts, end, departures, fixed, reverse_limit):
    flight = {}
    for departure in departures:
        layers = {end: {}}
        for f in range(end - 1, departure - 1, -1):
            target = layers[f + 1]
            if not fixed or f + 1 == end:
                target = with_contact(target, f + 1 - departure, f + 1, fixed)
            layers[f] = inverse(target, (GAP_FIRST, BANK_FIRST - 1), counts, reverse_limit)
        flight[departure] = layers
    last_departure = max(departures)
    prefix = {last_departure: {}}
    for f in range(last_departure - 1, FIRST - 1, -1):
        target = dict(prefix[f + 1])
        departure = f + 1
        if departure in flight:
            for x, bits in flight[departure][departure].items():
                if x <= 463:
                    target[x] = target.get(x, 0) | bits
        prefix[f] = inverse(target, (416, BANK_FIRST - 1), counts, reverse_limit)
    return prefix, flight


def return_west(pose, frame, last_departure):
    distance = pose.x - (GAP_FIRST * TICKS - 1)
    needed = max(1, (distance + CAP - 1) // CAP)
    if frame + needed >= last_departure:
        return False
    fall = upper.fall_samples(pose.y, pose.vy, pose.force, pose.fraction, pose.fall, needed)
    return fall[-1] <= 116


def first_contact(after, tiles):
    kind = upper.classify(after, tiles)
    if kind in ("deep-west", "side-west", "held-floor"):
        return kind
    return None


def next_east(tiles, state):
    for pad in upper.GROUND if state.state == 0 else model.AIR:
        try:
            after = model.move(tiles, state, pad)
        except (KeyError, model.TerrainChange):
            continue
        if after.x > state.x and after.timer == 16:
            return after.x
    return 0


def mark_contact(contacts, summaries, frame, departure, after, path, kind):
    key = (departure, frame, kind)
    counts = summaries.setdefault(key, {})
    prior = counts.get(after)
    if prior is None:
        counts[after] = path
    row = contacts.get((frame, after))
    if row is None:
        contacts[frame, after] = (kind, path, departure)


def compare(start, tiles, fixed=None, advance_limit=MAX_ADVANCES, reverse_limit=MAX_REVERSE):
    counts, stopped, drops = Counter(), None, {}
    departures, end = ((fixed[0],), fixed[1]) if fixed else (tuple(range(FIRST_DEPARTURE, LAST_DEPARTURE + 1)), END)
    last_departure = max(departures)
    prefix_bounds, flights = reverse_tables(counts, end, departures, bool(fixed), reverse_limit)
    assert permits(prefix_bounds[FIRST], start)
    west, airborne = {start: b""}, defaultdict(dict)
    contacts, groups, layers = {}, {}, []
    for frame in range(FIRST + 1, end + 1):
        arriving = defaultdict(dict)
        next_west = {}
        partitions = [(None, west), *sorted(airborne.items())]
        for departure, states in partitions:
            if departure in drops:
                continue
            for before, path in states.items():
                for pad in upper.GROUND if before.state == 0 else model.AIR:
                    if counts["advances"] == advance_limit:
                        stopped = frame, departure, "advances"
                        break
                    counts["advances"] += 1
                    try:
                        after = model.move(tiles, before, pad)
                    except (KeyError, model.TerrainChange):
                        counts["unsupported"] += 1
                        continue
                    if after.timer and departure is None:
                        counts["prior reset"] += 1
                        continue
                    direct_contact = first_contact(after, tiles)
                    if direct_contact and departure is not None:
                        if (not fixed or frame == end) and frame <= (6793 if direct_contact == "side-west" and after.x < 467 * 16 else END):
                            mark_contact(contacts, groups, frame, departure, after,
                                         path + bytes((pad,)), direct_contact)
                        continue
                    if after.timer or after.y >= 160:
                        counts["other correction"] += bool(after.timer)
                        continue
                    x = after.x // TICKS
                    if x >= BANK_FIRST:
                        continue
                    if not permits(prefix_bounds.get(frame, {}), after) and departure is None:
                        if not (before.state == 0 and after.state == 2 and x >= GAP_FIRST
                                and permits(flights.get(frame, {}).get(frame, {}), after)):
                            continue
                    controls = path + bytes((pad,))
                    if departure is None:
                        if frame < last_departure and (after.state == 0 or return_west(after, frame, last_departure)):
                            next_west.setdefault(after, controls)
                        if before.state == 0 and after.state == 2 and x >= GAP_FIRST:
                            wave = flights.get(frame, {}).get(frame, {})
                            if permits(wave, after):
                                arriving[frame].setdefault(after, controls)
                    elif after.state != 0 and permits(flights[departure].get(frame, {}), after):
                        arriving[departure].setdefault(after, controls)
                    length = len(next_west) if departure is None else len(arriving[departure])
                    if length > MAX_WIDTH:
                        drops[departure] = frame, "states"
                        if departure is None:
                            next_west.clear()
                        else:
                            arriving.pop(departure, None)
                        break
                if stopped or departure in drops:
                    break
            if stopped:
                break
        layers.append(dict(frame=frame, west=len(next_west), airborne={u: len(wave) for u, wave in arriving.items()},
                           advances=counts["advances"], total_contacts=len(contacts)))
        if stopped:
            break
        west, airborne = next_west, arriving
    return contacts, groups, layers, counts, stopped, drops


def descriptor(frame, state, fields):
    kind, path, departure = fields
    return model.position_summary(frame, state) | dict(kind=kind, departure=departure, pads=list(path),
                                                           full_state=state._asdict())


def summarize(groups):
    reports = []
    for (departure, frame, kind), group in sorted(groups.items()):
        best = max(group, key=lambda p: (p.x, -p.camera, p.motion[2]))
        reports.append(dict(frame=frame, departure=departure, kind=kind, states=len(group),
                            best=descriptor(frame, best, (kind, group[best], departure))))
    return reports


def select(tiles, contacts, known):
    roots = [(f, state, fields) for (f, state), fields in contacts.items() if f >= 6788 and (f, state) not in known
             and upper.optimistic_reach(state.x, state.motion[0], shelf.CHECK - f) >= shelf.TARGET
             and model.camera_possible(state, shelf.CHECK - f)]
    grouped = {}
    for frame, state, fields in roots:
        kind, _, departure = fields
        key = (kind, frame, departure, state.x, state.camera)
        grouped.setdefault(key, []).append((frame, state, fields))
    keys = sorted(grouped, key=lambda k: (k[1], -k[3], k[4]))
    picks, signatures = [], set()
    for k in keys[:24]:
        options = grouped[k]
        row = max(options, key=lambda r: (next_east(tiles, r[1]), r[1].motion[2], r[1].motion[1]))
        frame, state, fields = row
        signature = (fields[0], frame, state.x, state.camera)
        if signature in signatures:
            continue
        signatures.add(signature)
        picks.append(row)
        if len(picks) == 5:
            break
    remaining = [r for r in roots if (r[2][0], r[0], r[1].x, r[1].camera) not in signatures]
    widest = min(remaining, key=lambda r: (r[1].camera, r[0], -r[1].x), default=None)
    if widest:
        picks.append(widest)
    return picks, len(roots)


def verify_bounds():
    assert [maximum_raw(k) for k in range(5, 13)] == [32, 28, 25, 23, 22, 22, 22, 22]
    heights = upper.fall_samples(112, 0, 0, 255, 144, 5)
    assert max(heights[:4]) < 117 and heights[-1] >= 117
    assert upper.maximum_unimpeded(0, 8) < (468 - 463) * 16 + 1
    assert upper.maximum_unimpeded(0, 7) < (467 - 463) * 16 + 1
    cap_cost = 22 * CAP - upper.maximum_unimpeded(0, 22)
    assert cap_cost == 418
    assert (468 * 16 + 15 + (6843 - 6795) * CAP - cap_cost) < shelf.TARGET
    assert (466 * 16 + 15 + (6843 - 6794) * CAP - cap_cost) < shelf.TARGET
    return dict(last_departure=LAST_DEPARTURE, latest_deep=6794, latest_side=6793,
                no_reset_post_x=468.9375, no_reset_raw_cap=32, max_recovery_loss=cap_cost / 16)


def screen():
    start, tiles, known, proofs = upper.controls()
    origin = HERE.parent / "E366-four-two-upper-gap-steering/evidence.json"
    for row in carry.load(origin)["carries"]:
        expected = row["origin"]
        state = expected["full_state"]
        motion = tuple(state["motion"])
        known.add((expected["frame"], shelf.Pose(**(state | dict(motion=motion)))))
    bounds = verify_bounds()
    contacts, groups, layers, checked, stopped, dropped = compare(start, tiles)
    earliest = {s for f, s in contacts if f == 6787}
    if (not stopped or stopped[0] > 6787) and all(day > 6787 for day, _ in dropped.values()):
        assert len(earliest) == 17155 and max(p.x for p in earliest) / 16 == 468.8125
    picks, eligible = select(tiles, contacts, known)
    return dict(controls=proofs, bounds=bounds, checked=checked, stop=stopped,
                dropped={"west" if key is None else str(key): value for key, value in dropped.items()},
                layers=layers, contact_groups=summarize(groups), total_contacts=len(contacts), earliest_count=len(earliest),
                eligible=eligible, selected=[descriptor(f, state, fields) for f, state, fields in picks])


def continue_selected():
    report = carry.load(OUT / "screen.json")
    _, tiles, _, proof = upper.controls()
    assert report["controls"] == json.loads(json.dumps(proof))
    results = []
    for index, expected in enumerate(report["selected"], 1):
        ram = expected["full_state"]
        state = shelf.Pose(**(ram | dict(motion=tuple(ram["motion"]))))
        frame = expected["frame"]
        job = gap.compare(f"partition-{index}", (frame, state, tiles))
        outcome = gap.compact({}, {"carry": job})["results"]["carry"]
        results.append(dict(origin=expected, carry=outcome))
    return report | dict(carries=results)


def date_partitions():
    start, tiles, _, _ = upper.controls()
    previous = carry.load(OUT / "screen.json")
    # The original unsaved run had the identical forward calculation.
    # Deduct it as well so the repeated report does not extend the budget.
    consumed = 2 * previous["checked"]["advances"]
    reverse = 2 * previous["checked"]["reverse"]
    reports = []
    scopes = [(u, u + 5) for u in range(6785, LAST_DEPARTURE + 1)]
    scopes.extend((u, f) for u in range(6785, LAST_DEPARTURE + 1) for f in range(u + 6, END + 1))
    for scope in scopes:
        if consumed >= MAX_ADVANCES or reverse >= MAX_REVERSE:
            break
        contacts, groups, layers, checks, stop, dropped = compare(
            start, tiles, fixed=scope, advance_limit=MAX_ADVANCES - consumed, reverse_limit=MAX_REVERSE - reverse,
        )
        consumed += checks["advances"]
        reverse += checks["reverse"]
        reports.append(dict(scope=scope, stop=stop, dropped={"west" if u is None else str(u): v for u, v in dropped.items()},
                            checked=checks, contact_groups=summarize(groups), total_contacts=len(contacts),
                            peak=max(max((layer["west"], *layer["airborne"].values())) for layer in layers)))
        print(f"{scope[0]} -> {scope[1]}: {checks['advances']} checks, {len(contacts)} contacts", file=sys.stderr, flush=True)
    return dict(checked_including_report_retry=consumed, reverse_including_report_retry=reverse, partitions=reports)


def compact_report():
    together = carry.load(OUT / "carry.json")
    dates = carry.load(OUT / "dates.json")
    assert len(together["carries"]) == len(together["selected"]) <= 6
    assert dates["checked_including_report_retry"] <= MAX_ADVANCES
    assert dates["reverse_including_report_retry"] <= MAX_REVERSE
    assert together["earliest_count"] == 17155
    return together | dict(later_dates=dates)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "carry", "dates", "report"))
    stage = parser.parse_args().stage
    report = {"screen": screen, "carry": continue_selected, "dates": date_partitions, "report": compact_report}[stage]()
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
