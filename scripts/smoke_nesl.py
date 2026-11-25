#!/usr/bin/env python3
"""Check the local nesl build with an original, tiny NROM test program."""
from pathlib import Path
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parents[1]
RUNNER = ROOT / "external/nesl/build/nesl"


def main():
    if not RUNNER.is_file():
        raise SystemExit("Build nesl first; see docs/SETUP.md")
    # Original 6502 code: initialize the stack and repeatedly increment $00.
    # SEI; CLD; LDX #$FF; TXS; LDA #0; STA $00; INC $00; JMP $8009.
    code = bytes.fromhex("78 d8 a2 ff 9a a9 00 85 00 e6 00 4c 09 80")
    prg = bytearray([0xEA] * 16384)
    prg[:len(code)] = code
    prg[-6:] = bytes.fromhex("00 80 00 80 00 80")
    rom = b"NES\x1a" + bytes([1, 1]) + bytes(10) + prg + bytes(8192)
    lua = """
assert(emu.nesl, 'Expected nesl')
for i = 1, 10 do emu.frameadvance() end
local state = savestate.create()
savestate.save(state)
local values = {}
for i = 1, 20 do
    emu.frameadvance()
    values[i] = memory.readbyte(0)
end
local final_frame = emu.framecount()
local changed = false
for i = 2, #values do
    if values[i] ~= values[1] then changed = true end
end
assert(changed, 'Test CPU program did not advance')
savestate.load(state)
for i = 1, 20 do
    emu.frameadvance()
    assert(memory.readbyte(0) == values[i], 'Savestate replay diverged')
end
assert(emu.framecount() == final_frame, 'Frame counter did not restore')
print('PASS: Lua, CPU execution, frame advance, memory reads, savestate replay')
"""
    local = ROOT / "local"
    local.mkdir(exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="nesl-smoke-", dir=local) as tmp:
        tmp = Path(tmp)
        (tmp / "test.nes").write_bytes(rom)
        (tmp / "test.lua").write_text(lua)
        subprocess.run(
            [str(RUNNER), str(tmp / "test.lua"), str(tmp / "test.nes")],
            check=True, timeout=20,
        )


if __name__ == "__main__":
    main()
