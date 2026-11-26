-- E018 read-only full-input replay. Never writes game RAM.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('SMB1_TURN_OUT'))
local r=memory.readbyte
local watches={
 {'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},
 {'state',0x1d},{'facing',0x33},{'moving',0x45},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},
 {'speed',0x57},{'force',0x705},{'absolute',0x700},{'friction_hi',0x701},{'friction_lo',0x702},
 {'running_speed',0x703},{'running_timer',0x783},{'max_right',0x456},{'max_left',0x450},
 {'y',0xce},{'yhigh',0xb5},{'yspeed',0x9f},{'yforce',0x433},{'ydummy',0x416},
 {'vertical_force',0x709},{'vertical_down',0x70a},{'collision',0x490},{'side_timer',0x785},
 {'camera_page',0x71a},{'camera_x',0x71c},{'area_type',0x74e},{'area_pointer',0x750},
 {'entrance_page',0x751},{'saved_pad',0x6fc},{'previous_ab',0xd},{'interval',0x77f},
 {'timer_control',0x747},{'screen_timer',0x7a0},{'change_area',0x6de}}
for i=0,5 do
 for _,w in ipairs({{'enemy_flag',0xf},{'enemy_id',0x16},{'enemy_page',0x6e},{'enemy_x',0x87},{'enemy_y',0xcf}}) do
  watches[#watches+1]={w[1]..i,w[2]+i}
 end
end
local function ram()
 local b={} for a=0,2047 do b[#b+1]=string.char(r(a)) end return table.concat(b)
end
local function step(f,mask)
 local row=job.inputs[f] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
local function water()
 return r(0x75f)==7 and r(0x75c)==3 and r(0x770)==1 and r(0x772)==3 and
        r(0xe)==8 and r(0x74e)==0 and r(0x750)==2 and r(0x751)==0
end
emu.loadrom(job.rom)
for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state)
local initial,initial_count=ram(),emu.framecount()
local cf=assert(io.open(out..'/checkpoints.csv','w'))
cf:write('trial_id,frame');for _,w in ipairs(watches) do cf:write(','..w[1]) end;cf:write('\n')
local sf=assert(io.open(out..'/summary.csv','w'))
sf:write('trial_id,first_air,first_landing,pipe_entry,water_ready,death,below,first_side_collision,first_fast_walk,first_fast_run,final_x,final_y,final_engine\n')
local function evaluate(t,write)
 savestate.load(state);assert(ram()==initial and emu.framecount()==initial_count)
 local edits={}
 for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do edits[f]=e.mask end end
 local rows={}
 local function capture(f)
  local values={t.id,f};for _,w in ipairs(watches) do values[#values+1]=r(w[2]) end
  local row=table.concat(values,',');rows[#rows+1]=row
  if write then cf:write(row..'\n') end
 end
 capture(job.branch_frame)
 local air,landing,pipe,ready,death,below,side,fastwalk,fastrun
 for f=job.branch_frame+1,job.end_frame do
  step(f,edits[f])
  if not air and r(0x1d)~=0 and r(0xe)==8 then air=f end
  if air and not landing and r(0x1d)==0 and r(0xe)==8 then landing=f end
  if not pipe and r(0xe)==3 then pipe=f end
  if not ready and water() then ready=f end
  if not death and r(0xe)==11 then death=f end
  if not below and r(0xb5)>1 then below=f end
  if not side and r(0x785)>0 then side=f end
  local friction=r(0x701)*256+r(0x702)
  if not fastwalk and r(0x1d)~=0 and r(0x456)==24 and friction==416 then fastwalk=f end
  if not fastrun and r(0x1d)~=0 and r(0x456)==40 and friction==456 then fastrun=f end
  if f<=16600 or f==ready or f==16719 or f==16728 or f==job.end_frame then capture(f) end
 end
 local values={t.id,air or '',landing or '',pipe or '',ready or '',death or '',below or '',side or '',fastwalk or '',fastrun or '',r(0x6d)*256+r(0x86)+r(0x400)/256,r(0xce),r(0xe)}
 local row=table.concat(values,',');if write then sf:write(row..'\n') end
 return row,ram(),table.concat(rows,'\n')
end
local baseline={id='baseline',edits={}}
local a,b,c=evaluate(baseline,true)
for _,t in ipairs(job.trials) do evaluate(t,true) end
local x,y,z=evaluate(baseline,false)
assert(a==x and b==y and c==z,'baseline restore mismatch')
cf:close();sf:close()
local f=assert(io.open(out..'/complete.txt','w'));f:write('ok\n');f:close()
