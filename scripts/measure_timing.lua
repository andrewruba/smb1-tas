-- Read-only FCEUX event/counter probe. Outputs go to a new run directory.
local out = assert(os.getenv("SMB1_TIMING_OUT"), "Set SMB1_TIMING_OUT")
local limit = tonumber(os.getenv("SMB1_TIMING_LIMIT") or "19000")
assert(rom.gethash("md5"):lower() == "8e3630186e35d477231bf8fd50e54cdd", "ROM mismatch")
emu.setreadonly(true)
emu.speedmode("maximum")
local read = memory.readbyte
local trace = assert(io.open(out .. "/trace.csv", "w"))
local events = assert(io.open(out .. "/events.csv", "w"))
local columns = {
    {"world",0x075f}, {"level",0x075c}, {"mode",0x0770}, {"task",0x0772},
    {"engine",0x000e}, {"area_type",0x074e}, {"area_pointer",0x0750},
    {"entrance_page",0x0751}, {"x_page",0x006d}, {"x",0x0086},
    {"x_sub",0x0400}, {"x_speed",0x0057}, {"x_force",0x0705},
    {"y",0x00ce}, {"camera_page",0x071a}, {"camera_x",0x071c},
    {"interval",0x077f}, {"end_timer",0x07a1}, {"saved_pad",0x06fc}
}
trace:write("frame")
for _,c in ipairs(columns) do trace:write("," .. c[1]) end
trace:write(",oam_visible\n")
events:write("event,frame,detail\n")
events:write("lua_start," .. emu.framecount() .. ",before first emulated sample\n")
local axe, victory, ending = nil,nil,nil
local previous_mode = read(0x0770)
local neutral = {A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
memory.registerexec(0xde0e, function()
    if read(0x075f)==7 and read(0x075c)==3 and not axe then
        axe=emu.framecount()
        events:write("axe_handler," .. axe .. ",CPU enters DE0E\n")
    end
end)
emu.registerafter(function()
    local frame = emu.framecount()
    trace:write(tostring(frame))
    for _,c in ipairs(columns) do trace:write("," .. read(c[2])) end
    local visible=0
    for address=0x0200,0x02fc,4 do if read(address)<240 then visible=visible+1 end end
    trace:write("," .. visible .. "\n")
    local mode=read(0x0770)
    if not victory and previous_mode==1 and mode==2 and read(0x075f)==7 and read(0x075c)==3 then
        victory=frame
        events:write("victory_transition," .. frame .. ",post-emulation RAM\n")
    end
    previous_mode=mode
    -- Capture the published endpoint neighborhood. PNG capture is immediate
    -- in FCEUX; unlike nesl it does not queue the next frame.
    if (frame>=17865 and frame<=17866) or (axe and frame>=axe and frame<=axe+3) then
        gui.savescreenshotas(out .. "/frame-" .. frame .. ".png")
    end
    if not ending and read(0x075f)==7 and read(0x075c)==3 and mode==2
       and read(0x0772)==4 and read(0x07a1)==0 then
        ending=frame
        events:write("late_ending," .. frame .. ",completion check only\n")
    end
end)
while emu.framecount()<limit do
    if not movie.playing() then joypad.set(1,neutral); joypad.set(2,neutral) end
    emu.frameadvance()
end
emu.registerafter(nil)
memory.registerexec(0xde0e,nil)
trace:close(); events:close()
local result=assert(io.open(out .. "/complete.txt","w"))
result:write(string.format("axe=%s\nvictory=%s\nending=%s\n",tostring(axe),tostring(victory),tostring(ending)))
result:close()
emu.exit()
