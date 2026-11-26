-- E029 observes RAM only; gameplay interventions are complete controller masks.
assert(emu and emu.nesl)
local j=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local r=memory.readbyte
local function ram()
 local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b)
end
local function hex(s)return s:gsub('.',function(b)return string.format('%02x',b:byte())end)end
local function step(f,mask)
 local row=j.inputs[f] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
emu.loadrom(j.rom);for f=1,j.branch_frame do step(f) end
local branch=savestate.create();savestate.save(branch)
local br,bc=ram(),emu.framecount()
local out=assert(io.open(j.out..'/trace.csv','w'));out:write('id,frame,ram_hex\n')
out:write('branch,'..j.branch_frame..','..hex(br)..'\n')
local function run(t,restore,log)
 if restore then savestate.load(branch);assert(ram()==br and emu.framecount()==bc) end
 local changes={};for _,e in ipairs(t.edits)do for f=e.frame,e.frame+e.length-1 do changes[f]=e.mask end end
 local states={}
 for f=j.branch_frame+1,j.end_frame do
  step(f,changes[f]);local bytes=ram();states[#states+1]=bytes
  if log then out:write(t.id..','..f..','..hex(bytes)..'\n') end
 end
 return table.concat(states)
end
local base=run({id='baseline',edits={}},false,true)
for _,t in ipairs(j.trials)do run(t,true,true)end
assert(run({id='repeat',edits={}},true,false)==base,'Complete baseline RAM sequence diverged')
out:close();local done=assert(io.open(j.out..'/complete.txt','w'));done:write('ok\n');done:close()
