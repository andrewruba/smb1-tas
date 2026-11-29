local out = assert(os.getenv("SMB1_CADENCE_OUT"))
local limit = 17868
assert(rom.gethash("md5"):lower() == "8e3630186e35d477231bf8fd50e54cdd", "ROM mismatch")
emu.setreadonly(true)
emu.speedmode("maximum")

local events = {
    {"nmi", 0x8082}, {"polls", 0x8e5c}, {"ticks", 0x8102},
    {"area_init", 0x8fe4}, {"screen_reset", 0x88a5}
}
local fields = {
    {"world", 0x075f}, {"level", 0x075c}, {"mode", 0x0770}, {"task", 0x0772},
    {"engine", 0x000e}, {"interval", 0x077f}, {"pointer", 0x0750},
    {"warp", 0x06d6}, {"screen", 0x073c}, {"screen_timer", 0x07a0},
    {"timer_control", 0x0747}, {"paused", 0x0776}
}
local stream = assert(io.open(out .. "/trace.csv", "w"))
local count = {}
stream:write("frame,lag")
for index, event in ipairs(events) do
    local slot = index
    count[slot] = 0
    memory.registerexec(event[2], function() count[slot] = count[slot] + 1 end)
    stream:write("," .. event[1])
end
for _, field in ipairs(fields) do stream:write("," .. field[1]) end
stream:write("\n")

emu.registerafter(function()
    local row = {emu.framecount(), emu.lagged() and 1 or 0}
    for index in ipairs(events) do
        row[#row + 1] = count[index]
        count[index] = 0
    end
    for _, field in ipairs(fields) do row[#row + 1] = memory.readbyte(field[2]) end
    stream:write(table.concat(row, ",") .. "\n")
end)
while emu.framecount() < limit do emu.frameadvance() end
emu.registerafter(nil)
for _, event in ipairs(events) do memory.registerexec(event[2], nil) end
stream:close()
local marker = assert(io.open(out .. "/complete.txt", "w"))
marker:write("ok\n")
marker:close()
emu.exit()
