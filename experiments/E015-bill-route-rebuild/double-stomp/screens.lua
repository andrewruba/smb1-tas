assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_DOUBLE_JOB')))
local out=assert(os.getenv('SMB1_DOUBLE_OUT'))
local frames={[12135]=true,[12147]=true,[12156]=true,[12177]=true,[12190]=true}
emu.loadrom(job.rom)
for f=1,12190 do
 local row=job.inputs[f] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,row[2]);joypad.set(2,row[3])
 if frames[f] then gui.savescreenshotas(out..'/'..f..'.png') end
 emu.frameadvance()
end
