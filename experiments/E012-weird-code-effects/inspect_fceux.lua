-- Read-only full-start verification of the E011-derived Minus World candidate.
local out=assert(os.getenv('SMB1_WEIRD_OUT'))
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true);emu.speedmode('maximum')
local fields={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'area_type',0x74e},{'pointer',0x750},{'entrance',0x751},{'x_page',0x6d},{'x',0x86},{'x_sub',0x400},{'camera_page',0x71a},{'camera_x',0x71c},{'warp_control',0x6d6},{'facing',0x33},{'moving',0x45},{'change_timer',0x6de}}
local f=assert(io.open(out..'/trace.csv','w'));f:write('frame')
for _,w in ipairs(fields) do f:write(','..w[1]) end;f:write('\n')
emu.registerafter(function()
 local frame=emu.framecount()
 if frame>=3500 then
  f:write(frame);for _,w in ipairs(fields) do f:write(','..memory.readbyte(w[2])) end;f:write('\n')
 end
 if frame==4100 then gui.savescreenshotas(out..'/frame-4100.png') end
end)
while emu.framecount()<4100 do emu.frameadvance() end
emu.registerafter(nil);f:close()
local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();emu.exit()
