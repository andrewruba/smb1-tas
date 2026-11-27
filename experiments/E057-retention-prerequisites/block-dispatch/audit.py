#!/usr/bin/env python3
"""Offline source pins and retained R000 terrain inventory; no emulator calls."""
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in Path(__file__).resolve().parents if (p / 'toolchain.json').is_file())
SOURCE = ROOT / "external/smb1-disassembly/src/prg.asm"
COLUMNS = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
source = SOURCE.read_text()


def section(start, end):
    return source.split(start + ":", 1)[1].split(end + ":", 1)[0]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


dispatch = [int(v, 16) for v in re.findall(
    r"\$([0-9a-f]{2})", "\n".join(line.split(";", 1)[0] for line in
    section("BrickQBlockMetatiles", "BlockBumpedChk").splitlines()))]
assert dispatch == [0xc1, 0xc0, 0x5f, 0x60, 0x55, 0x56, 0x57,
                    0x58, 0x59, 0x5a, 0x5b, 0x5c, 0x5d, 0x5e]
assert re.search(r"JSR CheckTopOfBlock[\s\S]+LDA \$05[\s\S]+JSR BlockBumpedChk",
                 section("BumpBlock", "MushFlowerBlock"))
assert "CMP #$c2" in section("CheckTopOfBlock", "SpawnBrickChunks")
assert "JSR RemoveCoin_Axe" in section("CheckTopOfBlock", "SpawnBrickChunks")
assert "JSR SetupJumpCoin" in section("CheckTopOfBlock", "SpawnBrickChunks")
assert "STA $05" in section("PutBlockMetatile", "MetatileGraphics_Low")
# These complete routines, including their internal labels, never restore $05.
for start, end in [("SetupJumpCoin", "MiscObjectsCore"),
                   ("GiveOneCoin", "SetupPowerUp"),
                   ("PrintStatusBarNumbers", "UpdateTopScore")]:
    code = "\n".join(line.split(";", 1)[0] for line in section(start, end).splitlines())
    assert not re.search(r"\b(?:STA|STX|STY|INC|DEC|ASL|LSR|ROL|ROR)\s+\$05\b", code), start

item_tiles = {0xc1, 0x60, 0x55, 0x56, 0x57, 0x59, 0x5a, 0x5b, 0x5c, 0x5e}
locations, under_coins = {}, {}
rows = 0
with COLUMNS.open() as handle:
    for row in csv.DictReader(handle):
        rows += 1
        tiles = bytes.fromhex(row["tiles_hex"])
        assert len(tiles) == 13
        for i, tile in enumerate(tiles):
            if tile not in dispatch and not (i and tiles[i - 1] == 0xc2 and tile):
                continue
            key = (int(row["visit"]), int(row["world_column"]) * 16, 32 + i * 16, tile)
            fact = dict(visit=key[0], world=int(row["world"]) + 1,
                        level=int(row["level"]) + 1, x=key[1], y=key[2],
                        tile=f"{tile:02x}", first_frame=int(row["frame"]))
            if tile in dispatch:
                locations.setdefault(key, fact)
            if i and tiles[i - 1] == 0xc2 and tile:
                under_coins.setdefault(key, fact)

facts = {
    "scope": "Offline source and saved R000 loaded columns only; no gameplay",
    "source_sha256": sha(SOURCE),
    "columns_sha256": sha(COLUMNS),
    "column_rows": rows,
    "dispatch_tiles": [f"{t:02x}" for t in dispatch],
    "dispatch_locations_count": len(locations),
    "item_or_vine_locations_count": sum(k[3] in item_tiles for k in locations),
    "coin_above_dispatch_locations": [v for k, v in sorted(under_coins.items()) if k[3] in dispatch],
    "coin_above_item_or_vine_locations": [v for k, v in sorted(under_coins.items()) if k[3] in item_tiles],
    "coin_above_nonblank_locations_count": len(under_coins),
    "coin_above_ordinary_brick_locations": [v for k, v in sorted(under_coins.items()) if k[3] in {0x51, 0x52}],
    "item_or_vine_locations": [v for k, v in sorted(locations.items()) if k[3] in item_tiles],
    "nametable_high_range": ["20", "21", "22", "23", "24", "25", "26", "27"],
    "nametable_high_matches_dispatch": False,
}
assert not set(range(0x20, 0x28)) & set(dispatch)
import argparse
p=argparse.ArgumentParser();p.add_argument('--write',action='store_true');args=p.parse_args()
rendered=json.dumps(facts,indent=2)+'\n'
if args.write: (HERE/'facts.json').write_text(rendered)
else: assert (HERE/'facts.json').read_text()==rendered
print(json.dumps({k: v for k, v in facts.items() if not isinstance(v, list)}, indent=2))
print("Coin above any dispatch tile:", len(facts["coin_above_dispatch_locations"]))
