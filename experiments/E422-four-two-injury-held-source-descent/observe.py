#!/usr/bin/env python3
"""Read archived Super Mario Bros. plant and warp-pipe timing."""

import csv
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
MODULE = HERE.parent / "E384-four-two-pending-buzzy-destination/audit.py"
spec = importlib.util.spec_from_file_location("plant_observations", MODULE)
plants = importlib.util.module_from_spec(spec)
spec.loader.exec_module(plants)

PIPE_DEADLINE, MOUTH, CAMERA_LIMIT = 7160, 1348, 1216
HIT_DEADLINE, FIRST_MOVEMENT, LAST_MOVEMENT = PIPE_DEADLINE - 16, 52, 54
CAP, SOURCE_PLANT = 2.5, 1352
FIRST_SAMPLE = 7079


def read(path):
    return json.loads(path.read_text())


def pinned(label):
    folder = LOCAL / label
    receipt = read(folder / "validation.json")
    args = receipt["command"]
    return plants.pinned(folder, Path(args[args.index("--playmov") + 1]))


def fields(frame, ram):
    observation = plants.position(frame, ram)
    observation.update(raw=int.from_bytes(ram[0x57:0x58], "little", signed=True), size=ram[0x754],
                       power=ram[0x756], parity=ram[9] & 1, collision_timer=ram[0x785],
                       master_timer=ram[0x747], descent_timer=ram[0x6DE], injury_timer=ram[0x79E],
                       upward_speed=int.from_bytes(ram[0x9F:0xA0], "little", signed=True))
    return observation


def timing():
    src = ROOT / "external/smb1-disassembly/src/prg.asm"
    text = src.read_text()
    anchors = (
        ("ForceInjury:", "ExInjColRoutines:", ("LDX PlayerStatus", "LDA #$0a", "LDY #$ff", "STY TimerControl")),
        ("PlayerInjuryBlink:", "InitChangeSize:", ("CMP #$f0", "CMP #$c8", "JMP PlayerCtrlRoutine")),
        ("PlayerMovementSubs:", "OnGroundStateSub:", ("LDA PlayerChangeSizeFlag", "BNE NoMoveSub")),
        ("HandleChangeSize:", "ShrinkPlayer:", ("AND #%00000011", "CPY #$0a", "STY PlayerChangeSizeFlag")),
        ("VerticalPipeEntry:", "EnterSidePipe:", ("JSR ScrollHandler", "DEC ChangeAreaTimer")),
        ("HandlePipeEntry:", "ImpedePlayerMove:", ("LDA #$30", "STA GameEngineSubroutine")),
    )
    for first, last, instructions in anchors:
        block = text.split(first, 1)[1].split(last, 1)[0]
        assert all(instruction in block for instruction in instructions)
    # Grant every size-animation phase. The real actor test runs on even counter frames.
    phases = []
    for parity in range(4):
        first_tick = next(age for age in range(15, 19) if (age + parity) % 4 == 0)
        clearing = first_tick + 9 * 4
        phases.append(dict(hit_counter_mod_four=parity, first_draw=first_tick, clears=clearing,
                           first_move=clearing + 1, before_cleanup=max(0, LAST_MOVEMENT - clearing)))
    assert (min(row["first_move"] for row in phases), max(row["before_cleanup"] for row in phases)) == (52, 3)
    # The clock decrement occurs first in the NMI. A master value of 49
    # at pipe entry leaves it nonzero through the 48th descent update.
    cases = {value: sum(max(0, value - age) > 0 for age in range(1, 49)) for value in (0, 48, 49, 239)}
    assert list(cases.values()) == [0, 47, 48, 48]
    return dict(source_sha256=plants.digest(src), first_controller_call=16, latest_hit=HIT_DEADLINE,
                continuous_hold=cases, animation_phases=phases)


def observe_hit(frame, ram):
    if not FIRST_SAMPLE <= frame <= HIT_DEADLINE or ram[0x0E] != 8 or ram[0xB5] != 1:
        return None
    if tuple(ram[a] for a in (0x75F, 0x75C, 0x770, 0x772)) != (3, 1, 1, 3):
        return None
    result = fields(frame, ram)
    result["remaining_moves"] = max(0, min(LAST_MOVEMENT, PIPE_DEADLINE - frame) - FIRST_MOVEMENT + 1)
    result["granted_x_by_deadline"] = result["x"] + result["remaining_moves"] * CAP
    result["source_plants"] = [actor for actor in result["actors"] if actor["id"] == 13 and actor["x"] == SOURCE_PLANT]
    result["possible_standing_hit"] = result["parity"] == 0 and any(
        actor["x"] + 3 <= int(result["x"]) + 14 and int(result["x"]) + 2 <= actor["x"] + 13
        and actor["y"] + 14 <= result["y"] + 32 and result["y"] + 8 <= actor["y"] + 20
        for actor in result["source_plants"])
    return result


def summarize(iterable):
    stats = dict(checked=0, earliest=None, latest=None, best_camera_safe=None, best_joint=None,
                 live_powered=0, possible_standing_plant_hits=0)
    for frame, ram in iterable:
        item = observe_hit(frame, ram)
        if not item:
            continue
        stats["checked"] += 1
        stats["earliest"] = frame if stats["earliest"] is None else min(stats["earliest"], frame)
        stats["latest"] = frame if stats["latest"] is None else max(stats["latest"], frame)
        stats["live_powered"] += bool(item["power"])
        stats["possible_standing_plant_hits"] += item["possible_standing_hit"]
        if item["camera"] > CAMERA_LIMIT or item["destination"] != [47, 0]:
            continue
        best = stats["best_camera_safe"]
        if best is None or item["granted_x_by_deadline"] > best["granted_x_by_deadline"]:
            stats["best_camera_safe"] = item
        if item["granted_x_by_deadline"] >= MOUTH and item["possible_standing_hit"]:
            stats["best_joint"] = item
    return stats


def bulk(label):
    folder = LOCAL / label
    trace = folder / "trace.csv"
    receipt = read(folder / "run.json")
    hashes = receipt["hashes_sha256"]
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert hashes["rom"] == plants.ROM and hashes["movie"] == plants.digest(Path(receipt["movie"]))
    assert plants.digest(trace) == receipt["outputs_sha256"][trace.name]
    with trace.open(newline="") as handle:
        result = summarize((int(row["frame"]), bytes.fromhex(row["ram_hex"])) for row in csv.DictReader(handle))
    return dict(receipt_sha256=plants.digest(folder / "run.json"), trace_sha256=plants.digest(trace),
                trace_bytes=trace.stat().st_size, **result)


def compare():
    animation = timing()
    source_labels = ("E128/fceux-plant-free-approach-001", "E136/fceux-fast-001",
                     "E218/fceux-transfer-001", "E260/remake-control-001", "E260/remake-early-001",
                     "E311/fceux-transfer-001", "E320/fceux-closest-camera-001", "E320/fceux-earliest-distinct-entry-001")
    receipts = {label: pinned(label) for label in source_labels}
    archive = {label: dict(proof=proof, **summarize(rows.items())) for label, (rows, proof) in receipts.items()}
    for label in ("E136/brick-air-001", "E136/brick-roof-001"):
        archive[label] = bulk(label)
    early = receipts["E260/remake-early-001"][0]
    normal = receipts["E260/remake-control-001"][0]
    assert [tuple(early[f][a] for a in (0x6FF, 0x747, 0x785, 0x6DE, 0x750, 0x751)) for f in (7160, 7161, 7162)] == [
        (1, 0, 0, 48, 47, 0), (1, 0, 0, 47, 47, 0), (1, 0, 0, 46, 66, 8)]
    assert normal[7161][0x6DE] == 48 and normal[7208][0x6DE] == 1 and normal[7209][0x6DE] == 0
    assert normal[7236][0x0E] == 8 and normal[7236][0x750] == 47

    bearing = "p7063-h27-q7101-h20"
    rows, proof = plants.native(plants.NATIVE / "late-transfer-001", bearing,
                               plants.NATIVE / "gap-cross-001/candidates/j6978-h9-k7011-h7.fm2")
    source_plant = dict(proof=proof, samples=[fields(date, rows[date]) for date in (7147, 7148, 7152)])
    bearing_movie = plants.NATIVE / "late-transfer-001/candidates" / f"{bearing}.fm2"
    death, death_proof = plants.native(plants.NATIVE / "cam1217-001", "d7159-from1347-x21568-n11", bearing_movie)
    assert death[7155][0x0E] == 11 and death[7155][0x747] == 255
    source_plant["loss"] = dict(proof=death_proof, sample=fields(7155, death[7155]))
    assert sum(item["checked"] for item in archive.values()) <= 60_000

    bridge = fields(6982, receipts["E218/fceux-transfer-001"][0][6982])
    fast = fields(7121, receipts["E136/fceux-fast-001"][0][7121])
    assert (bridge["x"], fast["x"], fast["camera"], fast["collision_timer"]) == (915.8125, 1310.5, 1198, 0)
    ordinary_bridge_cap = bridge["x"] + CAP * (PIPE_DEADLINE - 6982 - 15)
    assert ordinary_bridge_cap == 1323.3125
    favorable_return_reset = fast["x"] + 1
    remaining = HIT_DEADLINE - fast["frame"] - 1
    favorable_return_reset += sum(min(40, (255 + 456 * t) // 256) / 16 for t in range(1, remaining + 1))
    assert favorable_return_reset == 1340.375
    return dict(animation=animation, archives=archive, late_plant=source_plant,
                early_pipe=[fields(f, early[f]) for f in (7160, 7161, 7162)],
                normal_pipe=[fields(f, normal[f]) for f in (7161, 7208, 7209, 7236)],
                arithmetical_approaches=dict(bridge=bridge, fast=fast, bridge_granted_x=ordinary_bridge_cap,
                                           fast_unheld_x=CAMERA_LIMIT + 112.9375,
                                           fast_granted_return_reset_x_at_hit_deadline=favorable_return_reset,
                                           earliest_hit_x_with_three_moves=MOUTH - CAP * 3))


if __name__ == "__main__":
    print(json.dumps(compare(), indent=2))
