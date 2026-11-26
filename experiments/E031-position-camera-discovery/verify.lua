-- Original-start read-only instruction and RAM observer. No input injection.
local out=assert(os.getenv('E031_OUT'));local first=assert(tonumber(os.getenv('E031_START')));local last=assert(tonumber(os.getenv('E031_END')))
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true);emu.speedmode('maximum')
local r=memory.readbyte
local function hexram()local b={};for a=0,2047 do b[#b+1]=string.format('%02x',r(a)) end;return table.concat(b)end
local trace=assert(io.open(out..'/trace.csv','w'));trace:write('frame,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'));hooks:write('frame,site,cpu_a,cpu_x,cpu_y,cpu_p,ram_hex\n')
local points={{0xbf09,'horizontal_entry'},{0xbf4c,'horizontal_return'},{0xaf93,'scroll_entry'},
 {0xafc4,'scroll_screen'},{0xb8ba,'spring_entry'},{0xb8f4,'spring_bounce'},{0xdec4,'spring_landing'},
 {0xefbe,'render_relative'}}
for _,point in ipairs(points)do
 local address,name=point[1],point[2]
 memory.registerexec(address,function()
  local f=emu.framecount();if f<first or f>last then return end
  hooks:write(f..','..name..','..memory.getregister('a')..','..memory.getregister('x')..','..memory.getregister('y')..','..memory.getregister('p')..','..hexram()..'\n')
 end)
end
emu.registerafter(function()
 local f=emu.framecount();if f<first or f>last then return end
 trace:write(f..','..hexram()..'\n')
 if os.getenv('E031_CAPTURE')=='1' then gui.savescreenshotas(out..'/'..string.format('frame-%05d.png',f))end
end)
while emu.framecount()<last do emu.frameadvance()end
emu.registerafter(nil);for _,point in ipairs(points)do memory.registerexec(point[1],nil)end
trace:close();hooks:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();emu.exit()
