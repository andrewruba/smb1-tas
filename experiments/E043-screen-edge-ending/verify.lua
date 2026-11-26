-- Read-only original-start observation of the attributed E043 donor movie.
local out=assert(os.getenv('E043_OUT'))
local first=assert(tonumber(os.getenv('E043_START')))
local last=assert(tonumber(os.getenv('E043_END')))
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true);emu.speedmode('maximum')
local r=memory.readbyte
local function ram()
 local bytes={};for address=0,2047 do bytes[#bytes+1]=string.format('%02x',r(address)) end
 return table.concat(bytes)
end
local trace=assert(io.open(out..'/trace.csv','w'));trace:write('frame,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'))
hooks:write('frame,site,cpu_a,cpu_x,cpu_y,cpu_p,ram_hex\n')
-- Addresses checked against the pinned byte-verified smb1.lst.
local points={{0xde88,'vine_entry'},{0xdebc,'vine_placed'},
 {0xb40a,'switch_before'},{0xb419,'switch_after'},
 {0xb005,'offscreen_bits'},{0xb013,'clamp_before'},{0xb023,'clamp_after'},
 {0xdf4b,'impede_entry'},{0xdf66,'impede_reset'},{0xdf8a,'impede_after'},
 {0xb2e3,'ending_collision_test'},{0xb2ee,'star_task_increment'},{0xb2f1,'star_task_after'}}
for _,point in ipairs(points) do
 local address,name=point[1],point[2]
 memory.registerexec(address,function()
  local frame=emu.framecount()
  if frame<first or frame>last then return end
  if r(0x75f)~=3 or r(0x75c)~=0 then return end
  local engine=r(0x000e);if engine~=4 and engine~=5 and engine~=8 then return end
  if engine==8 and r(0x6d)*256+r(0x86)<3500 then return end
  hooks:write(frame..','..name..','..memory.getregister('a')..','..memory.getregister('x')..','..
   memory.getregister('y')..','..memory.getregister('p')..','..ram()..'\n')
 end)
end
emu.registerafter(function()
 local frame=emu.framecount()
 if frame>=first and frame<=last then trace:write(frame..','..ram()..'\n') end
end)
while emu.framecount()<last do emu.frameadvance() end
emu.registerafter(nil)
for _,point in ipairs(points) do memory.registerexec(point[1],nil) end
trace:close();hooks:close()
local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();emu.exit()
