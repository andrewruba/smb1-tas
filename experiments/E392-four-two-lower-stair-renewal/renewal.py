#!/usr/bin/env python3
"""Bound first ordinary contacts and repeated jumps on the stock 4-2 staircase."""

import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
INGRESS = ROOT / "experiments/E391-four-two-lower-stair-ingress"
spec = importlib.util.spec_from_file_location("lower_renewal_ingress", INGRESS / "ingress.py")
ingress = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ingress)
model, P = ingress.alternate, ingress.P
HEIGHTS = (48, 64, 80, 96, 112)


def load(path):
    return json.loads(path.read_text())


def setup():
    direct = ingress.direct
    tools = load(ROOT / "toolchain.json")
    game = tools["game_disassembly"]["verification"]
    digest = direct.carry.digest
    rom = tools["baseline"]["rom_file_sha256"]
    assert game["status"] == "byte_identical" and game["reference_rom_sha256"] == rom
    assert digest(ROOT / tools["baseline"]["local_rom_path"]) == rom
    assert digest(ROOT / game["generated_rom_path"]) == rom
    source_file = direct.lower.SOURCE
    source_hash = digest(source_file)
    assert game["source_files_sha256"]["src/prg.asm"] == source_hash

    _, controls = direct.controls()
    previous = load(INGRESS / "evidence.json")
    assert load(ingress.LOWER / "evidence.json")["controls"]["source_sha256"] == source_hash
    assert previous["status"] == "stationary continuation"
    assert json.loads(json.dumps(controls)) == previous["verified_E377"]
    assert ingress.native_y80() == previous["native_Y80"]
    terrain = model.lip.stairs.setup_terrain()
    assert terrain == previous["terrain_sha256"]
    model.stair = direct.stair

    upper = {int(y): round(x * P) for y, x in previous["continuation"][0]["grants"].items()}
    assert all(row["completed"] == 99 for row in previous["ingress"] + previous["continuation"][0]["groups"])
    grants = dict(upper)
    for height, next_step in direct.STAIR_HEIGHTS:
        model.FOOT[height] = (next_step - 28) * P
        model.SIDE[height] = (next_step - 13) * P
        grants[height] = (next_step - 2) * P - 1
        assert model.FOOT[height] - 40 * model.DEPTH > model.WEST
    anchors = dict(Y80=previous["native_Y80"], Y96=controls["retimed_y96"], E310=controls["pilot_supports"])
    return grants, upper, dict(rom_sha256=rom, source_sha256=source_hash, terrain_sha256=terrain, anchors=anchors)


def translated_shapes():
    checks = 0
    for top in HEIGHTS[:-1]:
        floor = model.FOOT[top] // P
        for x in range(floor - 1, floor + 10):
            for y in range(top, top + 21):
                if y < top + 5 and x >= floor:
                    assert model.stair.probes(x, y, True)[:2] == ("support", top)
                elif top + 5 <= y < top + 16:
                    assert (model.stair.probes(x, y, True)[0] == "deep") == (x >= floor)
                elif y >= top + 16:
                    assert model.stair.probes(x, y, True) == ("support", top + 16, 1)
                checks += 1
    return checks


def departures(grants):
    checks = translated_shapes()
    peak = {distance: None for distance in (16, 32, 48, 64)}
    updates = 0
    same = {y: (model.FOOT[y] - 1 + 24) / P for y in HEIGHTS}
    for force, *_ in model.jump.CLASSES:
        for fraction in range(256):
            samples = []
            for age, y, speed in model.vertical(48, 0, force, 0, 0, fraction):
                updates += 1
                assert updates <= 30_000 and speed >= 0
                samples.append((age, y))
                if y >= 112:
                    break
            assert samples[-1][1] in range(112, 117)
            for distance in peak:
                top = 32 + distance
                normal = [age for age, y in samples if top <= y <= top + 4]
                deep = [age for age, y in samples if top + 5 <= y <= top + 15]
                land, _ = next((age, y) for age, y in samples if y >= top + 16)
                assert normal and 0 < len(deep) <= 4
                checks += len(normal) + len(deep) + 1
                assert checks <= 25_000
                # Offsets are measured from the preceding missed foot edge.
                # The first inward deep step loses its west pixel. Subsequent
                # deep feet each gain at most one pixel even at a free reversal.
                direct = -1 + min(24, 2 * land)
                crawl = max(-1 + min(24, 2 * age) - P + (len(deep) - 1 - i) * P
                            for i, age in enumerate(deep))
                pre = max(direct, crawl + 2)
                post = max(-1, direct - P, crawl)
                assert pre < 10 * P
                if peak[distance] is None or post > peak[distance]["offset"]:
                    peak[distance] = dict(offset=post, force=force, fraction=fraction,
                                          age=land, deep=len(deep), pre_side=pre)

    translated = []
    for source in HEIGHTS:
        assert round(same[source] * P) <= grants[source]
        for distance, entry in peak.items():
            target = source + distance
            if target not in grants:
                continue
            x = model.FOOT[target - 16] + entry["offset"]
            assert x <= grants[target]
            translated.append(dict(source=source, target=target, best=x / P,
                                   age=entry["age"], force=entry["force"], fraction=entry["fraction"],
                                   deep=entry["deep"]))
    return dict(vertical=updates, scalar=checks, same_height=same, caps=translated)


def closed(heights, ground_gain):
    proof = ingress.ground_stop(heights, ground_gain)
    for height, row in proof.items():
        if row["closed"]:
            continue
        # A settled right-side mask eliminates positive input. Raw zero
        # can only stay or move west. Negative raw grows by up to two, so
        # the one potentially eastward move starts at -1 and reaches +1.
        inner = model.SIDE[height] + 11 * P
        limit = heights[height]
        band = model.from_x(model.SIDE[height]) & (model.DOMAIN ^ model.from_x(limit + 1))
        right_mask = model.shape(height, True).get(("support", height, 1), 0)
        row["one_raw_pre_side"] = (limit + 1) / P
        row["masked_positive_input"] = not (band & ~right_mask)
        row["closed"] = (row["masked_positive_input"] and limit + 1 < inner
                         and round(row["clear_side_step_stop"] * P) <= limit)
    return proof


def run():
    grants, upper, pins = setup()
    guards = {y: model.SIDE[y] + 11 * P - 3 for y in ingress.LOWER_HEIGHTS}
    assert all(guards[y] == grants[y] - 2 for y in guards)
    cap = guards | upper
    no_jump = departures(cap)
    work = ingress.new_work()
    model.TRANSITIONS = 15_000_000
    groups = ingress.compare(grants, guards, work, 25_000)
    proposed = ingress.extend(groups, cap)
    stops = closed(proposed, 2)
    continuation, further = [], ingress.new_work()
    if any(group["inner"] for group in groups):
        status = "direct inner probe admitted"
    elif any(group["cut"] for group in groups):
        status = "partial lower screen"
    elif any(group["head"] for group in groups):
        status = "head boundary"
    elif not all(row["closed"] for row in stops.values()):
        status = "ground tail remains open"
    elif all(proposed[y] <= grants[y] for y in HEIGHTS):
        status = "stationary"
    else:
        status = "partial expanded closure"
        model.TRANSITIONS = 18_000_000
        for _ in range(2):
            expansions = ingress.compare(proposed, proposed, further, 35_000)
            extended = ingress.extend(expansions, proposed)
            ground = closed(extended, 2)
            continuation.append(dict(grants=ingress.encode(proposed), groups=expansions, ground=ground))
            if any(group["inner"] for group in expansions):
                status = "continued inner probe admitted"
                break
            if any(group["cut"] for group in expansions):
                break
            if any(group["head"] for group in expansions):
                status = "continued head boundary"
                break
            if not all(row["closed"] for row in ground.values()):
                status = "continued ground tail remains open"
                break
            if extended == proposed:
                status = "stationary expanded closure"
                break
            proposed = extended

    print(json.dumps(dict(pins=pins, starts=ingress.encode(grants), lower_guards=ingress.encode(guards),
                          initial=groups, work=work, departures=no_jump, ground=stops, limits=ingress.encode(proposed),
                          continuation=continuation, continuation_work=further, status=status), indent=2))


if __name__ == "__main__":
    run()
