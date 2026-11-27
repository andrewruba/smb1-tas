#!/usr/bin/env python3
"""Check the completed flag-contact beam and rebuild its compact evidence."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path

from contact import HERE, LOCAL, PARENTS, PLAN, ROOT, lua_value, read_movie


SOURCE = LOCAL / "contact-001"
EVIDENCE = HERE / "contact-evidence.json"
E047 = ROOT / "experiments/E047-flag-moving-direction"
E047_PILOT = ROOT / "local/experiments/E047/pilot-001"
E047_FINISH = ROOT / "local/experiments/E047/fceux-finish-001"
MOVEMENT = (0x03, 0x1D, 0x33, 0x45, 0x57, 0x86, 0x9F, 0xCE, 0x400, 0x416,
            0x433, 0x479, 0x490, 0x700, 0x702, 0x703, 0x705, 0x709, 0x70A, 0x70F,
            0x71A, 0x71C, 0x723, 0x77F, 0x785, 0x7F8, 0x7F9, 0x7FA)


def digest(path):
    fingerprint = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            fingerprint.update(chunk)
    return fingerprint.hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def read_ram(value):
    result = bytes.fromhex(value)
    assert len(result) == 2048
    return result


def movement(frame, ram):
    return frame, bytes(ram[address] for address in MOVEMENT)


def in_section(ram):
    return (ram[0x75F], ram[0x75C], ram[0x770], ram[0x772], ram[0x74E],
            ram[0x750], ram[0x751], ram[0xB5]) == (0, 0, 1, 3, 1, 194, 0, 1)


def position(ram):
    return ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256


def display_clock(ram):
    hundreds, tens, units = ram[0x7F8:0x7FB]
    assert max(hundreds, tens, units) < 10
    return 100 * hundreds + 10 * tens + units


def exact_inputs(plan):
    common, branch, last = (plan[name] for name in ("common", "branch", "last"))
    for name, expected in plan["files_sha256"].items():
        assert digest(ROOT / name) == expected, name
    _, _, _, baseline = read_movie(PARENTS["stock"][0])
    seeds = {}
    for seed in plan["seeds"]:
        raw, _, _, rows = read_movie(ROOT / seed["path"])
        assert sha256(raw).hexdigest() == seed["sha256"]
        assert len(rows) == len(baseline) and rows[:common] == baseline[:common]
        assert all((row[0], row[2]) == (parent[0], parent[2]) for row, parent in zip(rows, baseline))
        assert not any(row[0] for row in rows[common:last])
        assert all(row[1] in plan["actions"] for row in rows[branch:last])
        assert seed["id"] not in seeds
        seeds[seed["id"]] = {
            "id": seed["id"], "branch_ram_hex": seed["branch_ram_hex"],
            "masks": {frame: rows[frame - 1][1] for frame in range(common + 1, last + 1)},
        }
    rom = ROOT / read_json(ROOT / "toolchain.json")["baseline"]["local_rom_path"]
    keys = ("common", "branch", "last", "width", "actions", "max_expansions")
    job = {key: plan[key] for key in keys}
    job.update(rom=str(rom), out=str(SOURCE.resolve()), inputs=baseline[:last], seeds=list(seeds.values()))
    assert (SOURCE / "job.lua").read_text() == "return " + lua_value(job) + "\n"
    return seeds


def archived_points(seeds, branch):
    selected = defaultdict(dict)
    for seed in seeds:
        parent, episode = seed.split("-", 1)
        selected[parent][episode] = seed
    points = {}
    for parent, episodes in selected.items():
        path = LOCAL / f"stair-{parent}-001/trace.csv"
        with path.open() as stream:
            for row in csv.DictReader(stream):
                if row["episode_id"] in episodes and int(row["frame"]) >= branch:
                    key = (episodes[row["episode_id"]], int(row["frame"]))
                    assert key not in points
                    points[key] = read_ram(row["ram_hex"])
    for seed, definition in seeds.items():
        assert points[seed, branch] == read_ram(definition["branch_ram_hex"])
    return points


def check_layers(plan, seeds, archive):
    branch, last = plan["branch"], plan["last"]
    width, actions = plan["width"], len(plan["actions"])
    layers = {}
    expected = iter((seed, frame) for seed in seeds for frame in range(branch + 1, last + 1))
    with (SOURCE / "layers.csv").open() as stream:
        for row in csv.DictReader(stream):
            seed, frame = row.pop("seed"), int(row.pop("frame"))
            assert (seed, frame) == next(expected)
            values = {key: int(value) for key, value in row.items()}
            previous = layers.get((seed, frame - 1))
            assert values["parents"] == (previous["retained"] if previous else 1)
            assert values["expanded"] == values["parents"] * actions
            assert values["expanded"] == sum(values[key] for key in ("active", "engine4", "engine5", "other"))
            assert all(value >= 0 for value in values.values())
            assert values["unique"] <= values["active"]
            assert values["retained"] == min(width, values["unique"])
            assert 0 <= values["protected"] <= min(1, values["retained"])
            if (seed, frame) in archive:
                ram = archive[seed, frame]
                assert values["protected"] == int(in_section(ram) and ram[0x0E] == 8)
            layers[seed, frame] = values
    assert next(expected, None) is None
    return layers


def read_grabs(plan, seeds, layers, archive):
    branch = plan["branch"]
    actions = set(plan["actions"])
    grabs = {}
    counts = Counter()
    for row in csv.DictReader((SOURCE / "grabs.csv").read_text().splitlines()):
        seed, frame = row["seed"], int(row["frame"])
        masks = bytes.fromhex(row["masks_hex"])
        ram = read_ram(row["ram_hex"])
        key = (seed, frame, masks)
        assert (seed, frame) in layers and key not in grabs
        assert len(masks) == frame - branch and set(masks) <= actions
        assert in_section(ram) and ram[0x0E] == 5 and ram[0x1D] == 3
        assert ram[0x70F] == ram[0xCE] == int(row["y"])
        assert ram[0x45] == int(row["moving"])
        assert ram[0x400] / 256 == float(row["fraction"])
        assert position(ram) == float(row["x"])
        # nesl uses FM2 display order; SavedJoypadBits uses NES bit order.
        assert ram[0x6FC] == int(f"{masks[-1]:08b}"[::-1], 2)
        grabs[key] = ram
        counts[seed, frame] += 1
    assert all(counts[key] == layer["engine5"] for key, layer in layers.items())

    fixed_grabs = 0
    for seed, definition in seeds.items():
        for frame in range(branch + 1, plan["last"] + 1):
            previous, current = archive.get((seed, frame - 1)), archive.get((seed, frame))
            if previous is None or current is None or previous[0x0E] != 8 or current[0x0E] != 5:
                continue
            path = bytes(definition["masks"][number] for number in range(branch + 1, frame + 1))
            assert grabs[seed, frame, path] == current
            fixed_grabs += 1
    return grabs, fixed_grabs


def near_miss(grabs):
    comparison = read_json(E047 / "evidence/fceux-comparison.json")
    pilot_trace = E047_PILOT / "trace.csv"
    measurement = E047_FINISH / "measurement.json"
    finish_trace = E047_FINISH / "trace.csv"
    pilot_run = E047_PILOT / "run.json"
    assert digest(pilot_run) == comparison["native_run_sha256"]
    assert digest(measurement) == comparison["measurement_sha256"]
    assert digest(pilot_trace) == read_json(pilot_run)["outputs_sha256"]["trace.csv"]
    assert digest(finish_trace) == read_json(measurement)["trace_sha256"]
    with pilot_trace.open() as stream:
        old_grab, = (read_ram(row["ram_hex"]) for row in csv.DictReader(stream)
                     if row["episode_id"] == "phase-six-grab-right" and int(row["frame"]) == 1288)
    with finish_trace.open() as stream:
        walk, = (row for row in csv.DictReader(stream) if int(row["frame"]) == 1413)
    old_walk_x = 256 * int(walk["x_page"]) + int(walk["x"]) + int(walk["x_sub"]) / 256
    same_class = sorted((seed, masks.hex(), sha256(ram).hexdigest())
                        for (seed, frame, masks), ram in grabs.items()
                        if movement(frame, ram) == movement(1288, old_grab))
    return {
        "earlier_castle_sample_frame": 1413,
        "earlier_castle_threshold_x": 3267,
        "E047_castle_sample_x": old_walk_x,
        "E047_shortfall_pixels": 3267 - old_walk_x,
        "E047_grab_frame": 1288,
        "E047_grab_y": old_grab[0xCE],
        "E047_grab_moving": old_grab[0x45],
        "E047_grab_x_fraction": old_grab[0x400] / 256,
        "E047_grab_clock": display_clock(old_grab),
        "E047_native_trace_sha256": digest(pilot_trace),
        "E047_fceux_trace_sha256": digest(finish_trace),
        "matched_movement_fields": len(MOVEMENT),
        "matching_contact_rows": [dict(seed=seed, masks_hex=masks, ram_sha256=ram)
                                  for seed, masks, ram in same_class],
    }


def collect():
    plan = read_json(PLAN)
    run = read_json(SOURCE / "run.json")
    assert run["status"] == "complete" and run["definition_sha256"] == digest(PLAN)
    assert run["job_sha256"] == digest(SOURCE / "job.lua")
    assert run["outputs_sha256"] == {path.name: digest(path) for path in sorted(SOURCE.iterdir())
                                     if path.is_file() and path.name != "run.json"}
    seeds = exact_inputs(plan)
    archive = archived_points(seeds, plan["branch"])
    layers = check_layers(plan, seeds, archive)
    grabs, fixed_grabs = read_grabs(plan, seeds, layers, archive)

    counter = run["counters"]
    expected = {key: sum(layer[key] for layer in layers.values())
                for key in ("expanded", "engine4", "engine5")}
    assert expected["expanded"] <= plan["max_expansions"] == len(seeds) * (plan["last"] - plan["branch"]) * plan["width"] * len(plan["actions"])
    repeats = len(seeds) * (plan["last"] - plan["common"])
    expected.update(seeds=len(seeds), controls=len(seeds), compared_frames=repeats,
                    updates=plan["common"] + 2 * repeats + expected["expanded"])
    assert counter == expected
    complete = dict(line.split("=", 1) for line in (SOURCE / "complete.txt").read_text().splitlines())
    assert complete == {"status": "ok", **{key: str(value) for key, value in counter.items()}}
    assert (SOURCE / "runner.log").read_text() == f"E080 flag contact search complete: {counter['expanded']} expansions\n"

    by_frame = defaultdict(list)
    for (_, frame, _), ram in grabs.items():
        by_frame[frame].append(ram)
    frames = [dict(frame=frame, direct_grabs=len(rows), distinct_ram=len(set(rows)),
                   movement_classes=len({movement(frame, ram) for ram in rows}),
                   clocks=sorted({display_clock(ram) for ram in rows}),
                   moving_direction_1=sum(ram[0x45] == 1 for ram in rows),
                   moving_direction_2=sum(ram[0x45] == 2 for ram in rows),
                   max_x_fraction=max(ram[0x400] for ram in rows) / 256)
              for frame, rows in sorted(by_frame.items())]
    earliest = min(by_frame)
    later = [(frame, ram) for (_, frame, _), ram in grabs.items() if frame > earliest]
    return {
        "schema_version": 1,
        "scope": "Bounded native flag-contact search through frame 1293. No 1-2 or full-run timing is included.",
        "definition_sha256": digest(PLAN),
        "run_sha256": digest(SOURCE / "run.json"),
        "source": run["source"],
        "outputs_sha256": run["outputs_sha256"],
        "bounds": {key: plan[key] for key in ("common", "branch", "last", "width", "max_expansions")},
        "counters": counter,
        "layers": len(layers),
        "archived_exact_seed_grabs_matched": fixed_grabs,
        "direct_grab_heights": sorted({ram[0xCE] for ram in grabs.values()}),
        "direct_grabs_at_y165_through_167": sum(165 <= ram[0xCE] <= 167 for ram in grabs.values()),
        "distinct_direct_grab_ram": len(set(grabs.values())),
        "movement_class_addresses": [f"0x{address:04x}" for address in MOVEMENT],
        "movement_classes": len({movement(frame, ram) for (_, frame, _), ram in grabs.items()}),
        "direct_grabs_by_frame": frames,
        "later_grabs": dict(after_frame=earliest, count=len(later),
                            movement_classes=len({movement(frame, ram) for frame, ram in later}),
                            clocks=sorted({display_clock(ram) for _, ram in later}),
                            moving_directions=sorted({ram[0x45] for _, ram in later})),
        "near_miss_comparison": near_miss(grabs),
    }


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate contact-evidence.json")
    args = parser.parse_args()
    rendered = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        EVIDENCE.write_text(rendered)
    else:
        assert EVIDENCE.read_text() == rendered, "Retained contact evidence differs"
    print("E080 native flag-contact evidence verified.")
