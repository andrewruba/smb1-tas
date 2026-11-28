-- Record original-start FCEUX RAM only inside the declared observation window.
local job = dofile(assert(os.getenv('E240_REPLAY_JOB')))
assert(rom.gethash('md5'):lower() == '8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true)
emu.speedmode('maximum')
local output = assert(io.open(job.out .. '/trace.csv', 'w'))
output:write('frame,ram_hex\n')

local values = {}
for i = 0, 255 do values[i] = string.format('%02x', i) end
local bytes = {}
local read = memory.readbyte
emu.registerafter(function()
    local frame = emu.framecount()
    if frame < job.first or frame > job.last then return end
    for address = 0, 2047 do bytes[address + 1] = values[read(address)] end
    output:write(frame, ',', table.concat(bytes), '\n')
end)

local neutral = {A=false, B=false, start=false, select=false, up=false, down=false, left=false, right=false}
while emu.framecount() < job.last do
    if not movie.playing() then
        joypad.set(1, neutral)
        joypad.set(2, neutral)
    end
    emu.frameadvance()
end
emu.registerafter(nil)
output:close()
local done = assert(io.open(job.out .. '/complete.txt', 'w'))
done:write('ok\n')
done:close()
emu.exit()
