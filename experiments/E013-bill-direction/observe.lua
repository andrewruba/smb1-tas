assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('SMB1_BILL_OUT'));local r=memory.readbyte
local function mx()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function ex(i)return r(0x6e+i)*256+r(0x87+i) end
local function ram()local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b) end
local function step(f,v)
 local row=job.inputs[f] or {0,0,0};if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,v==nil and row[2] or v);joypad.set(2,row[3]);emu.frameadvance()
end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local initial_ram=ram();local initial_count=emu.framecount()
local ef=assert(io.open(out..'/events.csv','w'));local sf=assert(io.open(out..'/summary.csv','w'))
ef:write('trial_id,slot,spawn_frame,source_y,mario_spawn_x,mario_spawn_y,choose_frame,direction,mario_choose_x,mario_choose_y,bill_choose_x,spawn_fraction,choose_fraction,rejected_frame,defeated_frame,last_seen_frame,death_frame\n')
sf:write('trial_id,first_lower_spawn,first_lower_right,first_lower_left,first_upper_right,death_frame,end_world,end_level,end_mode,end_task,end_engine,end_x,end_y,end_y_high,end_speed,cannon2_timer,cannon3_timer,slot0_flag,slot0_id,slot1_flag,slot1_id,slot2_flag,slot2_id,below_playfield_frame,lose_life_frame\n')
local function evaluate(t,write)
 savestate.load(state);assert(ram()==initial_ram and emu.framecount()==initial_count)
 local overrides={};for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do overrides[f]=e.mask end end
 local active,events={},{};local death=nil;local below=nil;local loss=nil
 for f=job.branch_frame+1,job.end_frame do
  step(f,overrides[f])
  if not death and ((r(0x770)==1 and r(0xe)==11) or r(0x770)==3) then death=f end
  if not below and r(0x75f)==7 and r(0x75c)==1 and r(0x770)==1 and r(0xb5)>1 then below=f end
  if not loss and r(0x770)==1 and r(0xe)==6 then loss=f end
  for i=0,2 do
   local flag,id,s=r(0x0f+i),r(0x16+i),r(0x1e+i)
   local old=active[i]
   if old then
    if flag==0 or id~=51 or (s==0 and ex(i)==3056 and (old.choose or r(0xcf+i)~=old.y)) then
     if not old.choose and not old.rejected then old.rejected=f end;active[i]=nil
    else
     old.last=f
     if not old.choose and s==1 then
      local d=r(0x46+i);if d==1 or d==2 then old.choose=f;old.dir=d;old.mario_choose_x=mx();old.mario_choose_y=r(0xce);old.bill_choose_x=ex(i);old.choose_fraction=r(0x401+i) end
     end
     if s>=32 and not old.defeated then old.defeated=f end
    end
   end
   if not active[i] and flag~=0 and id==51 and s==0 and ex(i)==3056 and (r(0xcf+i)==152 or r(0xcf+i)==184) then
    local event={slot=i,spawn=f,y=r(0xcf+i),mario_spawn_x=mx(),mario_spawn_y=r(0xce),spawn_fraction=r(0x401+i),last=f};events[#events+1]=event;active[i]=event
   end
  end
 end
 local first_spawn,first_right,first_left,upper_right=nil,nil,nil,nil
 for _,e in ipairs(events) do
  if e.y==184 then
   if not first_spawn or e.spawn<first_spawn then first_spawn=e.spawn end
   if e.dir==1 and (not first_right or e.choose<first_right) then first_right=e.choose end
   if e.dir==2 and (not first_left or e.choose<first_left) then first_left=e.choose end
  elseif e.dir==1 and (not upper_right or e.choose<upper_right) then upper_right=e.choose end
  if write then ef:write(table.concat({t.id,e.slot,e.spawn,e.y,e.mario_spawn_x,e.mario_spawn_y,e.choose or '',e.dir or '',e.mario_choose_x or '',e.mario_choose_y or '',e.bill_choose_x or '',e.spawn_fraction,e.choose_fraction or '',e.rejected or '',e.defeated or '',e.last,death or ''},',')..'\n') end
 end
 local summary=table.concat({t.id,first_spawn or '',first_right or '',first_left or '',upper_right or '',death or '',r(0x75f),r(0x75c),r(0x770),r(0x772),r(0xe),mx(),r(0xce),r(0xb5),r(0x57),r(0x47f),r(0x480),r(0x0f),r(0x16),r(0x10),r(0x17),r(0x11),r(0x18),below or '',loss or ''},',')
 if write then sf:write(summary..'\n') end
 return summary,ram()
end
local control={id='baseline',edits={}};local first,first_ram=evaluate(control,true)
for _,t in ipairs(job.trials) do evaluate(t,true) end
local repeat_summary,repeat_ram=evaluate(control,false);assert(first==repeat_summary and first_ram==repeat_ram,'Baseline restore diverged')
ef:close();sf:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();print('All-slot final-cannon observation passed')
