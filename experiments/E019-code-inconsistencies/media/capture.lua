-- Read-only presentation capture of an already verified movie.
local out = assert(os.getenv('SMB1_E019_VIDEO_OUT'))
local first = tonumber(assert(os.getenv('SMB1_E019_VIDEO_START')))
local last = tonumber(assert(os.getenv('SMB1_E019_VIDEO_END')))
assert(rom.gethash('md5'):lower() == '8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true)
emu.speedmode('maximum')
local r = memory.readbyte
local trace = assert(io.open(out .. '/trace.csv', 'w'))
trace:write('frame,x_page,x,y_high,y,facing,engine,state,camera_page,camera_x,area_type,area_pointer\n')
emu.registerafter(function()
    local frame = emu.framecount()
    if frame >= first and frame <= last then
        gui.savescreenshotas(string.format('%s/frames/%05d.png', out, frame))
        trace:write(frame)
        for _, address in ipairs({0x6d,0x86,0xb5,0xce,0x33,0xe,0x1d,0x71a,0x71c,0x74e,0x750}) do
            trace:write(',' .. r(address))
        end
        trace:write('\n')
    end
end)
local neutral={A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
while emu.framecount() < last do
    if not movie.playing() then joypad.set(1,neutral); joypad.set(2,neutral) end
    emu.frameadvance()
end
emu.registerafter(nil)
trace:close()
local done = assert(io.open(out .. '/complete.txt','w'))
done:write('ok\n'); done:close()
emu.exit()
