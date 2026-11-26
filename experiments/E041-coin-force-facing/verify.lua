-- Original-start read-only E041 observations. No input injection or savestate.
local out=assert(os.getenv('E041_OUT'))
local first=assert(tonumber(os.getenv('E041_START')))
local last=assert(tonumber(os.getenv('E041_END')))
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
-- Addresses checked against the byte-verified smb1.lst before this observation.
local points={{0xb51c,'x_physics'},{0xb5cc,'friction'},{0xbf4c,'horizontal_return'},
 {0xdcc4,'head_probe_result'},{0xbced,'head_collision'},{0xdcf2,'head_speed_reset'},
 {0xdcf6,'foot_checks'},{0xdd44,'land'},{0xdf4b,'impede'}}
for _,point in ipairs(points) do
 local address,name=point[1],point[2]
 memory.registerexec(address,function()
  local frame=emu.framecount();if frame<first or frame>last then return end
  hooks:write(frame..','..name..','..memory.getregister('a')..','..memory.getregister('x')..','..
   memory.getregister('y')..','..memory.getregister('p')..','..ram()..'\n')
 end)
end
emu.registerafter(function()
 local frame=emu.framecount();if frame>=first and frame<=last then trace:write(frame..','..ram()..'\n') end
end)
while emu.framecount()<last do emu.frameadvance() end
emu.registerafter(nil)
for _,point in ipairs(points) do memory.registerexec(point[1],nil) end
trace:close();hooks:close()
local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();emu.exit()
