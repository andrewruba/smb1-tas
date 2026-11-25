-- Bounded input trials in nesl; driven by try_inputs.py. No game RAM writes.
assert(emu and emu.nesl, "Run with nesl")
local job = dofile(assert(os.getenv("SMB1_HARNESS_JOB"), "Missing job file"))
local read = memory.readbyte
local watches = {
    {"world_index", 0x075f}, {"level_index", 0x075c},
    {"mode", 0x0770}, {"mode_task", 0x0772},
    {"x_page", 0x006d}, {"x_pixel", 0x0086},
    {"x_subpixel", 0x0400}, {"x_speed", 0x0057},
    {"camera_page", 0x071a}, {"camera_pixel", 0x071c},
    {"area_pointer", 0x0750}, {"entrance_page", 0x0751},
    {"interval_phase", 0x077f}
}

local function ram()
    -- Avoid nesl's leaking readbyterange allocation. This is a diagnostic
    -- snapshot of CPU RAM, not a complete emulator savestate.
    local bytes = {}
    for address = 0, 2047 do bytes[#bytes + 1] = string.char(read(address)) end
    return table.concat(bytes)
end

local function target_matches()
    if #job.target == 0 then return false end
    for _, condition in ipairs(job.target) do
        if read(condition[1]) ~= condition[2] then return false end
    end
    return true
end

local function step(frame, override)
    local row = job.inputs[frame] or {0, 0, 0}
    if row[1] == 1 then emu.softreset()
    elseif row[1] == 2 then emu.poweron() end
    -- Queued inputs are outside nesl savestates: always set BOTH controllers.
    -- Numeric masks retain simultaneous opposite directions.
    joypad.set(1, override == nil and row[2] or override)
    joypad.set(2, row[3])
    emu.frameadvance()
end

emu.loadrom(job.rom)
for frame = 1, job.branch_frame do step(frame) end
assert(not target_matches(), "Target already matches at branch; choose a later event or earlier branch")
local branch = savestate.create()
savestate.save(branch)
local branch_ram, branch_counter = ram(), emu.framecount()

local function evaluate(trial, restore)
    if restore then
        savestate.load(branch)
        assert(emu.framecount() == branch_counter and ram() == branch_ram,
               "Savestate did not restore branch RAM/counter")
    end
    local changes = {}
    for _, edit in ipairs(trial.edits) do
        for frame = edit.frame, edit.frame + edit.length - 1 do
            changes[frame] = edit.mask
        end
    end
    local first_target = nil
    for frame = job.branch_frame + 1, job.end_frame do
        local row = job.inputs[frame]
        assert(not row or row[1] == 0, "Reset within branch horizon is unsupported")
        step(frame, changes[frame])
        if first_target == nil and target_matches() then first_target = frame end
    end
    local result = {id = trial.id, target = first_target,
                    counter = emu.framecount(), bytes = ram(), values = {}}
    for _, watch in ipairs(watches) do
        result.values[#result.values + 1] = read(watch[2])
    end
    return result
end

local baseline_trial = {id = "baseline", edits = {}}
local baseline = evaluate(baseline_trial, false)
local results = {baseline}
for _, trial in ipairs(job.trials) do
    results[#results + 1] = evaluate(trial, true)
end
-- Check restoration after candidate trials, against the direct continuation.
local repeated = evaluate(baseline_trial, true)
assert(repeated.bytes == baseline.bytes and repeated.target == baseline.target
       and repeated.counter == baseline.counter, "Baseline continuation diverged after savestate restore")

local output = assert(io.open(job.out .. "/observations.csv", "w"))
output:write("trial_id,target_frame,emulator_frame")
for _, watch in ipairs(watches) do output:write("," .. watch[1]) end
output:write(",ram_hex\n")
for _, result in ipairs(results) do
    output:write(result.id .. "," .. (result.target or "") .. "," .. result.counter)
    for _, value in ipairs(result.values) do output:write("," .. value) end
    output:write("," .. result.bytes:gsub(".", function(byte)
        return string.format("%02x", string.byte(byte))
    end) .. "\n")
end
output:close()
local complete = assert(io.open(job.out .. "/complete.txt", "w"))
complete:write("ok\n")
complete:close()
print(string.format("PASS: %d trials; baseline restore check passed; input rows %d..%d",
    #job.trials, job.branch_frame + 1, job.end_frame))
