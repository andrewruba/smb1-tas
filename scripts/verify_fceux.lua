-- Replay verification for the pinned SMB1 baseline, not a timing endpoint detector.
local root = assert(os.getenv("SMB1_TAS_ROOT"), "Set SMB1_TAS_ROOT to the repository path")
assert(rom.gethash("md5"):lower() == "8e3630186e35d477231bf8fd50e54cdd", "ROM checksum mismatch")
emu.setreadonly(true)
emu.speedmode("maximum")
local csv = assert(io.open(root .. "/local/fceux-baseline.csv", "w"))
csv:write("steps,emulator_frame,world_index,level_index,mode,mode_task,world_end_timer\n")
local read = memory.readbyte
local finished = false
local observed_frame = 0
for step = 1, 22000 do
    emu.frameadvance()
    local world, level = read(0x075f), read(0x075c)
    local mode, task, timer = read(0x0770), read(0x0772), read(0x07a1)
    csv:write(string.format("%d,%d,%d,%d,%d,%d,%d\n", step, emu.framecount(), world, level, mode, task, timer))
    if step >= 17868 and world == 7 and level == 3 and mode == 2 and task == 4 and timer == 0 then
        finished = true
        observed_frame = emu.framecount()
        break
    end
end
gui.savescreenshotas(root .. "/local/fceux-baseline-ending.png")
emu.frameadvance()
csv:close()
local result = assert(io.open(root .. "/local/fceux-baseline-result.txt", "w"))
result:write(string.format("ending_reached=%s\nending_observed_at_emulator_frame=%d\n", tostring(finished), observed_frame))
result:close()
print("Baseline ending reached: " .. tostring(finished))
emu.speedmode("normal")
emu.exit()
