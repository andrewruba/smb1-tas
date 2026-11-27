#!/usr/bin/env python3
"""Catalog the measured 8-1 route and its scoped transport bounds."""
import argparse
import csv
import json
import math

from observe import HERE, ROOT, check, sha, snapshots, verify

BASELINE = ROOT / "local/experiments/E025/fresh-r000-001/trace.csv"
DONOR = ROOT / "local/experiments/E068/donor-001"


def signed(value):
    return value - 256 if value >= 128 else value


def player(ram):
    return dict(x=256 * ram[0x6d] + ram[0x86] + (ram[0x400] >> 4) / 16,
                y=ram[0xce], y_page=ram[0xb5], mode=ram[0xe], pose=ram[0x1d],
                speed=signed(ram[0x57]), vertical_speed=signed(ram[0x9f]),
                clock=int("".join(str(digit) for digit in ram[0x7f8:0x7fb])),
                interval=ram[0x77f], star_task=ram[0x746], fireworks_raw=ram[0x6d7])


def enemy(ram, slot):
    return dict(slot=slot, id=ram[0x16 + slot], active=ram[0x0f + slot],
                x=256 * ram[0x6e + slot] + ram[0x87 + slot] + (ram[0x401 + slot] >> 4) / 16,
                y=ram[0xcf + slot], state=ram[0x1e + slot],
                speed=signed(ram[0x58 + slot]), direction=ram[0x46 + slot])


def stage(ram, level):
    return (ram[0x75f], ram[0x75c], ram[0x770], ram[0x772], ram[0x74e]) == (7, level, 1, 3, 1)


def duration(events):
    order = ("8-1 control", "flag", "castle countdown", "clock finished",
             "six-interval timer", "next-level load", "8-2 control")
    return {f"{first} to {last}": events[last] - events[first]
            for first, last in zip(order, order[1:])}


def catalog():
    check()
    validation = verify(DONOR)
    report = json.loads((DONOR / "run.json").read_text())
    assert report["status"] == "complete"
    for name in ("trace.csv", "contacts.csv", "movie.fm2", "complete.txt"):
        assert sha(DONOR / name) == report["output_sha256"][name]
    trace = dict(snapshots(DONOR / "trace.csv"))
    contacts = []
    with (DONOR / "contacts.csv").open() as stream:
        for row in csv.DictReader(stream):
            if row["kind"] in ("stomp", "flag"):
                contacts.append((int(row["frame"]), row["kind"], int(row["slot"]),
                                 bytes.fromhex(row["ram_hex"])))
    late_contacts = [
        dict(frame=frame, before=player(ram), after=player(trace[frame]),
             enemy_before=enemy(ram, slot), enemy_after=enemy(trace[frame], slot))
        for frame, kind, slot, ram in contacts if kind == "stomp" and slot == 1
        and ram[0x16 + slot] == 2 and ram[0xcf + slot] >= 194
    ]
    assert len(late_contacts) == 3
    flag_frame, _, _, flag_ram = next(row for row in contacts if row[1] == "flag")
    donor = {
        "8-1 control": next(f for f, ram in trace.items() if stage(ram, 0) and ram[0xe] == 8),
        "flag": flag_frame,
        "castle countdown": next(f for f, ram in trace.items() if stage(ram, 0) and ram[0x746] == 2),
        "clock finished": next(f for f, ram in trace.items() if stage(ram, 0) and ram[0x746] == 3),
        "six-interval timer": next(f for f, ram in trace.items() if stage(ram, 0) and ram[0x746] == 4),
        "next-level load": next(f for f, ram in trace.items() if ram[0x75f] == 7 and ram[0x75c] == 1),
        "8-2 control": next(f for f, ram in trace.items() if stage(ram, 1) and ram[0xe] == 8),
    }
    base = {}
    spawn = None
    with BASELINE.open() as stream:
        for row in csv.DictReader(stream):
            frame, world, level, mode, task, engine, star = (
                int(row[key]) for key in ("frame", "world", "level", "mode", "task", "engine", "star_task")
            )
            if world != 7 or mode != 1:
                continue
            if level == 0 and task == 3:
                if engine == 8:
                    base.setdefault("8-1 control", frame)
                if engine in (4, 5):
                    base.setdefault("flag", frame)
                    events = {2: "castle countdown", 3: "clock finished", 4: "six-interval timer"}
                    if star in events:
                        base.setdefault(events[star], frame)
                if int(row["enemy_flag0"]) and row["enemy_id0"] == "2":
                    x = 256 * int(row["enemy_page0"]) + int(row["enemy_x0"])
                    if frame > 9500 and x == 4528 and spawn is None:
                        spawn = frame
            if level == 1:
                base.setdefault("next-level load", frame)
                if task == 3 and engine == 8:
                    base.setdefault("8-2 control", frame)
    exact_donor_launch, _, final_contact = late_contacts
    early_x = exact_donor_launch["enemy_after"]["x"]
    final_x = final_contact["enemy_before"]["x"]
    final_actor_birth = next(
        f for f, ram in trace.items() if f > 17100 and enemy(ram, 1)["active"]
        and enemy(ram, 1)["id"] == 2 and enemy(ram, 1)["x"] == 4528
    )
    assert all(enemy(trace[frame], 1)["id"] == 2 and enemy(trace[frame], 1)["active"]
               for frame in range(final_actor_birth, flag_frame + 1))
    walk_steps = math.ceil((final_x - 4528) / 0.5)
    shell_steps = math.ceil((final_x - early_x) / 3)
    engine5 = next(f for f, ram in trace.items() if f > flag_frame and ram[0xe] == 5)
    timer_frame = donor["six-interval timer"]
    music_started = next(f for f, ram in trace.items() if f > flag_frame and ram[0x7b1] == 32)
    timer_expired = next(f for f, ram in trace.items() if f > timer_frame and ram[0x796] == 0)
    music_ended = next(f for f, ram in trace.items() if f > music_started and ram[0x7b1] == 0)
    tail_diff = (donor["8-2 control"] - donor["flag"]) - (base["8-2 control"] - base["flag"])
    return {
        "definition_commit": report["commit"],
        "verification": validation,
        "replay_output_sha256": report["output_sha256"],
        "donor": donor,
        "r000": base,
        "elapsed_8-1_to_8-2_deficit": (donor["8-2 control"] - donor["8-1 control"])
                                       - (base["8-2 control"] - base["8-1 control"]),
        "stages_donor": duration(donor),
        "stages_r000": duration(base),
        "donor_postflag_delta": tail_diff,
        "donor_ending_gates": {
            "fireworks_raw_at_countdown": trace[donor["castle countdown"]][0x6d7],
            "end_music_started": music_started, "end_music_buffer_cleared": music_ended,
            "six_interval_timer_expired": timer_expired,
            "extra_wait_after_timer_expired": music_ended - timer_expired,
        },
        "donor_flag": dict(before=player(flag_ram), after=player(trace[flag_frame]),
                           frame_engine5=engine5, frames_to_engine5=engine5 - flag_frame),
        "beetle_spawn_donor": dict(frame=final_actor_birth, **enemy(trace[final_actor_birth], 1)),
        "beetle_contacts_donor": late_contacts,
        "walking_bound": {"spawn_r000": spawn, "target_x": final_x,
                          "minimum_updates": walk_steps, "target_at_earliest": spawn + walk_steps,
                          "late_vs_r000_flag_even_before_bounce": spawn + walk_steps - base["flag"]},
        "single_right_kick_relaxation": {
            "start_enemy_x": early_x, "min_update_count": shell_steps,
            "min_separation_at_target_with_equal_start_x": shell_steps * (3 - 2.5),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    evidence = HERE / "evidence.json"
    payload = json.dumps(catalog(), indent=2) + "\n"
    if args.write:
        evidence.write_text(payload)
    else:
        assert evidence.read_text() == payload, "retained evidence differs"
        print("E068 replay evidence and timing comparisons match.")
