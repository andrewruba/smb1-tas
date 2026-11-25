assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_CANNON_JOB')))
local out=assert(io.open(job.out..'/trace.csv','w'))
out:write('frame')
for _,w in ipairs(job.watches) do out:write(','..w[1]) end
out:write('\n')
emu.loadrom(job.rom)
for frame=1,job.end_frame do
 local row=job.inputs[frame] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 if frame==12091 or frame==12101 or frame==12121 or frame==12141 then gui.savescreenshotas(job.out..'/frame-'..frame..'.png') end
 joypad.set(1,row[2]);joypad.set(2,row[3]);emu.frameadvance()
 if frame>=job.start_frame then
  out:write(frame)
  for _,w in ipairs(job.watches) do out:write(','..memory.readbyte(w[2])) end
  out:write('\n')
 end
end
out:close()
print('Read-only trace complete')
