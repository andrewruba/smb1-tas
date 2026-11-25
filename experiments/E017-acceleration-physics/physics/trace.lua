local out=assert(os.getenv('SMB1_PHYSICS_OUT'))
local first=tonumber(os.getenv('SMB1_PHYSICS_START')); local last=tonumber(os.getenv('SMB1_PHYSICS_END'))
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true); emu.speedmode('maximum'); local r=memory.readbyte
local fields={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'state',0x1d},{'area_type',0x74e},{'area_pointer',0x750},{'entrance_page',0x751},{'x_page',0x6d},{'x',0x86},{'x_sub',0x400},{'x_speed',0x57},{'x_force',0x705},{'x_absolute',0x700},{'facing',0x33},{'moving',0x45},{'friction_high',0x701},{'friction_low',0x702},{'running_speed',0x703},{'running_timer',0x783},{'cap_left',0x450},{'cap_right',0x456},{'y',0xce},{'y_high',0xb5},{'y_speed',0x9f},{'y_fraction',0x433},{'y_dummy',0x416},{'vertical_force',0x709},{'collision',0x490},{'side_timer',0x785},{'camera_page',0x71a},{'camera_x',0x71c},{'scroll',0x6ff},{'saved_pad',0x6fc},{'ab',0xa},{'lr',0xc},{'ud',0xb},{'previous_ab',0xd},{'swimming',0x704},{'interval',0x77f},{'screen_timer',0x7a0},{'screen_task',0x73c},{'end_timer',0x7a1}}
local f=assert(io.open(out..'/trace.csv','w')); local h=assert(io.open(out..'/hooks.csv','w'))
f:write('frame');h:write('frame,site,cpu_a,cpu_x,cpu_y')
for _,w in ipairs(fields) do f:write(','..w[1]);h:write(','..w[1]) end
f:write('\n');h:write('\n')
local windows={{195,255},{3540,3620},{6760,6855},{16145,16190},{17589,17630}}
local function wanted(frame)
 if frame<first then return false end
 for _,w in ipairs(windows) do if frame>=w[1] and frame<=w[2] then return true end end
 return false
end
local hooks={{'physics',0xB51C},{'chosen',0xB58B},{'anim',0xB58F},{'skid',0xB5B3},{'friction',0xB5CC},{'absolute_store',0xB620},{'post_move',0xB14C},{'eject',0xDF66},{'jump',0xB4A0}}
for _,hook in ipairs(hooks) do
 local label=hook[1];local address=hook[2]
 memory.registerexec(address,function()
  local frame=emu.framecount()
  if wanted(frame) then
   h:write(frame..','..label..','..memory.getregister('a')..','..memory.getregister('x')..','..memory.getregister('y'))
   for _,w in ipairs(fields) do h:write(','..r(w[2])) end
   h:write('\n')
  end
 end)
end
emu.registerafter(function()
 local frame=emu.framecount()
 if frame>=first then
  f:write(frame);for _,w in ipairs(fields) do f:write(','..r(w[2])) end;f:write('\n')
 end
end)
local neutral={A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
while emu.framecount()<last do
 if not movie.playing() then joypad.set(1,neutral);joypad.set(2,neutral) end
 emu.frameadvance()
end
emu.registerafter(nil);for _,hook in ipairs(hooks) do memory.registerexec(hook[2],nil) end
f:close();h:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();emu.exit()
