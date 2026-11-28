#!/usr/bin/env python3
"""Measure the exact world movement in the one E263 platform comparison."""

import csv
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT / "local/experiments/E027/carry-boundary-001"
LOCAL = ROOT / "local/experiments/E263"
NATIVE = LOCAL / "native-002"
FCEUX = LOCAL / "fceux-running-001"
FIRST, LAST = 15749, 15782
PARENT = "carry-brake15647-h12"
TRIAL = "running-departure"
PARENT_SHA = "a807c0fcbae3f392d49af968494f54281d9828295e6e4afd2d6e3ed0bf6d97dc"
ROOT_SHA = "8e1587d2458f39c216d90671c47d0cc90db5e874aae236e5c76efa756888c775"
ARCHIVE_TRACE_SHA = "de45c370f6ba9cc716ac88c1984dfa83056e1d9f9f78cecb2853a14d29934302"
DEFINITION = "db4f30293bfaeb0300f59d286d89dc72cdbe06d7"


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def snapshots(path, field=None, value=None):
    with path.open(newline="") as stream:
        samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                   for row in csv.DictReader(stream)
                   if FIRST <= int(row["frame"]) <= LAST and (field is None or row[field] == value)}
    assert list(samples) == list(range(FIRST, LAST + 1))
    assert all(len(ram) == 2048 for ram in samples.values())
    return samples


def input_edits(parent, changed):
    old, new = parent.read_bytes().splitlines(keepends=True), changed.read_bytes().splitlines(keepends=True)
    frame = 0
    edits = []
    for a, b in zip(old, new, strict=True):
        if a.startswith(b"|"):
            frame += 1
        if a == b:
            continue
        assert a.startswith(b"|") and b.startswith(b"|")
        a, b = a.split(b"|"), b.split(b"|")
        assert a[:2] == b[:2] and a[3:] == b[3:]
        assert b[2] == b"R.....B."
        edits.append(frame)
    assert edits == list(range(FIRST + 1, LAST + 1))
    return len(edits)


def signed(value):
    return (value + 128) % 256 - 128


def world_x256(ram, page, integer, fraction):
    return (256 * ram[page] + ram[integer]) * 256 + ram[fraction]


def measure(trace):
    poses = []
    previous_x = None
    previous_platform = None
    for frame, ram in trace.items():
        x256 = world_x256(ram, 0x6D, 0x86, 0x400)
        platform = world_x256(ram, 0x72, 0x8B, 0x405)
        speed = signed(ram[0x57])
        carry = signed(ram[0x3A1])
        assert tuple(ram[a] for a in (0x75F, 0x75C, 0x0E, 0x1D, 0xCE, 0x13, 0x1A, 0x3A6)) == (
            7, 3, 8, 0, 176, 1, 40, 4)
        distance = None
        if previous_x is not None:
            distance = x256 - previous_x
            assert distance == speed * 16 + carry * 256, frame
            assert carry == platform // 256 - previous_platform // 256, frame
        poses.append(dict(frame=frame, x=x256 / 256, delta_x=None if distance is None else distance / 256,
                          raw_speed=speed, carry=carry, platform_slot=4,
                          platform_x=platform / 256,
                          camera=256 * ram[0x71A] + ram[0x71C], y=ram[0xCE]))
        previous_x = x256
        previous_platform = platform
    return poses


def report():
    parent = ARCHIVE / "candidates" / f"{PARENT}.fm2"
    changed = NATIVE / "candidates" / f"{TRIAL}.fm2"
    archive, native, pinned = ARCHIVE / "trace.csv", NATIVE / "trace.csv", FCEUX / "trace.csv"
    manifest = json.loads((NATIVE / "run.json").read_text())
    replay = json.loads((FCEUX / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert manifest["status"] == replay["status"] == "complete"
    assert digest(HERE / "replay.json") == manifest["hashes_sha256"]["config"]
    assert digest(parent) == PARENT_SHA == manifest["hashes_sha256"]["movie"]
    assert digest(changed) == replay["hashes"]["movie"] == manifest["candidate_sha256"][changed.name]
    assert replay["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert replay["hashes"]["rom"] == manifest["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert digest(archive) == ARCHIVE_TRACE_SHA
    assert digest(native) == manifest["outputs_sha256"]["trace.csv"]
    assert digest(pinned) == replay["trace_sha256"]
    archive_control = snapshots(archive, "id", PARENT)
    native_control = snapshots(native, "episode_id", "baseline")
    native_trial = snapshots(native, "episode_id", TRIAL)
    pinned_trial = snapshots(pinned)
    assert native_control == archive_control and native_trial == pinned_trial
    assert native_control[FIRST] == native_trial[FIRST] and sha256(native_trial[FIRST]).hexdigest() == ROOT_SHA
    control, trial = measure(native_control), measure(native_trial)
    fast = [pose for pose in trial[1:] if pose["delta_x"] > 2.5]
    return dict(definition_commit=DEFINITION, parent_sha256=PARENT_SHA,
                candidate_sha256=replay["hashes"]["movie"], root_ram_sha256=ROOT_SHA,
                controller_rows_changed=input_edits(parent, changed), native_counters=manifest["counters"],
                control_ram_frames=len(native_control), pinned_ram_frames=len(pinned_trial),
                traces_sha256=dict(archive=ARCHIVE_TRACE_SHA, native=digest(native), fceux=digest(pinned)),
                native_hashes=manifest["hashes_sha256"], fceux_hashes=replay["hashes"],
                root=trial[0], preceding=trial[fast[0]["frame"] - FIRST - 1],
                faster_than_running_cap=fast, control_endpoint=control[-1], changed_endpoint=trial[-1])


if __name__ == "__main__":
    print(json.dumps(report(), indent=2))
