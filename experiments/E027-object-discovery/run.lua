-- E027 object discovery. Controller input only; full emulator restoration and read-only RAM observations.
assert(emu and emu.nesl)
local j=dofile(assert(os.getenv('E027_JOB')))
local r=memory.readbyte
local function ram()local b={};for i=0,2047 do b[#b+1]=string.char(r(i)) end;return table.concat(b)end
local function hex(s)return (s:gsub('.',function(b)return string.format('%02x',b:byte())end))end
local function step(n,mask)
 local row=j.inputs[n] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
emu.loadrom(j.rom)
for n=1,j.branch_frame do step(n) end
local saved=savestate.create();savestate.save(saved)
local branch=ram();local count=emu.framecount()
local seed=assert(io.open(j.out..'/branch-ram.hex','w'));seed:write(hex(branch)..'\n');seed:close()
gui.savescreenshotas(j.out..'/branch.png')
local trace=assert(io.open(j.out..'/trace.csv','w'));trace:write('id,frame,ram_hex\n')
local results=assert(io.open(j.out..'/results.csv','w'));results:write('id,ram_hex\n')
local baseline={}
local function run(trial,restore,control)
 if restore then savestate.load(saved);assert(emu.framecount()==count and ram()==branch) end
 local changes={};for _,e in ipairs(trial.edits) do for n=e.frame,e.frame+e.length-1 do changes[n]=e.mask end end
 local last
 for n=j.branch_frame+1,j.end_frame do
  step(n,changes[n]);last=ram()
  if control=='save' then baseline[n]=last elseif control=='check' then assert(last==baseline[n],'Restored baseline RAM mismatch at'..n) end
  if control~='check' then trace:write(trial.id..','..n..','..hex(last)..'\n') end
 end
 if control~='check' then results:write(trial.id..','..hex(last)..'\n') end
 return last
end
run({id='baseline',edits={}},false,'save')
for _,trial in ipairs(j.trials) do run(trial,true,nil) end
run({id='repeat',edits={}},true,'check')
trace:close();results:close()
local f=assert(io.open(j.out..'/complete.txt','w'));f:write('ok\n');f:close()
