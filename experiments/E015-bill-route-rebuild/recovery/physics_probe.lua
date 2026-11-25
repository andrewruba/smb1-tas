assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('SMB1_RECOVERY_OUT'));local r=memory.readbyte
local selected={['ground-j12205-h1-rb-rb']=true,['ground-j12206-h1-rb-rb']=true,['ground-j12206-h1-lrb-rb']=true,['ground-j12206-h1-lrb-lrb']=true}
local function ram()local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b) end
local function step(f,mask)local row=job.inputs[f] or {0,0,0};if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end;joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance() end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local initial=ram();local count=emu.framecount()
local file=assert(io.open(out..'/trace.csv','w'));file:write('trial_id,frame,x,y,state,raw_speed,absolute_speed,max_right,friction_low,friction_high,facing,moving,run_speed,run_timer,side_timer,camera\n')
local function run(t,write)
 savestate.load(state);assert(ram()==initial and emu.framecount()==count)
 local overrides={};for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do overrides[f]=e.mask end end
 local rows={}
 for f=job.branch_frame+1,12250 do
  step(f,overrides[f]);local line=table.concat({t.id,f,r(0x6d)*256+r(0x86)+r(0x400)/256,r(0xce),r(0x1d),r(0x57),r(0x700),r(0x456),r(0x702),r(0x701),r(0x33),r(0x45),r(0x703),r(0x783),r(0x785),r(0x71a)*256+r(0x71c)},',')
  rows[#rows+1]=line;if write then file:write(line..'\n') end
 end
 return table.concat(rows,'\n'),ram()
end
local control={id='baseline',edits={}};local lines,final=run(control,true)
for _,t in ipairs(job.trials) do if selected[t.id] then run(t,true) end end
local repeated,reram=run(control,false);assert(lines==repeated and final==reram)
file:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close()
