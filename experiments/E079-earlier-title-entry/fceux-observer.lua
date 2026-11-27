-- Fixed original-start FM2 playback; callbacks own completed frame labels.
local out=assert(os.getenv('E060_OUT'))
local limit=2505
local r=memory.readbyte
local trace=assert(io.open(out..'/trace.csv','w'))
trace:write('frame,owner,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'))
hooks:write('frame,site,cpu_x,ram_hex\n')
local points={{0xde41,'flag_collision'},{0xd969,'enemy_stomped'},{0xe02b,'demote'},{0xdf4b,'impede'},{0xd853,'player_enemy_collision'},{0xd8f9,'check_injury'},{0xd958,'kill_player'}}
local sequence=assert(io.open(out..'/sequence.csv','w'))
sequence:write('sequence,kind,emulator_counter,owner,yield_call\n')
local serial,yields,owners,last_after,bootstrap_after,trace_count=0,0,0,0,0,0
local active=nil
local stopping=false
local function ram()
 local b={};for a=0,2047 do b[#b+1]=string.format('%02x',r(a)) end
 return table.concat(b)
end
local function cleanup()
 emu.registerbefore(nil);emu.registerafter(nil)
 for _,point in ipairs(points) do memory.registerexec(point[1],nil) end
 hooks:flush();trace:flush();sequence:flush()
end
local function fail(message)
 if stopping then return end
 stopping=true;cleanup()
 local f=io.open(out..'/failure.txt','w')
 if f then f:write(tostring(message)..'\nlast_completed='..last_after..'\nemulator_counter='..emu.framecount()..'\nyield_calls='..yields..'\n');f:close() end
 emu.exit()
end
local function require_ok(condition,message)
 if not condition then error(message) end
end
local function safe(fn)
 return function(...)
  if stopping then return end
  local ok,err=pcall(fn,...);if not ok then fail(err) end
 end
end
local function event(kind,owner)
 serial=serial+1
 require_ok(serial<=6*limit+64,'Diagnostic row bound')
 sequence:write(serial..','..kind..','..emu.framecount()..','..(owner or 0)..','..yields..'\n')
 sequence:flush()
end
emu.setreadonly(true);emu.speedmode('maximum')
for _,point in ipairs(points) do
 local name=point[2]
 memory.registerexec(point[1],safe(function()
  if r(0x75f)==0 and r(0x75c)==0 and emu.framecount()>=319 and emu.framecount()<=325 then
   hooks:write(emu.framecount()..','..name..','..memory.getregister('x')..','..ram()..'\n')
  end
 end))
end
local previous_engine=nil
local pictures=0
emu.registerbefore(safe(function()
 require_ok(active==nil,'Before callback preceded the previous after callback')
 owners=owners+1;active={id=owners}
 event('before',owners)
end))
emu.registerafter(safe(function()
 local frame=emu.framecount()
 event('after',active and active.id or 0)
 if frame==0 then
  require_ok(last_after==0,'Counter returned to zero after playback')
  bootstrap_after=bootstrap_after+1
  require_ok(bootstrap_after<=2,'Bootstrap callback bound')
  active=nil;return
 end
 require_ok(active~=nil,'After callback lacks a before owner')
 require_ok(frame==last_after+1 and frame<=limit,'Nonconsecutive or out-of-bound completed frame')
 if frame>=1 then
  trace:write(frame..','..active.id..','..ram()..'\n');trace_count=trace_count+1
  trace:flush()
 end
 if r(0x75f)==0 and r(0x75c)==0 and (r(0xe)==4 or r(0xe)==5) and r(0xe)~=previous_engine and pictures<6 then
  gui.savescreenshotas(out..'/frame-'..frame..'.png');pictures=pictures+1
 end
 previous_engine=r(0xe)
 last_after=frame;active=nil
end))
local function run()
 if rom.gethash('md5'):lower()~='8e3630186e35d477231bf8fd50e54cdd' then fail('ROM mismatch');return end
 if emu.framecount()~=0 then fail('Original-start counter must be zero');return end
 event('start',0)
 while last_after<limit do
  if emu.framecount()>limit then fail('Emulator counter exceeded limit');return end
  yields=yields+1
  if yields>limit+8 then fail('Bootstrap/yield allowance exhausted');return end
  if not movie.playing() then fail('Frozen whole movie ended early');return end
  event('yield_call',active and active.id or 0)
  emu.frameadvance()
  if stopping then return end
  event('yield_return',active and active.id or 0)
 end
 if emu.framecount()~=limit or active~=nil then fail('Final callback/counter alignment');return end
 if trace_count~=limit then fail('Full-RAM snapshot count');return end
 cleanup()
 local done=assert(io.open(out..'/complete.json','w'))
 done:write(string.format('{"actual_completed_frames":%d,"end_counter":%d,"yield_calls":%d,"before_callbacks":%d,"bootstrap_after_callbacks":%d,"trace_rows":%d,"sequence_rows":%d}\n',
  last_after,emu.framecount(),yields,owners,bootstrap_after,trace_count,serial));done:close()
 trace:close();sequence:close();hooks:close();stopping=true;emu.exit()
end
-- Lua5.1 cannot yield through pcall. Only nonyielding callbacks use protection.
run()
