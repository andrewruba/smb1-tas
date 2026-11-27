#!/usr/bin/env python3
"""Check the staircase arithmetic against saved read-only NES observations."""

import argparse
import json
from pathlib import Path
import re
import subprocess
import tempfile

from catalog import digest, read, rows
from scout import HERE, OUT, ROOT


SOURCES = {
    "early-hop": ("E115/fceux-early-middle-001", None),
    "middle-hop": ("E115/fceux-fast-middle-001", None),
    "plain-fall": ("E034/fceux-ground-001", None),
    "middle-catch": ("E125/fceux-middle-step-coast-001", None),
    "side-contact": ("E115/direct-001", "direct-neutral-a2-brake-15227-n3"),
}
START = (640, 80, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 40, 0, 3)


def signed(value):
    return value if value < 128 else value - 256


def convert(label, relative, episode, destination):
    folder = ROOT / "local/experiments" / relative
    trace = folder / "trace.csv"
    trace_sha = digest(trace)
    if episode is None:
        validation = read(folder / "validation.json")
        expected = validation.get("trace_sha256") or validation["outputs"]["trace.csv"]
        assert validation["status"] == "complete" and trace_sha == expected
    else:
        run = read(folder / "run.json")
        assert run["status"] == "complete" and trace_sha == run["outputs_sha256"]["trace.csv"]
    with destination.open("w") as output:
        count = 0
        for row in rows(trace):
            if episode and row["episode_id"] != episode:
                continue
            frame = int(row["frame"])
            if not 15223 <= frame <= 15263:
                continue
            a = bytes.fromhex(row["ram_hex"])
            assert len(a) == 2048 and (a[0x75F], a[0x75C], a[0xB5]) == (7, 3, 1)
            assert a[0x400] % 16 == 0
            fields = (a[0x6D] * 4096 + a[0x86] * 16 + a[0x400] // 16, a[0xCE], signed(a[0x57]),
                      a[0x705], a[0x700], a[0x33], a[0x45], int(bool(a[0x703])), a[0x783], a[0x1D],
                      signed(a[0x9F]), a[0x433], a[0x416], a[0x709], a[0x70A], a[0xD] >> 7, a[0x490] & 3)
            if label == "middle-catch" and frame == 15223:
                assert fields == START
            output.write(" ".join(map(str, (frame, a[0x6FC], *fields))) + "\n")
            count += 1
    return dict(trace_sha256=trace_sha, tabular_sha256=digest(destination), checked_updates=count - 1)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all-starts", action="store_true")
    args = parser.parse_args()
    source = HERE / "model.cpp"
    with tempfile.TemporaryDirectory() as temp:
        work = Path(temp)
        paths = {label: work / f"{label}.tsv" for label in SOURCES}
        verification = {label: convert(label, relative, episode, paths[label])
                        for label, (relative, episode) in SOURCES.items()}
        binary = work / "stairs"
        subprocess.run(["c++", "-O3", "-std=c++20", str(source), "-o", str(binary)], check=True)
        mode = ["--all-starts"] if args.all_starts else []
        output = subprocess.check_output([str(binary), *mode, *(str(path) for path in paths.values())], text=True)
    lines = output.splitlines()
    checks = [int(n) for n in re.findall(r"validated_updates (\d+) differing 0", output)]
    assert checks == [record["checked_updates"] for record in verification.values()]
    assert sum(checks) == 198
    last = re.fullmatch(r"final (\d+) peak (\d+) transitions (\d+) roof_head_contacts (\d+)", lines[-1])
    assert last
    remaining, peak, transitions, roof_contacts = map(int, last.groups())
    result = re.match(r"(\d+) retained \d+ .* optimistic_max_in_expansion ([\d.]+) ", lines[-2])
    assert result
    final_frame = int(result[1])
    final_bound = float(result[2])
    if not args.all_starts:
        assert (remaining, peak, transitions, roof_contacts) == (0, 292388, 21073820, 36352)
        assert (final_frame, final_bound) == (15251, 92.0625)
    label = "arithmetic-all.log" if args.all_starts else "arithmetic.log"
    (OUT / label).write_text(output)
    print(json.dumps(dict(model_sha256=digest(source), verification=verification,
                          checked_updates=sum(checks), includes_first_two_launches=args.all_starts,
                          final_frame=final_frame, remaining_states=remaining, maximum_final_expansion_x=final_bound,
                          peak=peak, transitions=transitions, roof_head_contacts=roof_contacts), indent=2))


if __name__ == "__main__":
    main()
