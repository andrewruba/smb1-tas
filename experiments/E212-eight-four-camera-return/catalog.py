#!/usr/bin/env python3
"""Check the camera-aware turn results against native and pinned timing output."""

import json

from search import ANCHORS, HERE, LAST, OUT, ROOT, digest, rows


def main():
    native_dir = OUT / "turn-001"
    native_path = native_dir / "run.json"
    native = json.loads(native_path.read_text())
    assert native["status"] == "complete" and native["best"] == 16719
    assert native["source"] == {"commit": "50b5ee8705bbb1e6d43abfb1f7b2c1766c9e806a", "dirty": False}
    for filename, expected in native["output_sha256"].items():
        assert digest(native_dir / filename) == expected
    applied = list(rows(native_dir / "layers.csv"))
    assert int(applied[-1]["frame"]) == LAST
    assert int(applied[-1]["expansions"]) == native["expanded"] == 1_090_560
    entries = list(rows(native_dir / "entries.csv"))
    assert len(entries) == native["entries"] == native["water_entries"] == 394
    assert all((row["pointer"], row["entrance"], row["recross"]) == ("2", "0", "0") for row in entries)
    assert min(int(row["frame"]) for row in entries) == 16549
    assert len(native["continuations"]) == 21
    assert sum(row["water"] == "16719" for row in native["continuations"]) == 4
    assert [row["anchor_id"] for row in native["controls"]] == list(ANCHORS)
    paths = list(rows(native_dir / "paths.csv"))
    recross = next(row for row in paths if row["kind"] == "recross" and row["frame"] == "16522")
    assert tuple(recross[key] for key in ("x", "y", "speed", "camera", "peak")) == (
        "3453.25", "128", "-7", "3345", "3455")
    witness = next(row for row in paths if row["kind"] == "entry" and row["rank"] == "2")
    assert (witness["frame"], witness["x"]) == ("16549", "3404.9375")
    retained = HERE / "candidates/alternate-entry-tie.fm2"
    movie_hash = digest(retained)
    assert movie_hash == digest(native_dir / "candidates/entry-16549-2.fm2")

    fceux_dir = OUT / "fceux-entry-001"
    measurement = fceux_dir / "measurement.json"
    pinned = json.loads(measurement.read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert pinned["status"] == "complete" and pinned["full_completion"]
    assert pinned["hashes"]["movie"] == movie_hash
    assert pinned["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert pinned["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert (pinned["underwater_ready_frame"], pinned["published_convention_frame"]) == (16719, 17868)
    assert (pinned["events"]["axe_handler"], pinned["events"]["late_ending"]) == (17867, 18757)
    timing = fceux_dir / "trace.csv"
    assert digest(timing) == pinned["trace_sha256"]
    first_entry = next(row for row in rows(timing) if 16459 <= int(row["frame"]) and
                       tuple(row[key] for key in ("world", "level", "engine", "area_type",
                                                  "area_pointer", "entrance_page")) == ("7", "3", "3", "3", "2", "0"))
    assert (first_entry["frame"], first_entry["x"], first_entry["x_sub"], first_entry["y"]) == ("16549", "76", "240", "80")
    image_names = [f"frame-{frame}.png" for frame in (17867, 17868, 17869)]
    images = {name: digest(fceux_dir / name) for name in image_names}
    baseline_images = ROOT / "experiments/E001-timing-calibration/evidence"
    assert all(checksum == digest(baseline_images / name) for name, checksum in images.items())

    print(json.dumps({"native_run_sha256": digest(native_path), "definition": native["source"]["commit"],
                      "ranking_table_sha256": native["rank_sha256"], "expanded": native["expanded"],
                      "generated_entries": native["entries"], "selected": native["selected"],
                      "recross_16522": {key: value for key, value in recross.items() if key != "masks_hex"},
                      "controls": native["controls"], "pinned_measurement_sha256": digest(measurement),
                      "trace_sha256": digest(timing), "movie_sha256": movie_hash, "images": images,
                      "entry": 16549, "water": 16719, "displayed": 17868, "ending": 18757}, indent=2))


if __name__ == "__main__":
    main()
