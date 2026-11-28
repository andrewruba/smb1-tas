#!/usr/bin/env python3
"""Compare the pinned remake and E122 at the source and World 8 pipes."""

import csv
import json

from compare import OUT, ROOT, adapted_path, measure_timing


E122 = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
E122_REPLAY = ROOT / "local/experiments/E122/fceux-retimed-roof-001"
REMAKE_REPLAY = OUT / "remake-001"
FRAMES = (7152, 7159, 7160, 7161, 7236, 7596, 7620, 7631, 7641, 7659, 7660,
          7661, 7662, 7685, 7688, 7689, 7708, 7709, 7710, 7711)
WINDOWS = ((7120, 7162), (7236, 7596), (7596, 7659), (7659, 7685), (7686, 7711), (7712, 7933))


def read_trace(directory, manifest_name, movie):
    path = directory / "trace.csv"
    manifest = json.loads((directory / manifest_name).read_text())
    assert manifest["status"] == "complete"
    assert manifest["hashes"]["movie"] == measure_timing.sha(movie)
    assert manifest["trace_sha256"] == measure_timing.sha(path)
    with path.open(newline="") as stream:
        return {int(row["frame"]): row for row in csv.DictReader(stream) if int(row["frame"]) in FRAMES}


def input_masks(movie):
    return [line.split("|")[2].replace(" ", ".") for line in movie.read_text().splitlines()
            if line.startswith("|")]


def pose(row, input_mask):
    def read(column, alternative=None):
        return int(row[column] if column in row else row[alternative])

    speed = read("x_speed", "speed")
    return dict(x=256 * read("x_page") + read("x") + read("x_sub") / 256,
                x_pixel=read("x"), x_subpixel=read("x_sub"), y=read("y"),
                speed=speed if speed < 128 else speed - 256, force=read("x_force", "force"),
                camera=256 * read("camera_page") + read("camera_x"), input=input_mask,
                saved_pad=read("saved_pad"), down=input_mask[2] == "D", engine=read("engine"),
                destination=[read("area_pointer", "pointer"), read("entrance_page", "entrance")])


def main():
    remake = adapted_path("remake")
    old, new = (read_trace(E122_REPLAY, "validation.json", E122),
                read_trace(REMAKE_REPLAY, "measurement.json", remake))
    old_pads, new_pads = input_masks(E122), input_masks(remake)
    pairs = {frame: dict(e122=pose(old[frame], old_pads[frame - 1]),
                         remake=pose(new[frame], new_pads[frame - 1])) for frame in FRAMES}
    gate = pairs[7710]
    assert (gate["e122"]["x"], gate["remake"]["x"]) == (815.1875, 815.3125)
    assert all(state["speed"] == -40 and not state["down"] for state in gate.values())
    assert all(state["down"] and state["destination"] == [48, 0] for state in pairs[7711].values())
    changed = {f"{first}–{last}": sum(old_pads[i] != new_pads[i] for i in range(first - 1, last))
               for first, last in WINDOWS}
    print(json.dumps(dict(e122_sha256=measure_timing.sha(E122), remake_sha256=measure_timing.sha(remake),
                          e122_trace_sha256=measure_timing.sha(E122_REPLAY / "trace.csv"),
                          remake_trace_sha256=measure_timing.sha(REMAKE_REPLAY / "trace.csv"),
                          different_controller_rows=changed, samples=pairs), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
