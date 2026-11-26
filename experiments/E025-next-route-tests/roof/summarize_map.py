#!/usr/bin/env python3
"""Audit unchanged roof mapping and retain compact geometry; never emulate."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / "local/experiments/E025"
PARENT_SHA = "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d"
X_ADD = [8, 3, 12, 2, 2, 13, 13, 8, 3, 12, 2, 2, 13, 13, 8, 3, 12, 2, 2, 13, 13, 8, 0, 16, 4, 20, 4, 4]
Y_ADD = [4, 32, 32, 8, 24, 8, 24, 2, 32, 32, 8, 24, 8, 24, 18, 32, 32, 24, 24, 24, 24, 24, 20, 20, 6, 6, 8, 16]
KEEP = {7526, 7542, 7543, 7544, 7548, 7550, 7561, 7562, 7597, 7598, 7624, 7625, 7633, 7634, 7635, 7661, 7662, 7665}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def csv_bytes(rows):
    f = io.StringIO(newline="")
    w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
    w.writeheader()
    w.writerows(rows)
    return f.getvalue().encode()


def collect():
    manifests, traces = {}, {}
    for engine in ("native", "fceux"):
        out = LOCAL / f"roof-map-{engine}-001"
        m = json.loads((out / "observation.json").read_text())
        assert m["status"] == "complete" and m["hashes"]["movie"] == PARENT_SHA
        assert m["new_input_trials"] == 0 and m["unchanged_observations"] == 1
        assert m["restoration_controls"] == (1 if engine == "native" else 0)
        assert (m["first"], m["last"]) == (7526, 7665)
        assert (out / "complete.txt").read_text() == "ok\n"
        paths = dict(movie=Path(m["movie"]), rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                     runner=Path(m["command"][0]), driver=HERE / "map.py", worker=HERE / "map.lua", job=out / "job.lua")
        for key, p in paths.items():
            assert sha(p) == m["hashes"][key], (engine, key)
        for name, expected in m["output_sha256"].items():
            assert sha(out / name) == expected
        with (out / "trace.csv").open() as f:
            traces[engine] = list(csv.DictReader(f))
        assert [int(r["frame"]) for r in traces[engine]] == list(range(7526, 7666))
        assert all(len(bytes.fromhex(r["ram_hex"])) == 2048 for r in traces[engine])
        manifests[engine] = dict(local_source=str(out.relative_to(ROOT)), manifest=m,
                                 manifest_sha256=sha(out / "observation.json"))
    assert traces["native"] == traces["fceux"], "every field and full RAM frame must match"
    rows = {int(r["frame"]): r for r in traces["native"]}
    for r in rows.values():
        ram = bytes.fromhex(r["ram_hex"])
        assert r["pointer"] == "47" and r["entrance"] == "0" and r["area_type"] == "1"
        assert r["world"] == "3" and r["level"] == "1" and r["engine"] == "8"
    hooks_path = LOCAL / "roof-map-fceux-001/hooks.csv"
    with hooks_path.open() as f:
        hooks = list(csv.DictReader(f))
    samples = [r for r in hooks if r["site"] == "sample_result"]
    assert len(samples) == 950
    for r in samples:
        n, index = int(r["frame"]), int(r["cpu_y"])
        assert index in range(14, 21) and int(r["cpu_x"]) == 0
        sx = int(r["x_page"]) * 256 + int(r["x"]) + X_ADD[index]
        sy = ((int(r["y"]) + Y_ADD[index]) & 255) & 240
        pointer = (0x500 if sx // 256 % 2 == 0 else 0x5d0) + (sx & 255) // 16
        offset = (sy - 32) & 255
        assert pointer == int(r["s6"]) + 256 * int(r["s7"])
        assert offset == int(r["s2"]) and index == int(r["s4"])
        # Parser writes are ahead of Mario; all actual sampled cells still match
        # this frame's final buffer. This is checked, not assumed.
        assert bytes.fromhex(rows[n]["ram_hex"])[pointer + offset] == int(r["s3"])
    activation = [r for r in hooks if r["site"] == "warp_activate"]
    assert len(activation) == 1 and activation[0]["frame"] == "7598"
    assert rows[7597]["warp_control"] == "0" and rows[7598]["warp_control"] == "6"
    tiles = []
    for page, frame in ((2, 7543), (3, 7598)):
        ram = bytes.fromhex(rows[frame]["ram_hex"])
        base = 0x500 if page % 2 == 0 else 0x5d0
        for y in range(13):
            for x in range(16):
                tiles.append(dict(frame=frame, world_x=page * 256 + x * 16, screen_y=32 + y * 16,
                                  metatile=ram[base + 16 * y + x], address=f"0x{base + 16*y + x:04x}"))
    t = {(r["world_x"], r["screen_y"]): r["metatile"] for r in tiles}
    assert all(t[x, 64] == 0x61 for x in range(768, 960, 16))
    assert all(t[768, y] == 0x61 for y in range(64, 208, 16))
    assert all(t[x, y] == 0 for x in (960, 976) for y in range(64, 208, 16))
    assert all((t[x, 160], t[x + 16, 160]) == (0x10, 0x11) for x in (800, 864, 928))
    checkpoints = [{k: v for k, v in rows[n].items() if k != "ram_hex"} for n in sorted(KEEP)]
    selected_hooks = [r for r in hooks if int(r["frame"]) in KEEP and r["site"] != "sample_begin"]
    summary = dict(
        experiment="E025", scope="Two unchanged observations of E017 retimed parent; zero candidate input trials.",
        observations=2, new_input_trials=0, restoration_controls=1, frames_per_core=140,
        full_ram_bytes_compared_per_frame=2048, total_ram_bytes_compared=140 * 2048,
        actual_player_block_samples=len(samples), hook_counts=dict(Counter(r["site"] for r in hooks)),
        checks=dict(full_cross_core_fields_and_ram_equal=True, sample_adders_addresses_and_metatiles_verified=True,
                    unchanged_parent_and_tool_hashes=True, native_full_ram_restoration_replay=True),
        provenance=manifests,
        source=dict(prg_sha256=sha(ROOT / "external/smb1-disassembly/src/prg.asm"),
                    symbols_sha256=sha(ROOT / "local/reference/smb1-disassembly/smb1.lua"),
                    summarizer_sha256=sha(Path(__file__))),
        geometry=dict(roof="solid0x61 X768..959,Y64..79",
                      left_wall="solid0x61 X768..783,Y64..207; staircase joins it",
                      right_drop="clear X960..991,Y64..207; tall right wall begins992",
                      pipes="mouths X800..831,864..895,928..959 atY160; bodyY176..207",
                      page_reuse="page2 retained from7543; page3 from7598. Later even buffer columns begin representing page4, so they are not relabeled as page2.",
                      lower_corridor="Open interior exists, but its left entry is sealed. Ordinary no-A walking cannot reach it; a useful left route requires observed collision displacement."),
        observed=dict(warp_activation=7598, first_roof_landing=7562, roof_landing_raw_y=34,
                      roof_landing_after_y=32, last_roof_ground_frame=7633,
                      first_falling_frame=7634, first_right_pipe_landing=7662),
        limitation="The observed parent has no side impediment in this window. Map geometry is not proof that a controller-induced corner contact cannot cross the wall or improve the right-edge descent.")
    return {"map-summary.json": (json.dumps(summary, indent=2) + "\n").encode(),
            "map-tiles.csv": csv_bytes(tiles), "map-checkpoints.csv": csv_bytes(checkpoints),
            "map-collision-checkpoints.csv": csv_bytes(selected_hooks)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    files = collect()
    out = HERE / "evidence"
    if args.write:
        assert not any((out / name).exists() for name in files)
        out.mkdir(exist_ok=True)
        for name, data in files.items():
            (out / name).write_bytes(data)
    else:
        for name, data in files.items():
            assert (out / name).read_bytes() == data, name
    print("mapped140 frames x2048 RAM bytes;950 collision samples;0 new input trials")


if __name__ == "__main__":
    main()
