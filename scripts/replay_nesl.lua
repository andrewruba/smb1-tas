-- Replay the published SMB1 NTSC warps input movie in nesl/QuickNES.
-- This is a compatibility check, not an authoritative FCEUX timing verifier.
-- Set SMB1_TAS_ROOT to the absolute repository path; outputs stay under local/.
assert(emu and emu.nesl, "Run this script with nesl")
local root = assert(os.getenv("SMB1_TAS_ROOT"), "Set SMB1_TAS_ROOT to the repository path")
assert(root:sub(1, 1) == "/", "SMB1_TAS_ROOT must be an absolute path")
local movie_path = root .. "/movies/reference/happylee-smb-warps-1715M.fm2"
local rom_path = os.getenv("SMB1_TAS_ROM") or root .. "/roms/Super Mario Bros. (Japan, USA).nes"
local output_path = root .. "/local/nesl-baseline.csv"
local screenshot_path = root .. "/local/nesl-baseline-ending.png"
local movie_file = assert(io.open(movie_path, "r"))
local inputs, header = {}, {}
for line in movie_file:lines() do
    line = line:gsub("\r$", "")
    if line:sub(1, 1) == "|" then
        local command, pad1, pad2, expansion = line:match("^|(%d+)|([^|]*)|([^|]*)|([^|]*)|$")
        assert(command and #pad1 == 8 and #pad2 == 8 and expansion == "", "Unsupported FM2 input row")
        command = tonumber(command)
        assert(command == 0 or command == 1 or command == 2, "Unsupported FM2 command: " .. command)
        inputs[#inputs + 1] = {command, pad1, pad2}
    else
        local key, value = line:match("^(%S+)%s+(.*)$")
        if key then header[key] = value end
    end
end
movie_file:close()
assert(header.version == "3" and header.palFlag == "0", "Expected an NTSC FM2 v3 movie")
assert(header.fourscore == "0" and header.port0 == "1" and header.port1 == "1" and header.port2 == "0",
       "Expected two standard controllers and no expansion input")
assert(not header.savestate and header.binary ~= "1", "Savestate-start and binary movies are unsupported")
assert(#inputs == 17868, "Unexpected baseline input frame count: " .. #inputs)

local function pad_mask(value)
    -- FM2 order is R L D U T S B A; nesl numeric order is bits 7 through 0.
    local mask = 0
    for i = 1, 8 do
        local char = value:sub(i, i)
        if char ~= "." and char ~= " " then mask = mask + 2 ^ (8 - i) end
    end
    return mask
end

local csv = assert(io.open(output_path, "w"))
csv:write("input_frame,emulator_frame,world_index,level_index,mode,mode_task,world_end_timer,x_page,x_pixel,y_pixel\n")
local read = memory.readbyte
local function log_state(frame)
    local state = {read(0x075f), read(0x075c), read(0x0770), read(0x0772), read(0x07a1)}
    csv:write(string.format("%d,%d,%d,%d,%d,%d,%d,%d,%d,%d\n", frame, emu.framecount(),
        state[1], state[2], state[3], state[4], state[5], read(0x006d), read(0x0086), read(0x00ce)))
    return state
end

-- nesl loads a fresh ROM and implements FM2 command 1 as soft reset, 2 as power.
-- Its reset timing differs from FCEUX; do not infer frame-perfect sync from completion.
emu.loadrom(rom_path)
for frame, row in ipairs(inputs) do
    if row[1] == 1 then emu.softreset() elseif row[1] == 2 then emu.poweron() end
    joypad.set(1, pad_mask(row[2]))
    joypad.set(2, pad_mask(row[3]))
    emu.frameadvance()
    log_state(frame)
end
joypad.set(1, 0)
joypad.set(2, 0)

local finished, last_state, final_frame = false, nil, #inputs
for frame = #inputs + 1, 22000 do
    emu.frameadvance()
    last_state = log_state(frame)
    final_frame = frame
    -- Final World 8-4 victory routine, after all ending text and timer expiry.
    -- This is deliberately later than the speedrun completion/timing endpoint.
    if last_state[1] == 7 and last_state[2] == 3 and last_state[3] == 2
       and last_state[4] == 4 and last_state[5] == 0 then
        finished = true
        break
    end
end
-- nesl renders screenshots during the NEXT emulated frame.
gui.savescreenshotas(screenshot_path)
emu.frameadvance()
log_state(final_frame + 1)
csv:close()
print(string.format("inputs=%d ending_reached=%s observed_at_input_frame=%d emulator_frame=%d world=%d level=%d mode=%d task=%d end_timer=%d",
    #inputs, tostring(finished), final_frame, emu.framecount(), last_state[1] + 1,
    last_state[2] + 1, last_state[3], last_state[4], last_state[5]))
print("CSV: " .. output_path)
print("Screenshot (one frame after final observation): " .. screenshot_path)
if not finished then error("Baseline did not reach the final ending state in nesl; inspect the CSV and screenshot") end
