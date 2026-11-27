-- Fixed original-start FM2 playback; callbacks own completed frame labels.
local out=assert(os.getenv('SMB1_E065_OUT'))
local limit=37525
local hook_limit=14000
local r=memory.readbyte
local trace=assert(io.open(out..'/trace.csv','w'))
trace:write('frame,owner,ram_hex\n')
local hooks=assert(io.open(out..'/hooks.csv','w'))
hooks:write('emulator_counter,owner,site,cpu_a,cpu_x,cpu_y,cpu_p,ram_hex\n')
local points={
 {0x8fe4,'initialize_area','all'},
 {0x9c58,'area_resources_set','all'},
 {0xc231,'parse_destination','all'},
 {0xb9ee,'cannon_allocation','eight_two'},
 {0xba5d,'cannon_accept','eight_two'},
 {0xd969,'enemy_stomped','stomp'},
 {0xd9b2,'bounce_applied','stomp'},
 {0xc548,'flying_cheep_spawn','fish'},
 {0xdd44,'land','terrain'},
 {0xdf4b,'impede','terrain'},
 {0xde54,'flag_attach','eight_two'},
 {0xdf03,'pipe_entry_accepted','all'},
 {0xde0e,'axe','eight_four'},
}
local hook_count=0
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
local function stage()
 if r(0x75f)~=7 then return false,false,false end
 local level=r(0x75c)
 return level==1,level==2,level==3
end
local function world_x()
 return 256*r(0x6d)+r(0x86)
end
local function selected(group)
 local eight_two,_,eight_four=stage()
 if r(0x770)~=1 or not (eight_two or eight_four) then return false end
 local x=world_x()
 local fish=eight_four and r(0x74e)==3 and x>=3072 and x<3776
 if group=='all' then return true end
 if group=='eight_two' then return eight_two end
 if group=='eight_four' then return eight_four end
 if group=='fish' then return fish end
 if group=='terrain' then return fish or (eight_two and x>=2800) end
 if group=='stomp' then return eight_two or fish end
 error('Unexpected hook scope')
end
emu.setreadonly(true);emu.speedmode('maximum')
for _,point in ipairs(points) do
 local name,scope=point[2],point[3]
 memory.registerexec(point[1],safe(function()
  if selected(scope) then
   hook_count=hook_count+1
   require_ok(hook_count<=hook_limit,'Instruction diagnostic row bound')
   hooks:write(emu.framecount(),',',active and active.id or 0,',',name,',',
    memory.getregister('a'),',',memory.getregister('x'),',',
    memory.getregister('y'),',',memory.getregister('p'),',',ram(),'\n')
  end
 end))
end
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
 local eight_two,eight_three,eight_four=stage()
 if eight_two or eight_three or eight_four then
  trace:write(frame..','..active.id..','..ram()..'\n');trace_count=trace_count+1
  trace:flush()
 end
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
 cleanup()
 local done=assert(io.open(out..'/complete.json','w'))
 done:write(string.format('{"actual_completed_frames":%d,"end_counter":%d,"yield_calls":%d,"before_callbacks":%d,"bootstrap_after_callbacks":%d,"trace_rows":%d,"sequence_rows":%d,"hook_rows":%d}\n',
  last_after,emu.framecount(),yields,owners,bootstrap_after,trace_count,serial,hook_count));done:close()
 trace:close();sequence:close();hooks:close();stopping=true;emu.exit()
end
-- Lua5.1 cannot yield through pcall. Only nonyielding callbacks use protection.
run()
