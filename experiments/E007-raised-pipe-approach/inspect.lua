-- E007 diagnostic replay only: read RAM; never write game state.
local job=dofile(assert(os.getenv('E007_JOB')))
local selected=dofile(assert(os.getenv('E007_SELECTION')))
local out=assert(io.open(assert(os.getenv('E007_TRACE')),'w'))
local read=memory.readbyte
local watches={{'state',0x1d},{'facing',0x33},{'moving',0x45},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},{'xspeed',0x57},{'xforce',0x705},{'y',0xce},{'yhigh',0xb5},{'yspeed',0x9f},{'yforce',0x433},{'ydummy',0x416},{'collision',0x490},{'side_timer',0x785},{'engine',0xe},{'camera_page',0x71a},{'camera_x',0x71c}}
out:write('trial,frame')
for _,w in ipairs(watches) do out:write(','..w[1]) end
out:write('\n')
local function step(f,mask)
 local row=job.inputs[f] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
emu.loadrom(job.rom)
for f=1,job.branch_frame do step(f) end
local branch=savestate.create();savestate.save(branch)
local trials={{id='baseline',edits={}}}
for _,t in ipairs(job.trials) do if selected[t.id] then trials[#trials+1]=t end end
for _,t in ipairs(trials) do
 savestate.load(branch)
 local edits={}
 for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do edits[f]=e.mask end end
 for f=job.branch_frame+1,16210 do
  step(f,edits[f]);out:write(t.id..','..f)
  for _,w in ipairs(watches) do out:write(','..read(w[2])) end
  out:write('\n')
 end
end
out:close()
