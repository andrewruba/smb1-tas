#!/usr/bin/env python3
"""Compare a second jump on the earlier stock NES 4-2 shore."""

import argparse
import csv
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EXPS = HERE.parent
OUT = EXPS.parent / 'local/experiments/E614'
prior = spec_from_file_location('e608_window', EXPS / 'E608-four-two-wide-lift-vine-window/window.py')
window = module_from_spec(prior)
prior.loader.exec_module(window)
wide, carry, source, room, facing = window.wide, window.carry, window.source, window.room, window.facing
FIRST, NEAR_END, TALL_END, FLOOR, DEADLINE = 7042, 7088, 7115, 7151, 7160
CAP, GAP = 40, 133


def authenticate():
    _, old, _, reference = window.transfer.authenticated()
    folder = window.OUT / 'lift-window'
    receipt = carry.load(folder / 'run.json')
    movie = folder / 'candidates/lift-7001-a6.fm2'
    assert carry.digest(movie) == receipt['candidate_sha256'][movie.name]
    expected = carry.load(window.HERE / 'evidence.json')['lift']['trace_sha256']
    trace = carry.digest(folder / 'trace.csv')
    assert receipt['status'] == 'complete' and trace == receipt['outputs_sha256']['trace.csv'] == expected
    initial = {date: row for name, date, row in carry.observed(folder) if name == movie.stem}
    assert wide.footing(initial[FIRST], 176, 1072, 1152)
    assert not wide.footing(initial[FIRST-1], 176, 1072, 1152)
    assert (carry.x16(initial[FIRST]), carry.camera(initial[FIRST]), initial[FIRST][0x57]) == (16968, 927, CAP)
    assert window.observation(7068, initial[7068])['source_plant']
    assert all(pace(row, date) for date, row in initial.items())
    assert all(carry.x16(old[date]) == projected_x(date) for date in range(7053, FLOOR+1))
    for row, x, y in ((initial[7068], 1152, 160), (old[7113], 1248, 96), (old[FLOOR], 1344, 160)):
        assert wide.tile(row, x, y) and not wide.tile(row, x-16, y)
    controls = carry.load(window.transfer.E602 / 'evidence.json')
    return movie, initial, old, dict(movie_sha256=carry.digest(movie), trace_sha256=trace,
       shore=window.observation(FIRST, initial[FIRST]), plant=window.observation(7068, initial[7068]),
       e596=reference['incumbent'], e602_source=reference['left_floor'],
       e602_7160=controls['pinned']['points']['7160'], e602_entry=controls['pinned']['latch'])


def projected_x(date):
    return 16968 + CAP*(date-FIRST)


def pace(row, date):
    return carry.live(row) and (carry.x16(row), row[0x57], wide.gap(row)) == (projected_x(date), CAP, GAP)


def fresh(row, y, left, right):
    return wide.footing(row, y, left, right) and not row[0x0d] & 128


def batch(label, movie, end, plans, reference, budget):
    room.OUT = OUT
    all_rows, receipt = room.batch(label, movie, FIRST, end,
                                  {name: carry.route(FIRST, end, *plan) for name, plan in plans.items()},
                                  reference, budget, True)
    base = carry.fm2.read_movie(movie)[3]
    for name, plan in plans.items():
        path = OUT / label / 'candidates' / f'{name}.fm2'
        assert carry.digest(path) == receipt['candidates'][path.name]
        candidate = carry.fm2.read_movie(path)[3]
        assert candidate[:FIRST] == base[:FIRST] and candidate[end:] == base[end:]
        for old, new, mask in zip(base[FIRST:end], candidate[FIRST:end], carry.route(FIRST, end, *plan), strict=True):
            assert (new[0], new[1], new[2]) == (old[0], carry.fm2.button_mask(mask), old[2])
    return all_rows, source.trimmed(receipt)


def first_support(tape, start, y, left, right):
    return next((f for f, row in tape.items() if f >= start and wide.footing(row, y, left, right)), None)


def schedule(*jumps):
    return jumps, ()


def advance_near(movie, reference):
    early = {f'long-{date}-a{hold}': schedule((date, hold))
             for date, hold in product((7043, 7045, 7047, 7049, 7052), (17, 21, 24, 28, 31))}
    short = {f'short-{date}-a{hold}': schedule((date, hold))
             for date, hold in product((7043, 7045, 7047), (1, 3))}
    plans = dict(early, **short, control=schedule())
    rows, receipt = batch('shore', movie, NEAR_END, plans, reference, 10_500)
    control = rows['control']
    assert all(control[date] == reference[date] for date in range(FIRST, 7071))
    restart = {}
    for name, (jumps, _) in short.items():
        start = first_support(rows[name], jumps[0][0]+1, 176, 1072, 1152)
        if start and start+1 <= 7064 and fresh(rows[name][start], 176, 1072, 1152):
            restart[f'{name}-restart{start+1}'] = schedule(*jumps, (start+1, 9))
    receipts = [receipt]
    if restart:
        more, restart_receipt = batch('shore-restart', movie, NEAR_END, restart, reference, 8_000)
        for name, tape in more.items():
            prior = name.split('-restart')[0]
            second = restart[name][0][-1][0]
            assert all(tape[f] == rows[prior][f] for f in range(FIRST, second))
        plans.update(restart)
        rows.update(more)
        receipts.append(restart_receipt)
    observed, unique = {}, {}
    for name, tape in rows.items():
        jumps, _ = plans[name]
        for date, _ in jumps:
            assert fresh(tape[date-1], 176, 1072, 1152) and tape[date][0x1d] == 1
        shore = first_support(tape, jumps[0][0]+1, 176, 1072, 1152) if jumps else FIRST
        near = first_support(tape, 7073, 128, 1152, 1184)
        touches = tuple(f for f in range(7075, 7079) if near and f>near
                        and fresh(tape[f-1], 128, 1152, 1184) and pace(tape[f-1], f-1))
        contact = window.observation(near, tape[near]) if near else None
        observed[name] = dict(shore=shore, near=near, tall_launches=touches,
                              contacts=contact, plant=window.observation(7068, tape[7068])['source_plant'])
        if touches and all(pace(row, f) for f, row in tape.items() if f < touches[0]):
            phases = tuple((f, facing.brake.movement(tape[f-1]), tape[f-1][0x416]) for f in touches)
            unique.setdefault((near, phases), (name, touches))
    direct = [unique[key] for key in sorted(unique)[:2]]
    return rows, plans, observed, receipts, direct


def advance_tall(movie, reference, near_rows, near_plans, picked):
    if not picked:
        return {}, {}, {}, None, []
    routes = {f'{name}-tall-{date}-a{hold}': schedule(*near_plans[name][0], (date, hold))
              for name, dates in picked for date, hold in product(dates, (26, 28, 30))}
    founded = {name: name.split('-tall-')[0] for name in routes}
    rows, receipt = batch('tall', movie, TALL_END, routes, reference, 10_000)
    observed, unique = {}, {}
    for name, tape in rows.items():
        start = routes[name][0][-1][0]
        assert all(tape[f] == near_rows[founded[name]][f] for f in range(FIRST, start))
        assert fresh(tape[start-1], 128, 1152, 1184) and tape[start][0x1d] == 1
        tall = first_support(tape, 7111, 64, 1248, 1280)
        contact = window.observation(tall, tape[tall]) if tall else None
        ready = bool(tall and tall<=7114 and fresh(tape[7114], 64, 1248, 1280)
                     and all(pace(row, f) for f, row in tape.items() if f<=7114))
        observed[name] = dict(tall=tall, fresh_at_7115=ready, contact=contact)
        if ready:
            key = (tall, facing.brake.movement(tape[7114]), tape[7114][0x416])
            unique.setdefault(key, name)
    return rows, routes, observed, receipt, [unique[key] for key in sorted(unique)[:2]]


def plant_pose(row):
    for slot, kind, x, y in wide.inventories(row):
        if kind == 13 and x == 1352:
            i = 0x4ac + 4*slot + 4
            return dict(y=y, slot=slot, box=list(row[i:i+4]), player_box=list(row[0x4ac:0x4b0]),
                        timer=row[0x78a+slot], phase=row[0xa0+slot], frame_counter=row[9])
    return None


def advance_source(movie, reference, tall_rows, tall_plans, selected):
    if not selected:
        return {}, None
    plans = {}
    start_of = {}
    for tall, (hold, turn) in product(selected, ((7, False), (8, True), (9, False))):
        name = f'{tall}-source-a{hold}-left{int(turn)}'
        plans[name] = tall_plans[tall][0]+((7115, hold),), ((7114, 7114, '.L......'),) if turn else ()
        start_of[name] = tall, turn
    rows, receipt = batch('source', movie, DEADLINE, plans, reference, 10_000)
    observed = {}
    for name, tape in rows.items():
        tall, turn = start_of[name]
        assert all(tape[f] == tall_rows[tall][f] for f in range(FIRST, 7114))
        assert fresh(tape[7114], 64, 1248, 1280) and tape[7115][0x1d] == 1
        if turn:
            assert tape[7114][0x33] == 2
        floor = first_support(tape, 7148, 128, 1344, 1376)
        injury = next((f for f, row in tape.items() if f >= 7115 and not carry.live(row)), None)
        observed[name] = dict(floor=floor, engine_change=injury,
                              points={f: dict(window.observation(f, tape[f]), engine=tape[f][0x0e],
                                              plant=plant_pose(tape[f]))
                                      for f in sorted({f for f in (7149, FLOOR, 7155, 7159, DEADLINE, injury, floor)
                                                       if f is not None})})
    return observed, receipt


def run():
    movie, reference, _, proof = authenticate()
    near_rows, near_plans, near, near_receipts, near_picked = advance_near(movie, reference)
    tall_rows, tall_plans, tall, tall_receipt, tall_picked = advance_tall(movie, reference, near_rows, near_plans, near_picked)
    observed, source_receipt = advance_source(movie, reference, tall_rows, tall_plans, tall_picked)
    return dict(authenticated=proof, near=near, near_receipts=near_receipts, selected_near=near_picked,
                tall=tall, tall_receipt=tall_receipt, selected_tall=tall_picked,
                source=observed, source_receipt=source_receipt,
                cap_ceiling={f: projected_x(f)/16 for f in (7073, 7112, 7150, FLOOR, 7159, DEADLINE)})


def tabulate(report):
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(('case', 'stage', 'support_frame', 'x', 'y', 'raw', 'camera', 'plant', 'engine_change'))
    for group, stage, date in (('near', 'near', 'near'), ('tall', 'tall', 'tall'), ('source', 'source', 'floor')):
        for name, result in report[group].items():
            f = result[date]
            data = result.get('contacts') or result.get('contact')
            if group == 'source' and f:
                data = result['points'][f]
            row = [data[k] if data else None for k in ('x', 'y', 'speed', 'camera')]
            writer.writerow((name, stage, f, *row, result.get('plant'), result.get('engine_change')))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', action='store_true')
    args = parser.parse_args()
    report = run()
    if args.csv:
        tabulate(report)
    else:
        report['near'] = {name: row for name, row in report['near'].items()
                          if row['near'] or name in ('control', 'short-7043-a1', 'short-7043-a1-restart7064')}
        report['tall'] = {name: row for name, row in report['tall'].items() if row['tall']}
        print(json.dumps(report, indent=2))
