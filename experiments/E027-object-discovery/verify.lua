-- Original-start FCEUX verification: observations only, no game writes.
local out=assert(os.getenv('E027_VERIFY_OUT'))
local first=assert(tonumber(os.getenv('E027_VERIFY_FIRST')))
local last=assert(tonumber(os.getenv('E027_VERIFY_LAST')))
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true);emu.speedmode('maximum')
local function ramhex()
 local t={};for i=0,2047 do t[#t+1]=string.format('%02x',memory.readbyte(i)) end
 return table.concat(t)
end
local trace=assert(io.open(out..'/trace.csv','w'));trace:write('frame,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'));hooks:write('frame,site,cpu_a,cpu_x,cpu_y,cpu_p,ram_hex\n')
local sites={{0xd65b,'MoveLiftPlatforms'},{0xd614,'PositionPlayerOnHPlat'},{0xdc21,'PositionPlayerOnVPlat'},{0xdbbc,'ProcLPlatCollisions'},{0xdbeb,'SetCollisionFlag'},{0xdbf5,'PlatformSideCollisions'},{0xd969,'EnemyStomped'},{0xdc64,'PlayerBGCollision'},{0xdc41,'CheckPlayerVertical'},{0xdc51,'ExCPV'}}
for _,site in ipairs(sites) do
 local name=site[2]
 memory.registerexec(site[1],function()
  local f=emu.framecount();if f<first or f>last then return end
  hooks:write(f..','..name..','..memory.getregister('a')..','..memory.getregister('x')..','..memory.getregister('y')..','..memory.getregister('p')..','..ramhex()..'\n')
 end)
end
emu.registerafter(function()
 local f=emu.framecount()
 if f>=first and f<=last then trace:write(f..','..ramhex()..'\n') end
 if f==first or f==last then gui.savescreenshotas(out..'/frame-'..f..'.png') end
end)
while emu.framecount()<last do emu.frameadvance() end
emu.registerafter(nil);for _,site in ipairs(sites) do memory.registerexec(site[1],nil) end
trace:close();hooks:close()
local f=assert(io.open(out..'/complete.txt','w'));f:write('ok\n');f:close();emu.exit()
