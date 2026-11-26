#!/usr/bin/env python3
"""Offline source-bound arithmetic and retained-data checks; no emulation."""
import csv
import hashlib
import json
from fractions import Fraction as F
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).parent
PINS = {
    "external/smb1-disassembly/src/prg.asm": "01045d7224bf75aea8012047d2cc58505366c0e717b687fda1b1c1a84488a137",
    "local/reference/smb1-disassembly/smb1.lst": "7632fbed440361dad1e447dbbdc9bd3896b1540e541504e7de195b6a1084eee3",
    "local/experiments/E025/fresh-r000-001/trace.csv": "558082d7de5a2e64159893bd3df96615c9a5f66593e85c964a45489f894a919c",
    "local/experiments/E025/fresh-r000-001/columns.csv": "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477",
    "experiments/E043-screen-edge-ending/offset-cost-bound.md": "63e2ee08b447eabc2f8b0e80d7793f598e4b9cfda3c46a8310ed016c8faf6cd2",
}
for name, expected in PINS.items():
    assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == expected, name
rows = {int(r["frame"]): {k: int(v) for k, v in r.items()}
        for r in csv.DictReader((ROOT / "local/experiments/E025/fresh-r000-001/trace.csv").open())}
clock = lambda r: 100*r["clock0"] + 10*r["clock1"] + r["clock2"]
assert (rows[10979]["x"], rows[10979]["x_sub"], rows[10979]["speed"]) == (40, 0, 0)
for f in range(10979, 12475):
    assert clock(rows[f]) == 400 - (f - 10979)//24, f
for f in range(10980, 12956):
    assert rows[f]["interval"] == (rows[f-1]["interval"] - 1) % 21, f
for frame, task in ((12476, 2), (12815, 3), (12847, 4), (12955, 5)):
    assert rows[frame]["star_task"] == task and rows[frame-1]["star_task"] < task
assert rows[12828]["interval"] == 0 and rows[12829]["interval"] == 20
assert (rows[13122]["world"], rows[13122]["level"], rows[13122]["engine"], rows[13122]["x"]) == (7, 2, 8, 40)
star = lambda r: any(r[f"enemy_flag{i}"] and r[f"enemy_id{i}"] == 49 for i in range(6))
assert not star(rows[12414]) and star(rows[12415])
assert rows[12414]["camera_page"]*256 + rows[12414]["camera_x"] == 3199
assert rows[12415]["camera_page"]*256 + rows[12415]["camera_x"] == 3201
columns = {int(r["world_column"])*16: bytes.fromhex(r["tiles_hex"])
           for r in csv.DictReader((ROOT / "local/experiments/E025/fresh-r000-001/columns.csv").open())
           if int(r["visit"]) == 12}
tile = lambda x, y: columns[x//16*16][(y-32)//16]
for cam in range(3200, 3208):
    assert tile(cam+3, 192) == tile(cam+12, 192) == 97
    assert tile(cam+2, 184) == 97
for cam in range(3187, 3198):
    assert tile(cam+2, 184) == 0 and tile(cam+13, 184) == 97
assert tile(3232, 176) == 0 and tile(3248, 176) == 97
assert all(all(t == 0 for t in columns[x][:11]) for x in range(0, 240, 16))

ceil = lambda x: -((-x.numerator)//x.denominator)
def bound(camera, ending_delay):
    charged = max(0, 3446-camera-113)
    loss = F(3, 2)*charged
    contact = 10979 + ceil((F(3446-40) + F(95, 4) + loss)/F(5, 2))
    contact_clock = 400 - (contact-1-10979)//24
    task4 = contact + ending_delay + contact_clock + 33
    return {"camera_max": camera, "charged_frames_min": charged,
            "offset_loss_px_min": float(loss), "contact_min": contact,
            "clock_at_earliest_contact": contact_clock,
            "contact_to_task2_min": ending_delay, "task4_min": task4,
            "required_task4": 12828, "miss_by": task4-12828}
result = {
    "kind": "conditional source lower bounds; no new controller histories or emulator runs",
    "checks": {"running_clock_samples": 1496, "interval_transitions": 1976,
               "star_spawn_pair": [12414, 12415], "loaded_low_wrap_cameras": 8,
               "immediate_side_geometry_cameras": 11},
    "bounds": {
        "high_first_switch": bound(3207, 62),
        "low_loaded_first_switch": bound(3207, 42),
        "low_immediate_side_even_granting_unloaded_star": bound(3197, 24),
        "low_second_switch_even_granting_immediate_end": bound(3211, 48),
    },
    "input_sha256": PINS,
}
for name in ("experiments/E031-position-camera-discovery/SOURCE_AUDIT.md",
             "experiments/E031-position-camera-discovery/README.md",
             "experiments/E031-position-camera-discovery/evidence/summary.json",
             "experiments/E016-bill-synchronization/pace-control/README.md",
             "experiments/E016-bill-synchronization/pace-control/run-summary.json"):
    result["input_sha256"][name] = hashlib.sha256((ROOT/name).read_bytes()).hexdigest()
encoded = json.dumps(result, indent=2) + "\n"
import sys
if "--write" in sys.argv:
    (OUT / "bounds.json").write_text(encoded)
else:
    assert (OUT / "bounds.json").read_text() == encoded
print(json.dumps({"status": "pass", "bounds": result["bounds"], "checks": result["checks"]}, indent=2))
