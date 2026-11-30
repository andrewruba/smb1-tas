#!/usr/bin/env python3
"""Compare stock NES lift arcs and carry qualifying controller input forward."""

import argparse
import csv
from collections import Counter
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
EXPS = HERE.parent
OUT = EXPS.parent / 'local/experiments/E608'
audit = spec_from_file_location('e604_transfer', EXPS / 'E604-four-two-earlier-wide-vine-transfer/transfer.py')
transfer = module_from_spec(audit)
audit.loader.exec_module(transfer)
wide, carry, source, room, facing = transfer.wide, transfer.carry, transfer.source, transfer.room, transfer.facing
START, PLANT = 7000, 7070
CAP, GAP = 40, 133


def lift_slot(row):
    for slot, kind, x, y in wide.inventories(row):
        if (kind, x, y) == (39, 940, row[0xce] + 32) and row[0x3a2 + slot] == slot:
            return slot
    return None


def lift_ready(row):
    return (source.ground(row, row[0xce]) and row[0x57] == CAP and wide.gap(row) == GAP
            and not row[0x0d] & 128 and lift_slot(row) is not None)


def observation(date, row):
    fields = ('frame', 'x', 'y', 'camera', 'separation', 'state', 'speed', 'y_speed',
              'force', 'facing', 'timer', 'scroll', 'destination')
    pose = carry.pose(date, row)
    return dict({key: pose[key] for key in fields}, y_fraction=row[0x416], y_force=row[0x433],
                vine=source.vine(row), source_plant=source.source_plant(row))


def authenticate():
    movie, incumbent, _, receipts = transfer.authenticated()
    archive = OUT.parent / 'E288/wide'
    donor = wide.E286 / 'candidates/wider-shelf-force.fm2'
    earlier, digest = carry.pin_samples(donor, archive)
    reported = carry.load(wide.E559 / 'evidence.json')['controls']['original_wide_trace_sha256']
    assert digest == reported
    pads = room.pads(movie)
    donor_pads = room.pads(donor)
    assert all(pads[date] == donor_pads[date] for date in range(6843, 7005))
    assert room.motion(earlier[7004]) == room.motion(incumbent[7004])
    assert [date for date in range(6988, 7005) if lift_ready(earlier[date])] == list(range(6992, 7005))
    for date in (*range(7001, 7005), *range(7007, 7011)):
        assert lift_ready(earlier[date - 1] if date <= 7004 else incumbent[date - 1])
    assert source.vine(incumbent[7025]) and not source.vine(incumbent[7024])
    assert incumbent[7068][0x10] and incumbent[7068][0x17] == 47 and not source.source_plant(incumbent[7068])

    previous = transfer.OUT / 'earlier-lift'
    prior_summary = carry.load(transfer.HERE / 'evidence.json')['lift']['receipt']
    receipt = carry.load(previous / 'run.json')
    prior_trace = carry.digest(previous / 'trace.csv')
    assert receipt['status'] == 'complete' and prior_trace == prior_summary['trace_sha256']
    assert prior_trace == receipt['outputs_sha256']['trace.csv']
    previous_controls = {name: {} for name in ('lift-7006-a9', 'lift-7006-a10')}
    for name, date, row in carry.observed(previous):
        if name in previous_controls:
            previous_controls[name][date] = row
    a9, a10 = previous_controls.values()
    assert a9[7025][0x9f] == 2 and a10[7023][0x785] == 16 and a10[7023][0xce] == 71
    return movie, earlier, incumbent, previous_controls, dict(
        early_movie_sha256=carry.digest(donor), early_trace_sha256=digest, previous_lift_trace_sha256=prior_trace,
        incumbent=receipts['incumbent'], left_floor=receipts['left_floor'],
        early_board=observation(6992, earlier[6992]),
        source_plant_gate=observation(7068, incumbent[7068]))


def recipe_name(date, hold):
    return f'lift-{date}-a{hold}'


def lift(movie, earlier, incumbent, previous):
    edges = {recipe_name(date, hold): (date, hold)
             for date, hold in [*product(range(7001, 7005), range(6, 14)),
                                *product(range(7007, 7012), (14, 16, 20, 24)),
                                (7006, 9), (7006, 10), (7010, 10)]}
    plans = {name: carry.route(START, PLANT, [edge]) for name, edge in edges.items()}
    room.OUT = OUT
    tapes, receipt = room.batch('lift-window', movie, START, PLANT, plans, incumbent, 15_000, True)
    assert all(room.motion(tapes['lift-7010-a10'][date]) == room.motion(earlier[date])
               for date in range(START, 7005))
    for name, rows in previous.items():
        assert all(tapes[name][date] == row for date, row in rows.items())
    parent = tapes['lift-7010-a10']
    assert all(parent[date] == incumbent[date] for date in range(7004, 7054))
    assert all(parent[date][0x10] and parent[date][0x17] == 47 and not source.source_plant(parent[date])
               for date in range(7068, PLANT + 1))
    report = {}
    for name, tape in tapes.items():
        date, held = edges[name]
        assert lift_ready(tape[date - 1]) and all(tape[f] == parent[f] for f in range(START, min(date, 7010)))
        assert (tape[date][0x1d], tape[date][0x708], tape[date][0x754]) == (1, tape[date-1][0xce], 1)
        first_vine = next((f for f, r in tape.items() if source.vine(r)), None)
        first_dry = next((f for f, r in tape.items() if f >= 7040 and wide.footing(r, 176, 1072, 1152)), None)
        first_stop = next((f for f, r in tape.items() if r[0x785] == 16 and r[0x57] == 0), None)
        plant = next((f for f, r in tape.items() if source.source_plant(r)), None)
        paced = all(carry.live(r) and carry.x16(r) == carry.x16(parent[f]) and r[0x57] == CAP and wide.gap(r) == GAP
                    for f, r in tape.items())
        dates = (date - 1, 7023, 7025, first_vine, first_dry, first_stop, plant, 7052, 7053, 7068, PLANT)
        distinct = sorted({f for f in dates if f is not None})
        report[name] = dict(jump=date, hold=held, vine=first_vine, shore=first_dry, stop=first_stop, plant=plant,
                            capped=paced, allocation=wide.inventories(tape[7068]),
                            points={f: observation(f, tape[f]) for f in distinct})
    return tapes, report, source.trimmed(receipt)


def qualifies(notes, tape, parent):
    if not notes['capped'] or notes['shore'] is None or notes['plant']:
        return False
    if notes['vine'] and notes['shore'] <= 7052:
        return True
    return (notes['shore'] <= 7054
            and (notes['vine'] != 7025 or tape[7053][0x705] != parent[7053][0x705])
            and (notes['shore'] < 7053 or tape[7053][0x705] != parent[7053][0x705]))


def run():
    movie, earlier, incumbent, previous, proof = authenticate()
    tapes, report, receipt = lift(movie, earlier, incumbent, previous)
    parent = tapes['lift-7010-a10']
    candidates = [name for name, notes in report.items()
                  if name != 'lift-7010-a10' and qualifies(notes, tapes[name], parent)]
    return report, compact(proof, report, receipt, candidates)


def compact(proof, report, receipt, candidates):
    controls = carry.load(transfer.E602 / 'evidence.json')
    left = controls['dry_brakes']['prepare-0-east-coast0']['minimum']['gate']
    counter = Counter((d['capped'], d['vine'] is not None, d['plant'] is not None)
                      for d in report.values())
    representatives = ('lift-7001-a6', 'lift-7001-a11', 'lift-7001-a12', 'lift-7004-a10',
                       'lift-7006-a9', 'lift-7006-a10', 'lift-7007-a14', 'lift-7010-a14',
                       'lift-7011-a14', 'lift-7010-a10')
    witnesses = {}
    for name in representatives:
        detail = report[name]
        dates = {7023, 7025, 7068, detail['shore'], detail['stop']}
        witnesses[name] = dict(detail, points={f: r for f, r in detail['points'].items() if f in dates})
    return dict(authenticated=proof, lift=receipt,
                counts=[dict(cap=cap, vine=vine, plant=plant, trials=counter[cap, vine, plant])
                        for cap, vine, plant in sorted(counter)], representatives=witnesses,
                qualifying_source_roots=candidates, incumbent_7160=controls['pinned']['points']['7160'],
                incumbent_7161=controls['pinned']['latch'], incumbent_7160_minimum_extra=left)


def tabulate(report):
    writer = csv.writer(sys.stdout, lineterminator='\n')
    writer.writerow(('date', 'a_hold', 'vine', 'dry_shore', 'stop', 'first_source_plant', 'cap_and_gap_133',
                     'x_7023', 'y_7023', 'raw_7023', 'x_7025', 'y_7025', 'vy_7025'))
    for d in report.values():
        rows = d['points']
        side, head = rows[7023], rows[7025]
        writer.writerow((d['jump'], d['hold'], d['vine'], d['shore'], d['stop'], d['plant'], d['capped'],
                         side['x'], side['y'], side['speed'], head['x'], head['y'], head['y_speed']))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', action='store_true')
    args = parser.parse_args()
    report, summary = run()
    if args.csv:
        tabulate(report)
    else:
        print(json.dumps(summary, indent=2))
