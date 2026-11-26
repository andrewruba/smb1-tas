#!/usr/bin/env python3
"""Audit E024's finite chain search from existing files; never run an emulator."""
import argparse
import collections
import csv
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E024/chain-001"
COMMIT = "075ae62fe258cf260f4ced7b4999aaaa13cda839"
PARENT_SHA = "7f7751122752bd406f89f8971afd6b662dd54d14b8086441b523dd019af70785"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def sha(path):
    result = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            result.update(chunk)
    return result.hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def load(path):
    return json.loads(path.read_text())


def ram_state(data):
    assert len(data) == 2048
    addresses = dict(xsub=0x400, y=0xce, y_high=0xb5, state=0x1d, facing=0x33,
                     scroll=0x6ff, timer=0x789, lift_y=0xd2, lift_dummy=0x41a,
                     player_left=0x4ac, lift_right=0x4be, lift_collision=0x3a5)
    return dict({k: data[a] for k, a in addresses.items()},
                x=256 * data[0x6d] + data[0x86], camera=256 * data[0x71a] + data[0x71c])


def normal_ram(data):
    s = ram_state(data)
    return (tuple(data[a] for a in (0x75f, 0x75c, 0x74e, 0x770, 0x772, 0xe)) == (3, 1, 2, 1, 3, 8)
            and s["y_high"] == 1 and s["state"] == 3 and s["facing"] == 1
            and s["x"] == 1017 and s["y"] >= 32 and s["scroll"] in (1, 2, 3))


def integer_row(row, text_fields):
    return {k: v if k in text_fields else int(v) for k, v in row.items()}


def scheduled_mask(offset, row):
    mask = row["horizontal"] if offset <= row["lead"] + row["duration"] else 0
    return mask + (1 if row["lead"] < offset <= row["lead"] + row["hold"] else 0)


def collect():
    m = load(OUT / "run.json")
    c = load(OUT / "config.json")
    result = load(OUT / "rounds.json")
    assert m["status"] == "complete" and m["git"]["commit"] == COMMIT
    assert m["automatic_controls"] == c["automatic_controls"] == result["automatic_controls"] == 2
    assert result["restoration_control_passed"] is True
    assert m["result"] == result and m["config"] == c
    assert (OUT / "complete.txt").read_text() == "ok\n"
    chain = module("e024_chain_audit_driver", HERE / "chain.py")
    assert c == chain.config()
    h = chain.h
    parent = Path(m["movie"])
    assert parent == chain.PARENT and sha(parent) == PARENT_SHA
    paths = dict(movie=parent, rom=ROOT / "roms/Super Mario Bros. (Japan, USA).nes",
                 runner=ROOT / "external/nesl/build/nesl", driver=HERE / "chain.py", worker=HERE / "chain.lua",
                 config=OUT / "config.json", job=OUT / "job.lua")
    assert m["hashes"]["rom"] == h.ROM_SHA256
    for key, path in paths.items():
        assert sha(path) == m["hashes"][key], (key, "provenance")
    for name in ("chain.py", "chain.lua"):
        frozen = subprocess.check_output(["git", "show", COMMIT + ":experiments/E024-vine-lift-phase/" + name], cwd=ROOT)
        assert digest(frozen) == sha(HERE / name), (name, "committed search source")
    for name, expected in m["outputs_sha256"].items():
        assert sha(OUT / name) == expected, (name, "output hash")
    _, lines, indices, inputs = h.read_movie(parent)
    assert (OUT / "job.lua").read_text() == "return " + h.lua_value(dict(c, rom=str(paths["rom"]), out=str(OUT), inputs=inputs)) + "\n"
    branch_ram = bytes.fromhex((OUT / "branch-ram.hex").read_text())
    branch = ram_state(branch_ram)
    assert normal_ram(branch_ram)
    assert (branch["y"], branch["camera"], branch["scroll"], branch["timer"]) == (34, 979, 1, 24)
    baseline_ram = bytes.fromhex((OUT / "baseline-ram.hex").read_text())
    assert len(baseline_ram) == 2048 and len(inputs) >= c["last"]
    assert c["last"] == 12456 and c["max_wait_entries"] == 2304 and c["max_return_entries"] == 14400

    artifacts, artifact_masks, artifact_ram = {}, {}, {}
    assert len(m["artifacts"]) == len(result["artifacts"])
    for item, original in zip(m["artifacts"], result["artifacts"]):
        assert all(item[k] == v for k, v in original.items())
        stem = item["stem"]
        assert stem not in artifacts
        masks = bytes.fromhex((OUT / (stem + ".path.hex")).read_text())
        data = bytes.fromhex((OUT / (stem + ".ram.hex")).read_text())
        state = ram_state(data)
        assert len(masks) == item["frame"] - c["branch"]
        assert all(state[k] == item[k] for k in state)
        assert digest(masks) == item["masks_sha256"] and digest(data) == item["ram_sha256"]
        movie = OUT / (stem + ".fm2")
        assert sha(movie) == item["movie_sha256"]
        assert movie.read_bytes() == h.edited_movie(lines, indices, dict(edits=chain.compress_edits(c["branch"], masks)))
        _, _, _, replay = h.read_movie(movie)
        assert replay[:c["branch"]] == inputs[:c["branch"]]
        assert replay[item["frame"]:] == inputs[item["frame"]:]
        assert len(replay) == len(inputs)
        assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(replay, inputs))
        assert bytes(row[1] for row in replay[c["branch"]:item["frame"]]) == masks
        artifacts[stem], artifact_masks[stem], artifact_ram[stem] = item, masks, data

    with (OUT / "waits.csv").open() as f:
        waits = [integer_row(row, {"reason"}) for row in csv.DictReader(f)]
    grouped_waits = {round_: list(rows) for round_, rows in itertools.groupby(waits, lambda r: r["round"])}
    returns = []
    text = {"landing_stem", "id", "reason", "input_hex", "ram_sha256", "input_sha256"}
    with (OUT / "returns.raw.csv").open() as raw_f, (OUT / "returns.csv").open() as compact_f:
        raw_rows, compact_rows = csv.DictReader(raw_f), csv.DictReader(compact_f)
        for raw, compact in itertools.zip_longest(raw_rows, compact_rows):
            assert raw is not None and compact is not None
            data = bytes.fromhex(raw.pop("ram_hex"))
            assert all(compact[k] == v for k, v in raw.items())
            assert digest(data) == compact["ram_sha256"]
            suffix = bytes.fromhex(compact["input_hex"])
            assert digest(suffix) == compact["input_sha256"]
            row = integer_row(compact, text)
            state = ram_state(data)
            assert all(row[k] == state["timer" if k == "climb_timer" else k]
                       for k in ("x", "y", "y_high", "state", "facing", "camera", "scroll", "climb_timer"))
            assert row["end_frame"] - row["branch_frame"] == len(suffix)
            assert row["lead"] in c["leads"] and row["hold"] in c["holds"] and row["duration"] in c["holds"]
            assert row["horizontal"] in c["horizontals"]
            assert row["id"] == f"l{row['lead']:02d}-a{row['hold']:02d}-r{row['duration']:02d}-{'r' if row['horizontal'] == 128 else 'rb'}"
            contact = row["first_contact_frame"]
            base_length = contact - row["branch_frame"] if contact >= 0 else len(suffix)
            assert 1 <= base_length <= c["return_horizon"]
            assert suffix[:base_length] == bytes(scheduled_mask(k, row) for k in range(1, base_length + 1))
            if contact >= 0:
                assert 1 <= len(suffix) - base_length <= c["confirmation_frames"]
                assert not any(suffix[base_length:])
            if row["goal"]:
                assert row["reason"] == "confirmed_normal" and normal_ram(data) and row["climb_timer"] == 0
                assert len(suffix) - base_length == 2
            returns.append(row)
    grouped_returns = {round_: list(rows) for round_, rows in itertools.groupby(returns, lambda r: r["round"])}
    assert len(waits) == result["wait_entries"] <= c["max_wait_entries"]
    assert len(returns) == result["return_entries"] <= c["max_return_entries"]
    assert 1 <= len(result["rounds"]) <= c["rounds"]
    current_masks, current_frame, current_state = b"", c["branch"], branch
    summaries, completed, ordinary_delta, teleport_delta = [], 0, 0, 0
    for number, report in enumerate(result["rounds"], 1):
        assert report["round"] == number and report["branch_frame"] == current_frame
        assert report["start"] == current_state
        wr = grouped_waits[number]
        assert [r["wait"] for r in wr] == list(range(c["wait_min"], c["wait_max"] + 1))
        assert len(wr) == report["wait_entries"] == 288
        assert all((r["branch_frame"], r["start_camera"], r["start_y"], r["start_scroll"]) ==
                   (current_frame, current_state["camera"], current_state["y"], current_state["scroll"]) for r in wr)
        assert sum(r["wait_valid"] for r in wr) == report["valid_waits"]
        positive = [r for r in wr if r["camera_delta"] > 0 and r["reason"] != "bad_correction"]
        assert len(positive) == report["positive_corrections"]
        for r in positive:
            assert r["placement_x"] > 8 * 256 and r["correction_frame"] == r["placement_frame"] + 1
            assert r["placement_frame"] == current_frame + r["wait"] + 1
            assert r["correction_camera"] <= r["correction_x"] <= r["correction_camera"] + 2
            assert r["camera_delta"] == r["correction_camera"] - r["placement_camera"]
        landings = [r for r in wr if r["landing_frame"] >= 0]
        assert len(landings) == report["valid_landing_entries"]
        assert all(32 <= r["landing_y"] <= 176 and r["reason"] == "landing" for r in landings)
        selected, used = [], set()
        for target in c["targets"]:
            available = [r for r in landings if r["wait"] not in used]
            if not available:
                continue
            chosen = min(available, key=lambda r: (abs(r["landing_y"] - target), r["landing_frame"], r["wait"]))
            used.add(chosen["wait"])
            stem = f"round-{number:02d}-landing-{target:03d}"
            a = artifacts[stem]
            assert a["wait"] == chosen["wait"] and a["target"] == target and a["frame"] == chosen["landing_frame"]
            assert (a["y"], a["camera_delta"], a["lift_y"], a["lift_dummy"], a["player_left"], a["lift_right"]) == tuple(
                chosen[k] for k in ("landing_y", "camera_delta", "lift_y", "lift_dummy", "player_left", "lift_right"))
            expected = current_masks + bytes(chosen["wait"]) + b"\xc0" + bytes(chosen["landing_frame"] - chosen["placement_frame"])
            assert artifact_masks[stem] == expected
            d = artifact_ram[stem]
            assert d[0x12] != 0 and d[0x19] == 39 and d[0xb9] == 1 and d[0x3a5] == 3
            assert a["state"] == 0 and a["y_high"] == 1 and a["y"] == a["lift_y"] - 32
            assert all(a[k] == v for k, v in report["selected_landings"][len(selected)].items())
            selected.append(stem)
        rr = grouped_returns.get(number, [])
        assert len(rr) == report["return_entries"] == 600 * len(selected)
        expected_order = [(stem, lead, hold, duration, horizontal) for stem in selected for lead in c["leads"]
                          for hold in c["holds"] for duration in c["holds"] for horizontal in c["horizontals"]]
        assert [(r["landing_stem"], r["lead"], r["hold"], r["duration"], r["horizontal"]) for r in rr] == expected_order
        for r in rr:
            a = artifacts[r["landing_stem"]]
            assert (r["branch_frame"], r["wait"], r["target"]) == (a["frame"], a["wait"], a["target"])
        goals = [r for r in rr if r["goal"]]
        assert len(goals) == report["return_goals"]
        summary = dict(round=number, branch_frame=current_frame, start_camera=current_state["camera"],
                       start_y=current_state["y"], saved_scroll=current_state["scroll"],
                       wait_entries=len(wr), stable_waits=report["valid_waits"],
                       positive_corrections=len(positive), valid_landings=len(landings),
                       landing_wait_range=[min(r["wait"] for r in landings), max(r["wait"] for r in landings)] if landings else None,
                       return_entries=len(rr), confirmed_returns=len(goals),
                       return_reasons=dict(sorted(collections.Counter(r["reason"] for r in rr).items())),
                       selected_landings=[artifacts[s] for s in selected])
        if goals:
            winner = min(goals, key=lambda r: (r["scroll"], r["end_frame"], abs(r["y"] - 48), r["wait"],
                         artifact_masks[r["landing_stem"]] + bytes.fromhex(r["input_hex"]), r["id"]))
            stem = f"round-{number:02d}-normal"
            a = artifacts[stem]
            assert all(a[k] == v for k, v in report["chosen"].items())
            assert (a["id"], a["wait"], a["frame"], a["landing_stem"]) == (
                winner["id"], winner["wait"], winner["end_frame"], winner["landing_stem"])
            assert artifact_masks[stem] == artifact_masks[winner["landing_stem"]] + bytes.fromhex(winner["input_hex"])
            assert a["ram_sha256"] == winner["ram_sha256"]
            correction = artifacts[winner["landing_stem"]]
            teleport_delta += correction["camera_delta"]
            ordinary_delta += a["camera"] - correction["camera"]
            summary.update(chosen=a, teleport_camera_delta=correction["camera_delta"],
                           ordinary_camera_delta=a["camera"] - correction["camera"])
            current_masks, current_frame, current_state = artifact_masks[stem], a["frame"], ram_state(artifact_ram[stem])
            completed += 1
        else:
            assert number == len(result["rounds"])
            summary["stop_reason"] = report["stop_reason"]
            if landings:
                failure = min(landings, key=lambda r: (abs(r["landing_y"] - 80), r["landing_frame"], r["wait"]))
                expected = current_masks + bytes(failure["wait"]) + b"\xc0" + bytes(failure["landing_frame"] - failure["placement_frame"])
                assert artifact_masks["candidate"] == expected
                teleport_delta += failure["camera_delta"]
            else:
                failure = wr[0]
                remaining = failure["end_frame"] - current_frame
                suffix = bytes(failure["wait"]) + b"\xc0" + bytes(max(0, remaining - failure["wait"] - 1)) if failure["placement_frame"] >= 0 else bytes(remaining)
                assert artifact_masks["candidate"] == current_masks + suffix
                teleport_delta += max(0, failure["camera_delta"])
            summary["failure_trial"] = failure
        summaries.append(summary)
    assert completed == result["rounds_completed"]
    assert result["final_frame"] == artifacts["candidate"]["frame"]
    assert result["final_state"] == ram_state(artifact_ram["candidate"])
    assert result["final_camera"] - branch["camera"] == teleport_delta + ordinary_delta
    return dict(experiment="E024", search="chain-001", search_commit=m["git"],
                manifest_sha256=sha(OUT / "run.json"), provenance_sha256=m["hashes"],
                output_hashes_sha256={k: v for k, v in m["outputs_sha256"].items()
                                      if k in ("waits.csv", "returns.csv", "returns.raw.csv", "rounds.json", "branch-ram.hex", "baseline-ram.hex")},
                automatic_controls=2, worker_restoration_assertions_passed=True,
                branch_ram_sha256=digest(branch_ram), baseline_ram_sha256=digest(baseline_ram),
                bounds=dict(rounds=c["rounds"], max_wait_entries=c["max_wait_entries"], max_return_entries=c["max_return_entries"], baseline_horizon=c["last"]),
                wait_entries=len(waits), return_entries=len(returns), rounds_completed=completed,
                stop_reason=result["stop_reason"], start_camera=branch["camera"], final_camera=result["final_camera"],
                teleport_camera_delta=teleport_delta, ordinary_camera_delta=ordinary_delta,
                rounds=summaries, final_candidate=artifacts["candidate"],
                scope="Native finite controller search only; original-start native/FCEUX playback and instruction verification are separate. No full-run or next-section timing claim.")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    product = (json.dumps(collect(), indent=2) + "\n").encode()
    path = HERE / "evidence/chain-summary.json"
    if a.write:
        path.parent.mkdir(exist_ok=True)
        with path.open("xb") as f:
            f.write(product)
    else:
        assert path.read_bytes() == product
    print("Audited chain provenance, finite bounds, input paths, selection ranking and retained RAM hashes.")


if __name__ == "__main__":
    main()
