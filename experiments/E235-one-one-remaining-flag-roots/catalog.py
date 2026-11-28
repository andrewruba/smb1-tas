#!/usr/bin/env python3
"""Rebuild the E235 modeled contact and replay summary."""

import json

from remaining import HERE, OUT, ROOT, STOCK, earlier, physics, scout, starts


def load(path):
    return json.loads(path.read_text())


def modeled(parent):
    path = OUT / f"{parent}.json"
    report = load(path)
    eligible = {entry["sha256"] for entry in starts(parent).values()}
    groups = dict(report["arms"])
    assert report["parent"] == parent and len(eligible) == report["roots"] == 69
    assert {item["sha256"] for item in groups["combined"]["starts"]} == eligible
    counts = {}
    for name, arm in groups.items():
        counts[name] = dict(roots=len(arm["starts"]), complete=arm["complete"],
                            advances=arm["layers"][-1]["advances"],
                            direct_contacts=sum(layer["contacts"] for layer in arm["layers"]),
                            contact_classes=len(arm["results"]))
    assert sum(arm["advances"] for arm in counts.values()) == report["advances"]
    completed_roots = {entry["sha256"] for arm in groups.values() if arm["complete"]
                       for entry in arm["starts"]}
    assert report["complete"] == (completed_roots == eligible)
    summary = dict(sha256=scout.digest(path), total_advances=report["advances"], arms=counts)
    if parent == "stock":
        ground_path = OUT / "ground-stock.json"
        ground = load(ground_path)
        originals = {entry["sha256"] for entry in ground["original_roots"]}
        assert originals == {entry["sha256"] for entry in groups["Y176"]["starts"]}
        assert len(originals) == 24 and ground["verified_grounded_transitions"] == 720
        arm = ground["arm"]
        assert len(arm["starts"]) == 17
        assert {entry["sha256"] for entry in arm["starts"]} <= originals
        groups["ground-equivalent"] = arm
        counts["ground-equivalent"] = dict(
            roots=len(originals), equivalent_roots=len(arm["starts"]), complete=arm["complete"],
            advances=arm["layers"][-1]["advances"],
            direct_contacts=sum(layer["contacts"] for layer in arm["layers"]),
            contact_classes=len(arm["results"]),
        )
        summary["ground_sha256"] = scout.digest(ground_path)
        summary["ground_transitions_verified"] = ground["verified_grounded_transitions"]
        summary["total_advances"] += counts["ground-equivalent"]["advances"]
        if arm["complete"]:
            completed_roots.update(originals)
    summary["completed_roots"] = len(completed_roots)
    return summary, groups


def replay(selected):
    initial = OUT / "replay-001"
    path = initial / "run.json"
    assert load(OUT / "selected.json") == selected
    job = earlier.replay_config(scout.movie_rows(STOCK), selected)
    run = load(path)
    assert run["status"] == "complete" and run["config"] == job
    assert run["counters"]["control_replays"] == 1
    milestones = initial / "milestones.csv"
    assert run["outputs_sha256"][milestones.name] == scout.digest(milestones)
    observed = {}
    for row in physics.rows(milestones):
        observed.setdefault(row["episode_id"], {})[row["milestone_id"]] = row
    baseline = {name: int(row["frame"]) for name, row in observed["baseline"].items()}
    assert baseline == {"direct-flag": 1288, "castle": 1414, "timer-write": 1817, "one-two": 2486}
    assert baseline == {name: int(row["frame"]) for name, row in observed["stock-repeat"].items()}
    output = {}
    for index, pick in enumerate(selected, 1):
        label = f"model-{index:02d}"
        if label not in observed:
            continue
        frames = observed[label]
        item = dict(timing={key: int(row["frame"]) for key, row in frames.items()},
                    projected_timer=pick["projected_timer_start"])
        offer = OUT / f"fceux-{label}-001"
        if offer.is_dir():
            item["pinned"] = independent(initial, label, offer, frames)
        output[label] = item
    return dict(manifest_sha256=scout.digest(path), baseline=baseline, candidates=output)


def independent(initial, label, offer, native):
    trace = offer / "trace.csv"
    report = load(offer / "validation.json")
    runtime = load(ROOT / "toolchain.json")
    movie = initial / "candidates" / f"{label}.fm2"
    assert report["status"] == "complete" and report["trace_sha256"] == scout.digest(trace)
    assert report["hashes"]["movie"] == scout.digest(movie) == scout.digest(HERE / "candidates" / f"{label}.fm2")
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    pinned = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in physics.rows(trace)}
    assert list(pinned) == list(range(1278, 2521))
    assert all(pinned[int(row["frame"])] == bytes.fromhex(row["ram_hex"]) for row in native.values())
    ram = pinned[1413]
    castle_x = (256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256)
    return dict(trace_sha256=report["trace_sha256"], movie_sha256=report["hashes"]["movie"],
                matched_milestones=len(native), castle_x_on_1413=castle_x)


def main():
    data, all_arms = {}, {}
    for parent in earlier.PINS:
        data[parent], arms = modeled(parent)
        all_arms.update({f"{parent}-{name}": arm for name, arm in arms.items()})
    selected = earlier.selected(dict(arms=all_arms))
    result = dict(models=data, selected=selected)
    if selected:
        result["replay"] = replay(selected)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
