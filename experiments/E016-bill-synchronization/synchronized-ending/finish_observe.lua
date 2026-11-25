-- Experiment-local read-only observations; controller inputs come from the existing job.
assert(emu and emu.nesl)
local job = dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out = assert(os.getenv('SMB1_BILL_OUT'))
local r = memory.readbyte
local function mx() return r(0x6d) * 256 + r(0x86) + r(0x400) / 256 end
local function ex(i) return r(0x6e+i) * 256 + r(0x87+i) end
local function ram()
 local bytes = {}; for a=0,2047 do bytes[#bytes+1] = string.char(r(a)) end
 return table.concat(bytes)
end
local function step(f, override)
 local row = job.inputs[f] or {0,0,0}
 if row[1] == 1 then emu.softreset() elseif row[1] == 2 then emu.poweron() end
 joypad.set(1, override == nil and row[2] or override)
 joypad.set(2, row[3]); emu.frameadvance()
end
emu.loadrom(job.rom)
for f=1,job.branch_frame do step(f) end
local state = savestate.create(); savestate.save(state)
local initial_ram, initial_count = ram(), emu.framecount()
local ef = assert(io.open(out..'/events.csv','w'))
local sf = assert(io.open(out..'/summary.csv','w'))
local cf = assert(io.open(out..'/checkpoints.csv','w'))
ef:write('trial_id,slot,spawn_frame,source_y,mario_spawn_x,mario_spawn_y,choose_frame,direction,mario_choose_x,mario_choose_y,bill_choose_x,spawn_fraction,choose_fraction,rejected_frame,defeated_frame,last_seen_frame,death_frame\n')
sf:write('trial_id,first_lower_spawn,first_lower_right,first_lower_left,first_upper_right,death_frame,end_world,end_level,end_mode,end_task,end_engine,end_x,end_y,end_y_high,end_speed,cannon2_timer,cannon3_timer,slot0_flag,slot0_id,slot1_flag,slot1_id,slot2_flag,slot2_id,below_playfield_frame,lose_life_frame,slot1_free_after12223,slot1_flag_before_input12223,slot1_id_before_input12223,paratroopa_first_frame,paratroopa_first_slot,paratroopa_first_x,slot1_last_clear_12180_12230,slot1_goomba_after12208,pole_engine4,pole_engine5,pole_clock4,pole_clock5,finish_max_x,first_fireworks\n')
local header = {'trial_id','frame','world','level','mode','task','engine','mario_x','mario_y','mario_y_high','mario_speed','camera_x','cannon3_timer','enemy_data_offset','area_parser_task','mario_state'}
for i=0,5 do
 for _,field in ipairs({'flag','id','state','x','y','y_high','fraction'}) do header[#header+1] = 'slot'..i..'_'..field end
end
cf:write(table.concat(header,',')..'\n')
local checkpoints = {}
for _,f in ipairs({12130,12140,12147,12150,12157,12158,12160,12165,12170,12175,12177,12178,12180,12185,12190,12195,12199,12200,12207,12208,12209,12211,12215,12222,12223,12224,12225,12240,12253,12260,12269,12275,12280,12290,12300,12310,12320,12330,12340,12350,12360,12370,12380,12390,12400,12410,12420,12430,12450,12500,12600,13122,13172,13200,13400}) do checkpoints[f]=true end
for f=12332,12355 do checkpoints[f]=true end
for f=12356,12490,2 do checkpoints[f]=true end
for f=12229,12580 do checkpoints[f]=true end
local function checkpoint(id,f)
 local values = {id,f,r(0x75f),r(0x75c),r(0x770),r(0x772),r(0xe),mx(),r(0xce),r(0xb5),r(0x57),r(0x71a)*256+r(0x71c),r(0x480),r(0x739),r(0x71f),r(0x1d)}
 for i=0,5 do
  for _,v in ipairs({r(0x0f+i),r(0x16+i),r(0x1e+i),ex(i),r(0xcf+i),r(0xb6+i),r(0x401+i)}) do values[#values+1]=v end
 end
 return table.concat(values,',')
end
local function evaluate(trial,write)
 savestate.load(state)
 assert(ram()==initial_ram and emu.framecount()==initial_count)
 local overrides = {}
 for _,edit in ipairs(trial.edits) do
  for f=edit.frame,edit.frame+edit.length-1 do overrides[f]=edit.mask end
 end
 local active,events,checkpoint_rows,event_rows = {},{},{},{}
 local death,below,loss,free12223,before_flag,before_id,para_frame,para_slot,para_x,last_clear,goomba12208
 local pole4,pole5,clock4,clock5,finish_max,fireworks
 local previous = {}
 for i=0,5 do previous[i]={flag=r(0x0f+i),id=r(0x16+i)} end
 for f=job.branch_frame+1,job.end_frame do
  if f==12223 then before_flag,before_id=r(0x10),r(0x17) end
  step(f,overrides[f])
  if r(0x75f)==7 and r(0x75c)==1 then
   local engine=r(0xe);local clock=r(0x7f8)*100+r(0x7f9)*10+r(0x7fa)
   if engine==4 and not pole4 then pole4,clock4=f,clock end
   if engine==5 and not pole5 then pole5,clock5=f,clock end
   if engine==5 then
    finish_max=math.max(finish_max or 0,mx())
    if not fireworks and r(0x6d7)~=0 then fireworks=r(0x6d7) end
   end
  end
  if not death and ((r(0x770)==1 and r(0xe)==11) or r(0x770)==3) then death=f end
  if not below and r(0x75f)==7 and r(0x75c)==1 and r(0x770)==1 and r(0xb5)>1 then below=f end
  if not loss and r(0x770)==1 and r(0xe)==6 then loss=f end
  if f==12223 then free12223=r(0x10)==0 and 1 or 0 end
  if f==12208 then goomba12208=(r(0x10)~=0 and r(0x17)==6) and 1 or 0 end
  if f>=12180 and f<=12230 and previous[1].flag~=0 and r(0x10)==0 then last_clear=f end
  for i=0,5 do
   local flag,id=r(0x0f+i),r(0x16+i)
   if not para_frame and r(0x75f)==7 and r(0x75c)==1 and flag~=0 and id==14
      and (previous[i].flag==0 or previous[i].id~=14) and ex(i)>=3232 and ex(i)<=3264 then
    para_frame,para_slot,para_x=f,i,ex(i)
   end
   previous[i]={flag=flag,id=id}
  end
  if checkpoints[f] then
   local row=checkpoint(trial.id,f); checkpoint_rows[#checkpoint_rows+1]=row
   if write then cf:write(row..'\n') end
  end
  for i=0,2 do
   local flag,id,s=r(0x0f+i),r(0x16+i),r(0x1e+i)
   local old=active[i]
   if old then
    if flag==0 or id~=51 or (s==0 and ex(i)==3056 and (old.choose or r(0xcf+i)~=old.y)) then
     if not old.choose and not old.rejected then old.rejected=f end; active[i]=nil
    else
     old.last=f
     if not old.choose and s==1 then
      local d=r(0x46+i)
      if d==1 or d==2 then old.choose=f; old.dir=d; old.mario_choose_x=mx(); old.mario_choose_y=r(0xce); old.bill_choose_x=ex(i); old.choose_fraction=r(0x401+i) end
     end
     if s>=32 and not old.defeated then old.defeated=f end
    end
   end
   if not active[i] and flag~=0 and id==51 and s==0 and ex(i)==3056 and (r(0xcf+i)==152 or r(0xcf+i)==184) then
    local event={slot=i,spawn=f,y=r(0xcf+i),mario_spawn_x=mx(),mario_spawn_y=r(0xce),spawn_fraction=r(0x401+i),last=f}
    events[#events+1]=event; active[i]=event
   end
  end
 end
 local first_spawn,first_right,first_left,upper_right
 for _,e in ipairs(events) do
  if e.y==184 then
   if not first_spawn or e.spawn<first_spawn then first_spawn=e.spawn end
   if e.dir==1 and (not first_right or e.choose<first_right) then first_right=e.choose end
   if e.dir==2 and (not first_left or e.choose<first_left) then first_left=e.choose end
  elseif e.dir==1 and (not upper_right or e.choose<upper_right) then upper_right=e.choose end
  local row=table.concat({trial.id,e.slot,e.spawn,e.y,e.mario_spawn_x,e.mario_spawn_y,e.choose or '',e.dir or '',e.mario_choose_x or '',e.mario_choose_y or '',e.bill_choose_x or '',e.spawn_fraction,e.choose_fraction or '',e.rejected or '',e.defeated or '',e.last,death or ''},',')
  event_rows[#event_rows+1]=row; if write then ef:write(row..'\n') end
 end
 local summary=table.concat({trial.id,first_spawn or '',first_right or '',first_left or '',upper_right or '',death or '',r(0x75f),r(0x75c),r(0x770),r(0x772),r(0xe),mx(),r(0xce),r(0xb5),r(0x57),r(0x47f),r(0x480),r(0x0f),r(0x16),r(0x10),r(0x17),r(0x11),r(0x18),below or '',loss or '',free12223 or '',before_flag or '',before_id or '',para_frame or '',para_slot or '',para_x or '',last_clear or '',goomba12208 or '',pole4 or '',pole5 or '',clock4 or '',clock5 or '',finish_max or '',fireworks or ''},',')
 if write then sf:write(summary..'\n') end
 return summary,ram(),table.concat(checkpoint_rows,'\n'),table.concat(event_rows,'\n')
end
local control={id='baseline',edits={}}
local summary,final_ram,checks,events=evaluate(control,true)
for _,trial in ipairs(job.trials) do evaluate(trial,true) end
local repeat_summary,repeat_ram,repeat_checks,repeat_events=evaluate(control,false)
assert(summary==repeat_summary and final_ram==repeat_ram and checks==repeat_checks and events==repeat_events,'Baseline restore diverged')
ef:close(); sf:close(); cf:close()
local done=assert(io.open(out..'/complete.txt','w')); done:write('ok\n'); done:close()
print('Slot and final-cannon observation passed')
