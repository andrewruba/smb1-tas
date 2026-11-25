#!/usr/bin/env python3
"""Run bounded SMB input experiments in nesl; export full, unverified FM2 candidates."""
import argparse
import csv
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
ROM_SHA256 = "f61548fdf1670cffefcc4f0b7bdcdd9eaba0c226e3b74f8666071496988248de"
BUTTONS = "RLDUTSBA"


def require(ok, message):
    if not ok:
        raise ValueError(message)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def button_mask(value, spaces=False):
    require(isinstance(value, str) and len(value) == 8, "Buttons must have eight positions: RLDUTSBA")
    require(all(c in (".", expected) or (spaces and c == " ")
                for c, expected in zip(value, BUTTONS)), "Use RLDUTSBA positions and '.' for released buttons")
    return sum(1 << (7 - i) for i, c in enumerate(value) if c not in ". ")


def read_movie(path):
    raw = path.read_bytes()
    lines = raw.splitlines(keepends=True)
    headers, row_indices, inputs = {}, [], []
    for index, line in enumerate(lines):
        body = line.rstrip(b"\r\n")
        if body.startswith(b"|"):
            parts = body.decode("ascii").split("|")
            require(len(parts) == 6 and parts[0] == parts[4] == parts[5] == "", "Unsupported FM2 row")
            require(parts[1] in {"0", "1", "2"}, "Only ordinary, reset, and power FM2 commands are supported")
            inputs.append([int(parts[1]), button_mask(parts[2], True), button_mask(parts[3], True)])
            row_indices.append(index)
        elif body.strip():
            require(not inputs, "Unexpected FM2 header/content after input rows")
            pair = body.split(None, 1)
            key = pair[0].decode("ascii")
            if key in {"version", "palFlag", "fourscore", "port0", "port1", "port2", "binary", "savestate"}:
                require(key not in headers, "Duplicate FM2 setting: " + key)
            headers[key] = pair[1] if len(pair) == 2 else b""
    expected = {"version": b"3", "palFlag": b"0", "fourscore": b"0", "port0": b"1", "port1": b"1", "port2": b"0"}
    require(all(headers.get(k) == v for k, v in expected.items()), "Expected NTSC FM2 v3 with two standard pads")
    require("savestate" not in headers and headers.get("binary", b"0") == b"0", "Binary and savestate-start movies are unsupported")
    require(inputs, "Movie has no input rows")
    return raw, lines, row_indices, inputs


def validate_config(config, inputs):
    require(isinstance(config, dict), "Config must be an object")
    require(set(config) <= {"branch_frame", "end_frame", "target", "trials"}, "Unknown config field")
    branch, end = config.get("branch_frame"), config.get("end_frame")
    require(type(branch) is int and 3 <= branch <= len(inputs), "branch_frame must be between 3 and movie length")
    require(type(end) is int and end > branch, "end_frame must be greater than branch_frame")
    require(not any(row[0] for row in inputs[max(0, branch - 2):branch]), "Branch too close to reset/power; allow two following rows to settle")
    require(not any(row[0] for row in inputs[branch:end]), "Reset/power in the evaluated suffix is unsupported")
    target = config.get("target")
    if target is None:
        target = {}
    require(isinstance(target, dict), "target must map RAM addresses to byte values")
    conditions = []
    for address, value in target.items():
        require(isinstance(address, str) and re.fullmatch(r"0x[0-9a-fA-F]{1,4}", address), "Target addresses must be hex strings such as 0x075f")
        number = int(address, 16)
        require(number < 0x800 and type(value) is int and 0 <= value <= 255, "Targets must be NES RAM addresses 0x0000..0x07ff and byte values")
        require(number not in [item[0] for item in conditions], "Duplicate target RAM address")
        conditions.append([number, value])
    trials = config.get("trials")
    require(isinstance(trials, list) and 1 <= len(trials) <= 1000, "Provide 1..1000 explicit trials")
    normalized, ids = [], {"baseline"}
    for trial in trials:
        require(isinstance(trial, dict) and set(trial) == {"id", "edits"}, "Each trial needs only id and edits")
        name = trial["id"]
        require(isinstance(name, str) and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]{0,63}", name), "Use a short filename-safe trial ID")
        require(name not in ids, "Duplicate or reserved trial ID: " + name)
        ids.add(name)
        require(isinstance(trial["edits"], list), "Trial edits must be a list")
        edits, occupied = [], set()
        for edit in trial["edits"]:
            require(isinstance(edit, dict) and set(edit) == {"frame", "length", "buttons"}, "Each edit needs frame, length, buttons")
            frame, length = edit["frame"], edit["length"]
            require(type(frame) is int and type(length) is int and length > 0, "Edit frame and positive length must be integers")
            require(branch < frame and frame + length - 1 <= min(end, len(inputs)), "Edit falls outside the evaluated movie suffix")
            frames = set(range(frame, frame + length))
            require(not occupied.intersection(frames), "Overlapping edits in trial " + name)
            occupied.update(frames)
            edits.append({"frame": frame, "length": length, "mask": button_mask(edit["buttons"])})
        normalized.append({"id": name, "edits": edits})
    return {"branch_frame": branch, "end_frame": end, "target": conditions, "trials": normalized}


def edited_movie(lines, row_indices, trial):
    output = list(lines)
    for edit in trial["edits"]:
        for frame in range(edit["frame"], edit["frame"] + edit["length"]):
            index = row_indices[frame - 1]
            parts = output[index].split(b"|")
            parts[2] = edit["buttons"].encode("ascii")
            output[index] = b"|".join(parts)
    return b"".join(output)


def lua_value(value):
    if isinstance(value, str):
        return '"' + "".join("\\%03d" % byte for byte in value.encode("utf-8")) + '"'
    if type(value) is int:
        return str(value)
    if isinstance(value, list):
        return "{" + ",".join(lua_value(item) for item in value) + "}"
    if isinstance(value, dict):
        return "{" + ",".join("[" + lua_value(key) + "]=" + lua_value(item) for key, item in value.items()) + "}"
    raise ValueError("Unsupported Lua job value")


def git_provenance():
    try:
        head = subprocess.check_output(["git", "-C", str(ROOT), "rev-parse", "HEAD"], stderr=subprocess.DEVNULL, text=True).strip()
        status = subprocess.check_output(["git", "-C", str(ROOT), "status", "--porcelain"], stderr=subprocess.DEVNULL, text=True)
        return {"commit": head, "dirty": bool(status)}
    except subprocess.CalledProcessError:
        return {"commit": None, "dirty": None}


def now():
    return datetime.now(timezone.utc).isoformat()


def run(args):
    config_raw = args.config.read_bytes()
    config = json.loads(config_raw)
    movie_raw, lines, row_indices, inputs = read_movie(args.movie)
    job = validate_config(config, inputs)
    rom_hash = digest(args.rom.read_bytes())
    require(rom_hash == ROM_SHA256, "ROM checksum does not match the pinned SMB Japan/USA PRG0 ROM")
    worker = Path(__file__).with_suffix(".lua")
    hashes = {"rom": rom_hash, "movie": digest(movie_raw), "config": digest(config_raw),
              "runner": digest(args.runner.read_bytes()), "driver": digest(Path(__file__).read_bytes()),
              "worker": digest(worker.read_bytes())}
    require(args.timeout > 0, "Timeout must be positive")
    args.out.mkdir(parents=True, exist_ok=False)
    manifest = {"status": "running", "started_at": now(), "input_policy": "unrestricted_opposite_directions_allowed",
                "hashes_sha256": hashes, "source": git_provenance(), "config": config,
                "movie": str(args.movie), "rom": str(args.rom), "runner": str(args.runner),
                "note": "Uncalibrated headless observations and candidates, not verified timing improvements."}
    manifest_path = args.out / "run.json"
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    started = time.perf_counter()
    try:
        job.update(rom=str(args.rom), out=str(args.out), inputs=inputs)
        job_path = args.out / "job.lua"
        job_path.write_text("return " + lua_value(job) + "\n")
        with (args.out / "runner.log").open("w") as log:
            subprocess.run([str(args.runner), str(worker)], env=dict(os.environ, SMB1_HARNESS_JOB=str(job_path)),
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=args.timeout)
        require((args.out / "complete.txt").read_text() == "ok\n", "Runner did not confirm successful completion")
        with (args.out / "observations.csv").open(newline="") as source:
            observations = list(csv.DictReader(source))
        require([row["trial_id"] for row in observations] == ["baseline"] + [t["id"] for t in config["trials"]], "Runner result IDs are missing, duplicated, or reordered")
        baseline_target = observations[0]["target_frame"]
        candidate_dir = args.out / "candidates"
        candidate_dir.mkdir()
        for index, row in enumerate(observations):
            if row["target_frame"]:
                require(job["target"] and job["branch_frame"] < int(row["target_frame"]) <= job["end_frame"], "Runner target frame is outside the evaluation window")
            ram = bytes.fromhex(row.pop("ram_hex"))
            require(len(ram) == 2048, "Runner result lacks a complete 2 KiB RAM observation")
            row["ram_sha256"] = digest(ram)
            row["target_frames_earlier"] = int(baseline_target) - int(row["target_frame"]) if baseline_target and row["target_frame"] else ""
            row["candidate_path"] = ""
            if index:
                candidate = candidate_dir / (row["trial_id"] + ".fm2")
                candidate.write_bytes(edited_movie(lines, row_indices, config["trials"][index - 1]))
                row["candidate_path"] = candidate.relative_to(args.out).as_posix()
        with (args.out / "results.csv").open("w", newline="") as destination:
            writer = csv.DictWriter(destination, fieldnames=list(observations[0]))
            writer.writeheader()
            writer.writerows(observations)
        manifest["status"] = "complete"
        manifest["candidate_sha256"] = {p.name: digest(p.read_bytes()) for p in sorted(candidate_dir.glob("*.fm2"))}
        print(f"Completed baseline plus {len(config['trials'])} trials; outputs: {args.out}")
        print("Target deltas are observations, not verified run-time savings. See results.csv and run.json.")
    except Exception as exc:
        manifest.update(status="failed", error=str(exc))
        raise
    finally:
        manifest.update(finished_at=now(), wall_seconds=round(time.perf_counter() - started, 6))
        manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True, help="New output directory; existing directories are never overwritten")
    parser.add_argument("--movie", type=Path, default=ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    parser.add_argument("--rom", type=Path, default=ROOT / "roms/Super Mario Bros. (Japan, USA).nes")
    parser.add_argument("--runner", type=Path, default=ROOT / "external/nesl/build/nesl")
    parser.add_argument("--timeout", type=float, default=60)
    args = parser.parse_args()
    for field in ("config", "out", "movie", "rom", "runner"):
        setattr(args, field, getattr(args, field).expanduser().resolve())
    try:
        run(args)
    except (ValueError, KeyError, TypeError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(1, f"Harness error: {exc}\n")


if __name__ == "__main__":
    main()
