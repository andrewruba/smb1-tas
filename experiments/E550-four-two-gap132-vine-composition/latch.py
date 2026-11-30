#!/usr/bin/env python3
"""Verify the actual source from the gap-132 vine composition."""

from importlib.util import module_from_spec, spec_from_file_location
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXP = HERE.parent
OUT = ROOT / "local/experiments/E550"
NEAR, LIMIT, ROOM = 7158, 7168, 7248
VERIFY = EXP / "E105-eight-four-nearer-fish/verify.py"

sys.path.insert(0, str(EXP / "E289-four-two-wide-source-brake"))
import brake

spec = spec_from_file_location("e550_carry", EXP / "E320-four-two-fast-release-source/carry.py")
carry = module_from_spec(spec)
spec.loader.exec_module(carry)


def original_start(movie, name, first, last):
    for platform in ("offscreen", "minimal"):
        folder = OUT / f"fceux-{name}-{platform}"
        if not folder.exists():
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                            "--start", str(first), "--end", str(last)], cwd=ROOT, check=False,
                           env=dict(os.environ, QT_QPA_PLATFORM=platform, SDL_VIDEODRIVER="dummy"), stdout=sys.stderr)
        marked = folder / "validation.json"
        if marked.is_file() and carry.load(marked)["status"] == "complete":
            return carry.pin_samples(movie, folder)
    raise RuntimeError(f"No completed original-start replay for {name}")


def write(movie, changes, result):
    _, lines, indices, source = carry.fm2.read_movie(movie)
    edits = [dict(frame=f, length=1, buttons=pad) for f, pad in changes.items()]
    data = carry.fm2.edited_movie(lines, indices, {"edits": edits})
    result.write_bytes(data)
    after = carry.fm2.read_movie(result)[3]
    assert len(source) == len(after)
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(source, after))
    return result


def setup():
    proof = carry.load(HERE / "evidence.json")["pinned"]
    original_movie = HERE / proof["movie"]
    root, sha = carry.pin_samples(original_movie, OUT / "fceux-gap132-vine-source")
    assert (carry.digest(original_movie), sha) == (proof["movie_sha256"], proof["trace_sha256"])
    donor_dir = EXP / "E549-four-two-gap132-earlier-running-hop"
    donor_proof = carry.load(donor_dir / "evidence.json")["native"]["pinned"]
    donor = donor_dir / donor_proof["movie"]
    donor_rows, donor_sha = carry.pin_samples(donor, OUT.parent / "E549/fceux-earlier-wide-running")
    assert (carry.digest(donor), donor_sha) == (donor_proof["movie_sha256"], donor_proof["trace_sha256"])
    _, donor_lines, donor_indices, donor_inputs = carry.fm2.read_movie(donor)
    changes = {f: donor_lines[donor_indices[f-1]].split(b"|")[2].decode("ascii") for f in range(6945, 6965)}
    combined = write(original_movie, changes, OUT / "gap132-combined-vine-source.fm2")
    assert carry.fm2.read_movie(combined)[3][6944:6964] == donor_inputs[6944:6964]
    rows, combined_sha = original_start(combined, "combined-vine-source", 6944, max(root))
    assert all(rows[f] == donor_rows[f] for f in range(6944, 6987))
    assert all(carry.x16(rows[f]) == carry.x16(root[f])+5 and rows[f][0x57] == 40
               and carry.x16(rows[f])//16-carry.camera(rows[f]) == 132 for f in range(7006, 7164))
    assert rows[7031][0x398] and rows[7031][0x1b] == 47
    assert all(not source_plant(rows[f]) for f in range(7031, 7175))
    variants = {"vine": (original_movie, root), "faster-vine": (combined, rows)}
    return variants, dict(movie_sha256=carry.digest(combined), trace_sha256=combined_sha,
                          inputs=changes, e549_matched=43, check_points=[carry.pose(f, rows[f])
                          for f in (6964, 7006, 7031, 7054, 7067, 7108, 7157, 7158, 7160, 7163)])


def source_plant(ram):
    return any(ram[0x0f+i] and ram[0x16+i] == 13 and ram[0x6e+i]*256+ram[0x87+i] == 1352 for i in range(6))


def floor(row):
    x = carry.x16(row)
    return (carry.live(row) and row[0x1d] == 0 and row[0xce] == 128 and x >= 1332*16
            and row[0x490] == 255 and not row[0x785] and row[0x750:0x752] == bytes((47, 0))
            and x//16-carry.camera(row) == 132 and not source_plant(row))


def scan(rows):
    first = next((f for f in range(NEAR-3, LIMIT+1) if floor(rows[f])), None)
    if first is None:
        return None
    for f in range(first+1, min(first+4, LIMIT)):
        before, after = rows[f-1], rows[f]
        assert floor(before) and floor(after)
        args = brake.input_class(after[0x6fc], True, True)
        movement = brake.step(brake.movement(before), *args)
        assert movement == brake.movement(after)
        assert carry.x16(after) == carry.x16(before) + movement[0]
        assert carry.camera(after) == carry.x16(after)//16 - 132
    brake.BRANCH, brake.DEADLINE, brake.MAX_EXTRA = first, LIMIT, 0
    report = brake.scan(rows)
    assert report["evaluations"] <= 1_500_000
    return dict(start=carry.pose(first, rows[first]), **report)


def replay(name, movie, rows, report):
    lead = report["leaders"][0]
    f, start = lead["frame"], report["start"]["frame"]
    changes = dict(enumerate(lead["pads"], start+1))
    planned = write(movie, changes, OUT / f"{name}-source-{f}.fm2")
    pinned, sha = original_start(planned, f"{name}-entry", start, ROOM)
    assert pinned[start] == rows[start]
    actual = pinned[f]
    assert actual[0x0e] == 3 and (carry.x16(actual)/16, carry.camera(actual), actual[0x6ff]) == (
        lead["x"], lead["camera"], 0)
    assert all(ram[0x750:0x752] == bytes((47, 0)) and carry.camera(ram) == lead["camera"]
               for date, ram in pinned.items() if f <= date <= f+48)
    entered = next(date for date, ram in pinned.items() if date > f and carry.live(ram)
                   and carry.camera(ram) == 0 and ram[0x750:0x752] == bytes((47, 0)))
    return planned, dict(latch=f, verified_source=carry.pose(f, actual), intended_room=entered,
                         movie_sha256=carry.digest(planned), trace_sha256=sha)


def run():
    variants, composition = setup()
    checks, attempts = {name: scan(rows) for name, (_, rows) in variants.items()}, {}
    assert sum(check["evaluations"] for check in checks.values() if check) <= 1_500_000
    for name, (movie, rows) in variants.items():
        report = checks[name]
        if report and report["leaders"]:
            attempts[name] = replay(name, movie, rows, report)
    result = dict(composition=composition, checks=checks, attempts={key: v[1] for key, v in attempts.items()})
    if attempts:
        name = min(attempts, key=lambda key: (attempts[key][1]["latch"], -attempts[key][1]["verified_source"]["x"],
                                              checks[key]["start"]["frame"]))
        movie, proof = attempts[name]
        kept = HERE / "candidates/gap132-vine-intended-source.fm2"
        shutil.copyfile(movie, kept)
        result["retained"] = dict(case=name, movie=kept.relative_to(HERE).as_posix(), **proof)
    return result


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
