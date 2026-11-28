#!/usr/bin/env python3
"""Check or compare the stock 4-2 running coast schedules before X800."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E218"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
HARNESS_SHA = "07ecd93be8ae9d95252d8dbef9f5d01f26a57892f14695f63b66189afa3de06a"
SOURCE_SHA = "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137"
REPLAYS = {
    "early": ("E128-four-two-clip-steering", "upper-shelf-run", "fceux-upper-shelf-001",
              "fa025e7518acd7217528d5b89d848c92e4a011c96124c54e623fd37b6cd3913d",
              "19ccd8a46980c76993658febd1041587df6f9c91d9b1f4d7fa68c900a5e74cde"),
    "shelf": ("E130-four-two-shelf-descent", "early-shelf-ground", "fceux-early-shelf-ground-001",
              "65669e2b491a168e0289148222e5e86699d0b5f7e17d3488f5490a672f17c5e6",
              "400ee15306b9515f064b570879566ebdeec39da974708a06eb81704faf863833"),
    "transfer": ("E130-four-two-shelf-descent", "later-upper-transfer", "fceux-later-upper-transfer-001",
                 "02024509a48783e7905c7f0284c97390b25e84cf4ea73da0ee16dbfd7c2e8b7a",
                 "b77ece4c3500d3f48af7b4cd92b82d62639f6198eec359b8500196b2de5199bd"),
    "hold": ("E147-four-two-held-camera-recovery", "last-hold", "fceux-near-001",
             "9445e41dc8557f59a3ee5ec39dec9ca1c417ca5ea6a30e6e8a97a48886199318",
             "88abb784775863e1c0755b52efad04ff096fe0d6ca7884d084e9426983ea2a07"),
}
VARIANTS = ("transfer", "hold")
WINDOWS = ((6705, 6733), (6851, 6885))
CAPPED = tuple(frame for start, end in WINDOWS for frame in range(start, end + 1))
BRANCH, HOLD, END = 6704, 6938, 6982
FORCE_STEP, SEPARATION, END_X = 228, 132, 14586
RUN, HOP = "R.....B.", "R.....BA"
ROOM = {0x75F: 3, 0x75C: 1, 0x770: 1, 0x772: 3, 0x74E: 2, 0x0E: 8,
        0xB5: 1, 0x750: 47, 0x751: 0}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            yield row.get("episode_id"), int(row["frame"]), bytes.fromhex(row["ram_hex"])


def x_ticks(ram):
    assert ram[0x400] % 16 == 0
    return (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16


def camera(ram):
    return ram[0x71A] * 256 + ram[0x71C]


def pose(frame, ram):
    x = x_ticks(ram)
    speed = ram[0x57]
    return dict(frame=frame, x=x / 16, y=ram[0xCE], camera=camera(ram),
                separation=x // 16 - camera(ram), speed=speed if speed < 128 else speed - 256,
                force=ram[0x705], side_timer=ram[0x785], state=ram[0x1D])


def references():
    assert digest(HARNESS) == HARNESS_SHA and digest(SOURCE) == SOURCE_SHA
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    movies, pads, traces = {}, {}, {}
    for key, (experiment, stem, playback, movie_hash, trace_hash) in REPLAYS.items():
        movie = ROOT / "experiments" / experiment / "candidates" / f"{stem}.fm2"
        folder = ROOT / "local/experiments" / experiment.split("-")[0] / playback
        trace = folder / "trace.csv"
        receipt = json.loads((folder / "validation.json").read_text())
        assert receipt["status"] == "complete"
        assert receipt["hashes"]["movie"] == digest(movie) == movie_hash
        assert receipt["trace_sha256"] == digest(trace) == trace_hash
        assert receipt["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
        assert receipt["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
        movies[key] = movie
        pads[key] = [row.split("|") for row in movie.read_text().splitlines() if row.startswith("|")]
        traces[key] = {frame: ram for _, frame, ram in rows(trace)}
    for key in VARIANTS:
        assert pads[key][:6845] == pads["early"][:6845]
        assert pads[key][:6885] == pads["shelf"][:6885]
    assert traces["early"][6843] == traces["shelf"][6843]
    for key, (start, end) in zip(("early", "shelf"), WINDOWS):
        trace = traces[key]
        for frame in range(start, end + 1):
            before, after = trace[frame - 1], trace[frame]
            assert pads[key][frame - 1][2].startswith("R.")
            assert before[0x1D] in (1, 2) and before[0x490] == 255, frame
            assert all((ram[0x57], ram[0x700], ram[0x33], ram[0x45]) == (40, 40, 1, 1)
                       for ram in (before, after)), frame
            assert x_ticks(after) - x_ticks(before) == 40, frame
            assert after[0x705] == (before[0x705] + FORCE_STEP) & 255, frame
    assert traces["shelf"][6885][0x705] == 56
    for key, x, left in (("transfer", 13012, 682), ("hold", 13002, 681)):
        ram = traces[key][HOLD]
        assert (x_ticks(ram), camera(ram), ram[0x785]) == (x, left, 1)
    assert x_ticks(traces["transfer"][END]) == 14651
    return movies, pads, traces


def configuration(key, pads):
    assert len(CAPPED) == 64 and {(56 - n * FORCE_STEP) & 255 for n in range(64)} == set(range(0, 256, 4))
    fixed_bridge = {frame: HOP if frame == 6944 else RUN for frame in range(6940, END + 1)}
    bridge = {frame: mask for frame, mask in fixed_bridge.items() if pads[frame - 1][2] != mask}
    expected_bridge = {} if key == "transfer" else {6944: HOP, 6949: RUN, 6981: RUN}
    assert bridge == expected_bridge
    trials = []
    for count in range(0 if bridge else 1, 64):
        edits = {frame: "." + pads[frame - 1][2][1:] for frame in CAPPED[len(CAPPED) - count:]}
        assert all(pads[frame - 1][2][0] == "R" for frame in edits)
        edits.update(bridge)
        trials.append(dict(id=f"coast-{count:02d}", edits=[dict(frame=frame, length=1, buttons=mask)
                                                          for frame, mask in sorted(edits.items())]))

    def window(first, last):
        return dict(start_frame=first, end_frame=last)

    room = {f"0x{offset:04x}": value for offset, value in ROOM.items()}
    held = dict(id="fixed-camera-hold", kind="diagnostic", **window(HOLD, HOLD),
                when={**room, "0x0785": 1})
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[held], references={}, continuations=[],
                trace_windows=[window(*bounds) for bounds in (*WINDOWS, (6896, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def inspect(key, traces):
    folder = OUT / f"{key}-001"
    manifest, path = folder / "run.json", folder / "trace.csv"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["outputs_sha256"][path.name] == digest(path)
    assert report["distinct_movie_count"] == report["counters"]["episodes"] == (64 if key == "transfer" else 65)
    assert report["counters"]["control_replays"] == 1
    expected = {**traces["early"], **traces["shelf"], **traces[key]}
    compared = 0
    samples = {}
    for label, frame, ram in rows(path):
        samples.setdefault(label, {})[frame] = ram
        if label == "baseline" and frame in expected:
            assert ram == expected[frame], frame
            compared += 1

    def observation(label):
        trace = samples[label]
        assert len(trace) == sum(end - start + 1 for start, end in (*WINDOWS, (6896, END)))
        active = {frame: ram for frame, ram in trace.items() if frame >= 6896 and
                  all(ram[offset] == value for offset, value in ROOM.items())}
        held = [frame for frame, ram in active.items() if frame >= 6930 and ram[0x785] == 1
                and camera(ram) == camera(trace[frame - 1])]
        return dict(episode=label, early_force=trace[6733][0x705], shelf=pose(6885, trace[6885]),
                    first_contact=next((pose(frame, ram) for frame, ram in active.items()
                                        if ram[0x785] == 16 and 53 <= ram[0xCE] <= 71), None),
                    last_hold=pose(held[-1], trace[held[-1]]) if held else None,
                    fixed_hold=pose(HOLD, active[HOLD]) if HOLD in held else None,
                    end=pose(END, active[END]) if END in active else None,
                    movie_sha256=report["candidate_sha256"][f"{label}.fm2"])

    coast = [observation(label) for label in samples if label != "baseline" or key == "transfer"]
    assert len(coast) == 64
    shape = (0x6D, 0x86, 0x400, 0xCE, 0x57, 0x700, 0x33, 0x45, 0x1D, 0x71A, 0x71C,
             0x09F, 0x433, 0x416, 0x70A, 0x490, 0x785)
    line_matches, force_matches = 0, 0
    for row in coast:
        label = row["episode"]
        count = 0 if label == "baseline" else int(label.removeprefix("coast-"))
        line_matches += all(all(samples[label][frame][offset] == expected[frame][offset] for offset in shape)
                            for frame in CAPPED)
        force_matches += row["shelf"]["force"] == (56 - count * FORCE_STEP) & 255
    bridges = [row for row in coast if row["end"] and row["end"]["x"] * 16 >= END_X
               and row["end"]["separation"] >= SEPARATION]
    live = [row for row in coast if row["end"]]
    held = [row for row in coast if row["fixed_hold"]]
    held_counts = Counter((row["last_hold"]["frame"], row["last_hold"]["separation"])
                          for row in coast if row["last_hold"])
    return dict(counters=report["counters"], matching_pinned_control_samples=compared,
                trace_sha256=digest(path), native_manifest_sha256=digest(manifest),
                matched_capped_histories=line_matches, matched_shelf_forces=force_matches,
                distinct_shelf_remainders=len({row["shelf"]["force"] for row in coast}),
                held_132=sum(row["fixed_hold"]["separation"] >= SEPARATION for row in held),
                last_held_counts=[dict(frame=frame, separation=separation, histories=histories)
                                  for (frame, separation), histories in sorted(held_counts.items())],
                bridge_position_passes=sum(row["end"]["x"] * 16 >= END_X for row in live),
                control=observation("baseline"), qualified=bridges,
                farthest_bridge=max(live, key=lambda row: row["end"]["x"], default=None),
                best_bridge=max(live, key=lambda row: (row["end"]["separation"], row["end"]["x"]), default=None),
                best_hold=max(held, key=lambda row: (row["fixed_hold"]["separation"], row["fixed_hold"]["x"]),
                              default=None))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "play", "inspect"))
    parser.add_argument("variant", choices=VARIANTS)
    args = parser.parse_args()
    movies, pads, traces = references()
    key = args.variant
    if args.action == "inspect":
        print(json.dumps(inspect(key, traces), indent=2))
        return
    config = json.dumps(configuration(key, pads[key]), indent=2) + "\n"
    command = [sys.executable, str(HARNESS), "--movie", str(movies[key])]
    if args.action == "check":
        with TemporaryDirectory() as folder:
            path = Path(folder) / "coast.json"
            path.write_text(config)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{key}.json"
    with path.open("x") as stream:
        stream.write(config)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"{key}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
