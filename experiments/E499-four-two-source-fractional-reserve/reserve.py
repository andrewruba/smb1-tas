#!/usr/bin/env python3
"""Check source-pipe contact geometry and fractional pace in stock NES 4-2."""

from collections import Counter
from itertools import product
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "E450-four-two-plant-free-source-camera-hold"))
import contact


carry, recovery = contact.carry, contact.recovery
E494 = HERE.parent / "E494-four-two-gap-122-contact-window"
E495 = HERE.parent / "E495-four-two-gap-122-vine"
E498 = HERE.parent / "E498-four-two-source-deep-foot-return"
FIRST, LAST, GAP = 7142, 7160, 122
LIMIT, CAMERA, CAP = 12_000_000, 1216, 40
COLUMNS = tuple(range(1264, 1409, 16))
HEIGHTS = tuple(range(32, 225, 16))


def terrain(ram):
    return {(x, y): recovery.audit.tile(ram, x, y) for x, y in product(COLUMNS, HEIGHTS)}


def pinned():
    routes = {}
    proofs = {}
    for path, folder, filename, stage in (
        (E495, "fceux-plant-free-cap", "plant-free-cap.fm2", "cap"),
        (E498, "fceux-source-rehop", "deep-foot-return.fm2", "rehop"),
    ):
        movie = path / "candidates" / filename
        rows, sha = carry.pin_samples(movie, carry.LOCAL / path.name[:4] / folder)
        proof = carry.load(path / "evidence.json")["pinned"]
        assert (sha, carry.digest(movie)) == (proof["trace_sha256"], proof["movie_sha256"])
        routes[stage] = rows
        proofs[stage] = dict(trace_sha256=sha, movie_sha256=proof["movie_sha256"])
    return routes, proofs


def check_controls(routes):
    source_hashes = {name: carry.digest(recovery.audit.GAME_DIR / name) for name in recovery.audit.GAME_SOURCE}
    assert source_hashes == recovery.audit.GAME_SOURCE
    tiles = terrain(routes["cap"][FIRST])
    assert [tiles[x, 160] for x in (1328, 1344, 1360, 1376)] == [0, 0x10, 0x11, 0]
    assert all(not tiles[x, y] for x, y in product(range(1312, 1392, 16), range(48, 160, 16)))
    resolved = recovery.collision_model(tiles)
    stats = {}
    for name, trace in routes.items():
        start = max(FIRST, min(trace))
        followed = []
        for f in range(start, LAST+1):
            ram = trace[f]
            assert carry.live(ram) and ram[0x754] == 1 and not ram[0x723] and not ram[0x3A1]
            for i in range(6):
                if ram[0x0F+i]:
                    enemy_x = 256*ram[0x6E+i] + ram[0x87+i]
                    assert enemy_x < 1300 or enemy_x > 1400
            assert all(recovery.audit.tile(ram, x, y) == tiles[x, y]
                       for x, y in product(range(1312, 1392, 16), HEIGHTS))
            if f > start:
                followed.append(recovery.check_pair(trace[f-1], ram, resolved))
        stats[name] = dict(matched=len(followed), west=sum(s == -1 for s, _ in followed),
                           east=sum(s == 1 for s, _ in followed))
    return resolved, tiles, dict(game_source=source_hashes, comparisons=stats)


def roots(controls, tiles):
    normal = recovery.state(controls["cap"][FIRST])
    assert normal[:5] == (21215, 1203, 40, 1, 0)
    origins = {normal: "E495-cap"}
    proof = carry.load(E494 / "evidence.json")
    toolchain = carry.load(ROOT / "toolchain.json")
    rom = toolchain["baseline"]["rom_file_sha256"]
    runner_sha = carry.digest(ROOT / toolchain["nesl"]["executable_path"])
    traces = {}
    for key in ("duration", "rehop"):
        expected = proof[key]["receipt"]
        archive = carry.LOCAL / "E494" / expected["batch"]
        trace = archive / "trace.csv"
        receipt = carry.load(archive / "run.json")
        assert carry.digest(trace) == expected["trace_sha256"] == receipt["outputs_sha256"][trace.name]
        assert receipt["status"] == "complete" and receipt["hashes_sha256"]["rom"] == rom
        assert receipt["hashes_sha256"]["movie"] == proof["control"]["movie_sha256"]
        assert receipt["hashes_sha256"]["runner"] == runner_sha
        viable = 0
        for name, date, ram in carry.observed(archive):
            if date != FIRST or not carry.live(ram) or ram[0x750:0x752] != bytes((47, 0)):
                continue
            identity = carry.x16(ram), carry.camera(ram), ram[0x57], ram[0x45], ram[0x785]
            if identity != normal[:5]:
                continue
            assert ram[0x490] == 255 and not ram[0x723] and not ram[0x3A1]
            assert all(recovery.audit.tile(ram, x, y) == tiles[x, y]
                       for x, y in product(range(1312, 1392, 16), HEIGHTS))
            origins.setdefault(recovery.state(ram), name)
            viable += 1
        traces[key] = dict(native=expected["trials"], cap_at_first=viable, trace_sha256=expected["trace_sha256"])
    return origins, traces


def compare(origins, resolve, dx):
    # Preserve whole camera separation when the position crosses a pixel.
    start = {(x+dx, (x+dx)//16-GAP, raw, moving, timer, vertical): name
             for (x, _, raw, moving, timer, vertical), name in origins.items()}
    recovery.FIRST, recovery.LAST, recovery.MAX_ADVANCES = FIRST, LAST, LIMIT
    recovery.future_reach = contact.foot_reach
    result = recovery.screen(start, resolve)
    qualifying = result.pop("qualifying")
    return result | {"terminal_mouth_poses": len(qualifying), "first_mouth": qualifying[0] if qualifying else None}


def run():
    controls, validation = pinned()
    resolve, tiles, audit = check_controls(controls)
    origins, traces = roots(controls, tiles)
    return dict(controls=validation | audit, archives=traces, distinct_origins=len(origins),
                initial_y_histogram=dict(sorted(Counter(k[-1][0] for k in origins).items())),
                offset_x16={dx: compare(origins, resolve, dx) for dx in (0, 1, 9, 17)})


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
