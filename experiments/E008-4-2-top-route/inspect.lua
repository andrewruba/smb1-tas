local job=dofile(assert(os.getenv('E008_TRACE_JOB')))
local watches={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'type',0x74e},{'ptr',0x750},{'entrance',0x751},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},{'speed',0x57},{'force',0x705},{'y',0xce},{'yspeed',0x9f},{'yforce',0x433},{'state',0x1d},{'face',0x33},{'moving',0x45},{'camera_page',0x71a},{'camera_x',0x71c},{'side_timer',0x785},{'scroll',0x6ff},{'parser',0x739},{'interval',0x77f}}
local f=assert(io.open(job.out..'/trace.csv','w'));f:write('frame')
for _,w in ipairs(watches)do f:write(','..w[1])end;f:write('\n')
emu.loadrom(job.rom)
for frame=1,job['end']do
 local r=job.inputs[frame]or{0,0,0};if r[1]==1 then emu.softreset()elseif r[1]==2 then emu.poweron()end
 joypad.set(1,r[2]);joypad.set(2,r[3]);emu.frameadvance()
 if frame>=job.start then f:write(frame);for _,w in ipairs(watches)do f:write(','..memory.readbyte(w[2]))end;f:write('\n')end
end
f:close()
