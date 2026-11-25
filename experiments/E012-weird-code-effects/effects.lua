-- Experiment-local read-only state measurements for already-defined E012 trials.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local r=memory.readbyte
local out=assert(io.open(assert(os.getenv('SMB1_EFFECT_OUTPUT')),'w'))
local horizon=job.branch_frame+100
local function step(f,override)
 local v=job.inputs[f] or {0,0,0}
 if v[1]==1 then emu.softreset() elseif v[1]==2 then emu.poweron() end
 joypad.set(1,override==nil and v[2] or override);joypad.set(2,v[3]);emu.frameadvance()
end
local function x()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function ram()
 local b={};for i=0,2047 do b[#b+1]=string.char(r(i)) end;return table.concat(b)
end
emu.loadrom(job.rom)
for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state)
local start_ram=ram();local start_counter=emu.framecount()
out:write('trial_id,entry_frame,entry_x,entry_nibble,entry_timer,facing3_frames,moving3_frames,max_abs_speed,min_x_before_entry,max_x_before_entry,end_x,end_engine,end_facing,end_moving\n')
local function evaluate(t)
 savestate.load(state);assert(ram()==start_ram and emu.framecount()==start_counter)
 local overrides={};for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do overrides[f]=e.mask end end
 local ef,ex,en,et=nil,nil,nil,nil
 local f3,m3,msp,lo,hi=0,0,0,x(),x()
 for f=job.branch_frame+1,horizon do
  step(f,overrides[f]);local xx=x()
  if not ef then lo=math.min(lo,xx);hi=math.max(hi,xx) end
  if r(0x33)==3 then f3=f3+1 end;if r(0x45)==3 then m3=m3+1 end
  local sp=r(0x57);if sp>127 then sp=sp-256 end;msp=math.max(msp,math.abs(sp))
  if not ef and r(0xe)==2 then ef,ex,en,et=f,xx,r(0x86)%16,r(0x6de) end
 end
 local values={t.id,ef or '',ex or '',en or '',et or '',f3,m3,msp,lo,hi,x(),r(0xe),r(0x33),r(0x45)}
 return table.concat(values,','),ram()
end
local base,base_ram=evaluate({id='baseline',edits={}});out:write(base..'\n')
for _,t in ipairs(job.trials) do local s=evaluate(t);out:write(s..'\n') end
local repeated,repeat_ram=evaluate({id='baseline',edits={}});assert(repeated==base and repeat_ram==base_ram)
out:close();print('Effect probe baseline restore passed')
