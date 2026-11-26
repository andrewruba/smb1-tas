-- Experiment-local read-only observation of an already-completed input job.
-- No ROM or RAM writes. Previous-frame state is captured before frameadvance.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('SMB1_WALL_OUT'))
local r=memory.readbyte
local watches={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'state',0x1d},{'area_type',0x74e},{'area_pointer',0x750},{'entrance_page',0x751},{'facing',0x33},{'moving',0x45},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},{'speed',0x57},{'force',0x705},{'absolute',0x700},{'friction_hi',0x701},{'friction_lo',0x702},{'running_speed',0x703},{'running_timer',0x783},{'max_right',0x456},{'y',0xce},{'yhigh',0xb5},{'yspeed',0x9f},{'yforce',0x433},{'ydummy',0x416},{'collision',0x490},{'side_timer',0x785},{'camera_page',0x71a},{'camera_x',0x71c},{'warp_control',0x6d6},{'scroll_lock',0x723},{'saved_pad',0x6fc},{'ab',0xa},{'lr',0xc},{'ud',0xb},{'previous_ab',0xd},{'interval',0x77f},{'change_timer',0x6de}}
local function ram()
 local b={};for a=0,2047 do b[#b+1]=string.char(r(a))end;return table.concat(b)
end
local function step(f,mask)
 local row=job.inputs[f]or{0,0,0}
 if row[1]==1 then emu.softreset()elseif row[1]==2 then emu.poweron()end
 joypad.set(1,mask==nil and row[2]or mask);joypad.set(2,row[3]);emu.frameadvance()
end
local function target()
 for _,c in ipairs(job.target)do if r(c[1])~=c[2]then return false end end
 return true
end
emu.loadrom(job.rom)
for f=1,job.branch_frame do step(f)end
local state=savestate.create();savestate.save(state)
local initial,initial_count=ram(),emu.framecount()
local cf=assert(io.open(out..'/checkpoints.csv','w'))
cf:write('trial_id,frame,input_mask,before_state,before_engine,before_y,before_yspeed')
for _,w in ipairs(watches)do cf:write(','..w[1])end;cf:write('\n')
local sf=assert(io.open(out..'/summary.csv','w'))
sf:write('trial_id,target_frame,first_top_landing,pipe_entry,pipe_before_state,pipe_after_state,pipe_lr,pipe_ud,pipe_x,pipe_y,death,below,final_x,final_y,final_engine\n')
local function evaluate(t,write)
 savestate.load(state);assert(ram()==initial and emu.framecount()==initial_count)
 local edits={};for _,e in ipairs(t.edits)do for f=e.frame,e.frame+e.length-1 do edits[f]=e.mask end end
 local rows={};local ready,landing,pipe,death,below;local pipe_info={'','','','','',''}
 for f=job.branch_frame+1,job.end_frame do
  local before_state,before_engine,before_y,before_yspeed=r(0x1d),r(0xe),r(0xce),r(0x9f)
  local input=edits[f]or(job.inputs[f]or{0,0,0})[2]
  step(f,edits[f])
  if not ready and target()then ready=f end
  if f>=16164 and not landing and before_state~=0 and r(0x1d)==0 and r(0xce)==64 then landing=f end
  if not pipe and r(0xe)==3 then
   pipe=f;pipe_info={before_state,r(0x1d),r(0xc),r(0xb),r(0x6d)*256+r(0x86)+r(0x400)/256,r(0xce)}
  end
  if not death and r(0xe)==11 then death=f end
  if not below and r(0xb5)>1 then below=f end
  if f<=16205 or f==16353 or f==16354 or f==job.end_frame then
   local values={t.id,f,input,before_state,before_engine,before_y,before_yspeed}
   for _,w in ipairs(watches)do values[#values+1]=r(w[2])end
   local row=table.concat(values,',');rows[#rows+1]=row;if write then cf:write(row..'\n')end
  end
 end
 local values={t.id,ready or'',landing or'',pipe or''}
 for _,v in ipairs(pipe_info)do values[#values+1]=v end
 for _,v in ipairs({death or'',below or'',r(0x6d)*256+r(0x86)+r(0x400)/256,r(0xce),r(0xe)})do values[#values+1]=v end
 local row=table.concat(values,',');if write then sf:write(row..'\n')end
 return row,ram(),table.concat(rows,'\n')
end
local baseline={id='baseline',edits={}}
local a,b,c=evaluate(baseline,true)
for _,t in ipairs(job.trials)do evaluate(t,true)end
local x,y,z=evaluate(baseline,false)
assert(a==x and b==y and c==z,'baseline restore mismatch')
cf:close();sf:close()
local f=assert(io.open(out..'/complete.txt','w'));f:write('ok\n');f:close()
