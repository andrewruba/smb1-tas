-- FCEUX callback-owned observation. Lua yields are not completed frames.
local out=assert(os.getenv('E048_V2_OUT'))
local mode=assert(os.getenv('E048_V2_MODE'))
assert(mode=='calibration' or mode=='observation')
local limit=mode=='calibration' and 32 or 8050
local r=memory.readbyte
local trace=assert(io.open(out..'/trace.csv','w'))
trace:write('frame,owner,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'))
hooks:write('frame,owner,sequence,emulator_counter,site,cpu_a,cpu_x,cpu_y,cpu_p,ram_hex\n')
local sequence=assert(io.open(out..'/sequence.csv','w'))
sequence:write('sequence,kind,emulator_counter,owner,yield_call\n')
local serial,yields,owners,last_after,bootstrap_after,trace_count,hook_count,written_hooks=0,0,0,0,0,0,0,0
local active=nil
local stopping=false
local points={{0x8fe4,'initialize_before'},{0x8fe9,'initialize_after_clear'},
 {0xd853,'collision_entry'},{0xd858,'collision_parity_pass'},
 {0xd969,'stomp_entry'},{0xd9f1,'bounce_before'},{0xd9f5,'bounce_after'}}
local function ram()
 local b={};for a=0,2047 do b[#b+1]=string.format('%02x',r(a)) end
 return table.concat(b)
end
local function cleanup()
 emu.registerbefore(nil);emu.registerafter(nil)
 for _,p in ipairs(points) do memory.registerexec(p[1],nil) end
 trace:flush();hooks:flush();sequence:flush()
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
 require_ok(serial<=6*limit+2048,'Diagnostic row bound')
 sequence:write(serial..','..kind..','..emu.framecount()..','..(owner or 0)..','..yields..'\n')
 sequence:flush()
 return serial
end
local function keep_hook(site,frame)
 if site=='initialize_before' or site=='initialize_after_clear' then
  if mode=='calibration' then return frame>=1 and frame<=32 end
  return frame>=7650 and frame<=7800
 end
 return mode=='observation' and frame>=8020 and frame<=8040
end
emu.setreadonly(true);emu.speedmode('maximum')
emu.registerbefore(safe(function()
 require_ok(active==nil,'Before callback arrived before the previous after callback')
 owners=owners+1
 active={id=owners,pending={}}
 event('before',owners)
end))
for _,point in ipairs(points) do
 local address,site=point[1],point[2]
 memory.registerexec(address,safe(function()
  -- The next completed callback will supply the canonical frame. No Lua-loop
  -- or instruction-counter offset is used to label the hook.
  local prospective=last_after+1
  if not keep_hook(site,prospective) then return end
  require_ok(active~=nil,'Selected instruction hook has no before-callback owner')
  hook_count=hook_count+1;require_ok(hook_count<=2048,'Hook row bound')
  local n=event('hook',active.id)
  active.pending[#active.pending+1]={n,emu.framecount(),site,
   memory.getregister('a'),memory.getregister('x'),memory.getregister('y'),
   memory.getregister('p'),ram()}
 end))
end
emu.registerafter(safe(function()
 local frame=emu.framecount()
 event('after',active and active.id or 0)
 if frame==0 then
  require_ok(last_after==0,'Counter returned to zero after completed playback')
  bootstrap_after=bootstrap_after+1;require_ok(bootstrap_after<=2,'Bootstrap callback bound')
  active=nil;return
 end
 require_ok(active~=nil,'Completed after callback has no before-callback owner')
 require_ok(frame==last_after+1 and frame<=limit,'Nonconsecutive or out-of-bound completed movie frame')
 for _,h in ipairs(active.pending) do
  if keep_hook(h[3],frame) then
   hooks:write(frame..','..active.id..','..table.concat(h,',')..'\n')
   written_hooks=written_hooks+1
  end
 end
 if frame<=32 or (frame>=7932 and frame<=8050) then
  trace:write(frame..','..active.id..','..ram()..'\n');trace_count=trace_count+1
 end
 last_after=frame;active=nil
 trace:flush();hooks:flush()
end))
local function run()
 if rom.gethash('md5'):lower()~='8e3630186e35d477231bf8fd50e54cdd' then fail('ROM mismatch');return end
 if emu.framecount()~=0 then fail('Original-start counter must be zero');return end
 event('start',0)
 local neutral={A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
 while last_after<limit do
  if emu.framecount()>limit then fail('Emulator counter exceeded the actual-frame limit');return end
  yields=yields+1
  if yields>limit+8 then fail('Bounded bootstrap/yield allowance exhausted');return end
  if emu.framecount()<17868 then
   if not movie.playing() then fail('Pinned movie ended early');return end
  else
   -- Unreachable at either declared horizon; no controller writes during FM2.
   joypad.set(1,neutral);joypad.set(2,neutral)
  end
  event('yield_call',active and active.id or 0)
  emu.frameadvance()
  if stopping then return end
  event('yield_return',active and active.id or 0)
 end
 if emu.framecount()~=limit or active~=nil then fail('Final callback/counter alignment');return end
 if trace_count~=(mode=='calibration' and 32 or 151) then fail('Full RAM snapshot count');return end
 cleanup()
 local done=assert(io.open(out..'/complete.json','w'))
 done:write(string.format('{"actual_completed_frames":%d,"end_counter":%d,"yield_calls":%d,"before_callbacks":%d,"bootstrap_after_callbacks":%d,"trace_rows":%d,"hook_rows":%d,"sequence_rows":%d}\n',
  last_after,emu.framecount(),yields,owners,bootstrap_after,trace_count,written_hooks,serial));done:close()
 trace:close();hooks:close();sequence:close();stopping=true;emu.exit()
end
-- Do not wrap this coroutine in pcall: frameadvance yields through it. The
-- launcher also terminates on a Lua error log; callbacks have local protection.
run()
