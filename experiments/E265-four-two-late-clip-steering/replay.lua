local job = dofile(assert(os.getenv("E265_REPLAY_JOB")))
local keys = {"right", "left", "down", "up", "start", "select", "B", "A"}
local hex = {}
for value = 0, 255 do hex[value] = string.format("%02x", value) end

local function snapshot()
    local values = {}
    for address = 0, 2047 do values[address + 1] = hex[memory.readbyte(address)] end
    return table.concat(values)
end

local function buttons(mask)
    local result = {}
    for index, key in ipairs(keys) do
        local button = mask:sub(index, index)
        result[key] = button ~= "." and button ~= " "
    end
    return result
end

assert(rom.gethash("md5"):lower() == "8e3630186e35d477231bf8fd50e54cdd")
emu.setreadonly(true)
emu.speedmode("maximum")
while emu.framecount() < job.branch do
    assert(movie.playing())
    emu.frameadvance()
end
assert(snapshot() == job.root, "Original-start root mismatch")
movie.stop()
assert(snapshot() == job.root, "Stopping movie changed game state")
local branch = savestate.create()
savestate.save(branch)
savestate.persist(branch)

local trace = assert(io.open(job.out .. "/batch.csv", "w"))
trace:write("trial,frame,ram_hex\n")
for _, trial in ipairs(job.trials) do
    savestate.load(branch)
    assert(snapshot() == job.root, "Restored root mismatch")
    for index, pads in ipairs(job.pads) do
        joypad.set(1, buttons(trial.edits[index] or pads[1]))
        joypad.set(2, buttons(pads[2]))
        emu.frameadvance()
        local frame = job.branch + index
        if trial.control or job.checkpoints[frame] then
            trace:write(trial.name, ",", frame, ",", snapshot(), "\n")
        end
    end
end
trace:close()
local complete = assert(io.open(job.out .. "/complete.txt", "w"))
complete:write("ok\n")
complete:close()
emu.exit()
