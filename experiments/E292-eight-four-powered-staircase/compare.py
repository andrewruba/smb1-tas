#!/usr/bin/env python3
"""Check the powered castle staircase model against two saved controller movies."""

from hashlib import sha256
import json
from pathlib import Path
import re
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
E125 = ROOT / "experiments/E125-eight-four-stair-departure/model.cpp"
ASM = ROOT / "external/smb1-disassembly/src/prg.asm"
E125_SHA256 = "37adb10b7f38055f32ba6c0ef32c25179433c13b3cb1f4bb3e64b76618f3fdea"
DONORS = {"3665M": ("3665M-001", 64514), "3728M": ("3728M-002", 64472)}
START = (640, 80, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 40, 0, 3, 0)
UPDATES = 40

sys.path.insert(0, str(ROOT / "experiments/E240-eight-four-fire-mario-comparison"))
from catalog import capture, observe_long, room, signed  # noqa: E402
from observe import OUT, checked, digest, load  # noqa: E402


def powered_model():
    """Keep E125's solver and change only movement state and stance probes."""
    assert digest(E125) == E125_SHA256
    source = E125.read_text()
    old_head = """    if (s.y >= 16 && s.vy < 0 && (s.y & 15) >= 4 && solid(px + 8, s.y + 18)) {
        if (roof && s.y + 18 < 48)"""
    powered_head = """    int head_y = s.y + (s.crouched ? 18 : 4);
    if (s.y >= (s.crouched ? 16 : 32) && s.vy < 0 && (s.y & 15) >= 4 && solid(px + 8, head_y)) {
        if (roof && head_y < 48)"""
    old_sides = """        if (solid(px + 2, s.y + 24))
            impede(2);
        else if (solid(px + 13, s.y + 24))
            impede(1);"""
    powered_sides = """        const auto side = [&](int offset) {
            return solid(px + offset, s.y + 24) ||
                   (!s.crouched && s.y >= 32 && solid(px + offset, s.y + 8));
        };
        if (side(2))
            impede(2);
        else if (side(13))
            impede(1);"""
    replacements = (
        ("collision_mask = 3, jumped = 0;", "collision_mask = 3, jumped = 0, crouched = 0;"),
        ("store(k.b, n, s.jumped, 1);", "store(k.b, n, s.jumped, 1);\n    store(k.b, n, s.crouched, 1);"),
        ("s.jumped = load(k.b, n, 1);", "s.jumped = load(k.b, n, 1);\n    s.crouched = load(k.b, n, 1);"),
        ("    bool launch = ground && A && !s.prev;",
         "    if (ground)\n        s.crouched = (pad & 4) && !(pad & 3);\n    bool launch = ground && A && !s.prev;"),
        (old_head, powered_head),
        (old_sides, powered_sides),
        ("s.fall_force >> s.prev >> s.collision_mask;", "s.fall_force >> s.prev >> s.collision_mask >> s.crouched;"),
        ("std::set<tuple<int, int, bool, bool, bool>> seen;", "std::set<tuple<int, int, bool, bool, bool, bool>> seen;"),
        ("auto key = tuple{lr, D ? 0 : lr, (pad & 127) != 0, B != 0, A != 0};",
         "auto key = tuple{lr, D ? 0 : lr, (pad & 127) != 0, B != 0, A != 0, D != 0 && lr == 0};"),
    )
    for old, new in replacements:
        assert source.count(old) == 1
        source = source.replace(old, new)
    return source


def stair_state(ram):
    assert (ram[0x75F], ram[0x75C], ram[0x0E], ram[0x754], ram[0x756], ram[0xB5]) == (7, 3, 8, 0, 2, 1)
    assert ram[0x400] % 16 == 0
    x = (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16
    return (x, ram[0xCE], signed(ram[0x57]), ram[0x705], ram[0x700], ram[0x33], ram[0x45],
            int(bool(ram[0x703])), ram[0x783], ram[0x1D], signed(ram[0x9F]), ram[0x433], ram[0x416],
            ram[0x709], ram[0x70A], ram[0x0D] >> 7, ram[0x490] & 3, int(bool(ram[0x714])))


def archived_trace(name, runtime, output):
    folder, start = DONORS[name]
    expected, pads = checked(name)
    movie = OUT / "source" / f"{name}.fm2"
    assert movie.read_bytes() == expected
    observer = {} if name == "3665M" else dict(worker=observe_long.WORKER, driver=Path(observe_long.__file__))
    report, rows = capture(OUT / folder, digest(movie), runtime, **observer)
    assert room(rows[start], 3, 40) and room(rows[start + 694], 3, 1848)
    assert stair_state(rows[start]) == START
    with output.open("w") as stream:
        for frame in range(start, start + UPDATES + 1):
            ram = rows[frame]
            pad = sum((button != 46) << index for index, button in enumerate(pads[frame - 1][2]))
            assert pad == ram[0x6FC]
            print(frame, pad, *stair_state(ram), file=stream)
    x, y, speed, *_ = stair_state(rows[start + UPDATES])
    assert (x, speed) == (1441, 40)
    return dict(movie_sha256=report["hashes"]["movie"], trace_sha256=report["trace_sha256"],
                room_one=start, room_two=start + 694, checkpoint_frame=start + UPDATES,
                checkpoint_x=x / 16, checkpoint_y=y, checkpoint_raw_speed=speed)


def compare():
    runtime = load(ROOT / "toolchain.json")
    asm_sha = digest(ASM)
    assert asm_sha == runtime["game_disassembly"]["verification"]["source_files_sha256"]["src/prg.asm"]
    source = powered_model()
    with TemporaryDirectory(prefix="smb1-e292-") as folder:
        work = Path(folder)
        files = [work / f"{name}.txt" for name in DONORS]
        references = {name: archived_trace(name, runtime, path) for name, path in zip(DONORS, files, strict=True)}
        binary = work / "powered-stairs"
        subprocess.run(["c++", "-O3", "-std=c++20", "-x", "c++", "-", "-o", str(binary)],
                       input=source, text=True, check=True)
        output = subprocess.check_output([str(binary), "--all-starts", *map(str, files)], text=True)
    checks = re.findall(r"validated_updates (\d+) differing 0", output)
    assert checks == [str(UPDATES)] * len(references)
    for reference in references.values():
        reference["matching_model_updates"] = UPDATES

    lines = output.splitlines()
    final = re.fullmatch(r"final (\d+) peak (\d+) transitions (\d+) roof_head_contacts (\d+)", lines[-1])
    layer = re.match(r"(\d+) retained 0 .* optimistic_max_in_expansion ([\d.]+) ", lines[-2])
    assert final and layer
    retained, peak, transitions, contacts = map(int, final.groups())
    frame, optimistic_x = (int(layer[1]), float(layer[2]))
    assert (retained, frame, optimistic_x) == (0, 15253, 91.5)
    result = dict(earlier_pipe_checkpoint_frame=15263, required_checkpoint_x=92.5, no_remaining_states_frame=frame,
                  last_expansion_optimistic_checkpoint_x=optimistic_x, live_state_peak=peak,
                  modeled_updates=transitions, ceiling_contacts=contacts)
    return dict(new_gameplay_trials=0, e125_sha256=E125_SHA256, source_sha256=asm_sha,
                powered_model_sha256=sha256(source.encode()).hexdigest(), donor_observations=references, result=result)


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
