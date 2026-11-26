-- Original-start FCEUX observation only; no controller or memory injection.
local out=assert(os.getenv('E044_VERIFY_OUT'))
local first,last=16036,16120
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true);emu.speedmode('maximum')
local r=memory.readbyte
local function hexram()
 local bytes={};for a=0,2047 do bytes[#bytes+1]=string.format('%02x',r(a)) end
 return table.concat(bytes)
end
local trace=assert(io.open(out..'/trace.csv','w'));trace:write('frame,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'))
hooks:write('frame,site,cpu_a,cpu_x,cpu_y,cpu_p,ram_hex\n')
local points={{0xd969,'stomp_entry'},{0xd9b9,'demote_before'},
 {0xd9bb,'demote_after'},{0xd9f1,'bounce_before'},{0xd9f5,'bounce_after'}}
for _,point in ipairs(points) do
 local address,name=point[1],point[2]
 memory.registerexec(address,function()
  local f=emu.framecount();if f<first or f>last then return end
  hooks:write(f..','..name..','..memory.getregister('a')..','..
   memory.getregister('x')..','..memory.getregister('y')..','..
   memory.getregister('p')..','..hexram()..'\n')
 end)
end
emu.registerafter(function()
 local f=emu.framecount();if f<first or f>last then return end
 trace:write(f..','..hexram()..'\n')
 if f==16068 or f==16069 or f==16086 then
  gui.savescreenshotas(out..'/'..string.format('frame-%05d.png',f))
 end
end)
while emu.framecount()<last do emu.frameadvance() end
emu.registerafter(nil)
for _,point in ipairs(points) do memory.registerexec(point[1],nil) end
trace:close();hooks:close()
local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close()
emu.exit()
