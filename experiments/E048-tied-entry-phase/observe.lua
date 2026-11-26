-- Original-start observation only. The FM2 owns both controllers and resets.
local out=assert(os.getenv('E048_OUT'))
local first,last=7932,8050
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
assert(emu.framecount()==0,'Replay must start at emulator frame zero')
emu.setreadonly(true);emu.speedmode('maximum')
local r=memory.readbyte
local advance_frame,after_count,trace_count,hook_count=0,0,0,0
local function ram()
 local bytes={};for a=0,2047 do bytes[#bytes+1]=string.format('%02x',r(a)) end
 return table.concat(bytes)
end
local trace=assert(io.open(out..'/trace.csv','w'))
trace:write('frame,advance_frame,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'))
hooks:write('frame,emulator_counter,site,cpu_a,cpu_x,cpu_y,cpu_p,ram_hex\n')
-- Addresses/opcodes are checked against the pinned ROM and assembly listing.
local points={
 {0x8fe4,'initialize_before',7650,7800},
 {0x8fe9,'initialize_after_clear',7650,7800},
 {0xd853,'collision_entry',8020,8040},
 {0xd858,'collision_parity_pass',8020,8040},
 {0xd969,'stomp_entry',8020,8040},
 {0xd9f1,'bounce_before',8020,8040},
 {0xd9f5,'bounce_after',8020,8040}}
for _,point in ipairs(points) do
 local address,name,lo,hi=point[1],point[2],point[3],point[4]
 memory.registerexec(address,function()
  if advance_frame<lo or advance_frame>hi then return end
  hook_count=hook_count+1
  hooks:write(advance_frame..','..emu.framecount()..','..name..','..
   memory.getregister('a')..','..memory.getregister('x')..','..
   memory.getregister('y')..','..memory.getregister('p')..','..ram()..'\n')
 end)
end
emu.registerafter(function()
 local frame=emu.framecount()
 assert(frame==advance_frame,'After-callback/frame-advance alignment')
 after_count=after_count+1
 if frame>=first and frame<=last then
  trace:write(frame..','..advance_frame..','..ram()..'\n')
  trace_count=trace_count+1
 end
end)
local neutral={A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
for frame=1,last do
 assert(emu.framecount()==frame-1,'Pre-advance counter')
 advance_frame=frame
 if frame<=17868 then
  assert(movie.playing(),'Movie ended before the pinned input length')
 else
  -- Unreachable in this 8050-frame experiment; explicit neutral tail policy.
  joypad.set(1,neutral);joypad.set(2,neutral)
 end
 emu.frameadvance()
 assert(emu.framecount()==frame,'Post-advance counter')
end
emu.registerafter(nil)
for _,point in ipairs(points) do memory.registerexec(point[1],nil) end
trace:close();hooks:close()
assert(after_count==last and trace_count==119,'Observation counts')
local done=assert(io.open(out..'/complete.json','w'))
done:write(string.format('{"start_counter":0,"end_counter":%d,"frame_advances":%d,"after_callbacks":%d,"trace_rows":%d,"hook_rows":%d}\n',
 last,last,after_count,trace_count,hook_count));done:close();emu.exit()
