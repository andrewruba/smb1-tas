assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_DOUBLE_JOB')))
local out=assert(os.getenv('SMB1_DOUBLE_OUT'))
local frames={[12317]=true,[12339]=true,[12361]=true,[12383]=true,[12417]=true}
emu.loadrom(job.rom)
for f=1,12417 do
 local row=job.inputs[f] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,row[2]);joypad.set(2,row[3])
 if frames[f] then gui.savescreenshotas(out..'/'..f..'.png') end
 emu.frameadvance()
end
