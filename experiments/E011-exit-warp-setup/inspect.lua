-- Experiment-local observation only: replay inputs, read RAM, never write game state.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('E011_INSPECT_JOB')))
local r=memory.readbyte
local watch={{'mode',0x770},{'task',0x772},{'engine',0xe},{'world',0x75f},{'level',0x75c},{'area',0x74e},{'pointer',0x750},{'entrance',0x751},{'state',0x1d},{'x_speed',0x57},{'x_force',0x705},{'absolute_speed',0x700},{'y',0xce},{'y_high',0xb5},{'y_speed',0x9f},{'y_force',0x433},{'facing',0x33},{'moving',0x45},{'running',0x703},{'run_timer',0x783},{'collision',0x490},{'side_timer',0x785},{'saved_pad',0x6fc},{'left_right',0xc},{'up_down',0xb},{'previous_ab',0xd},{'saved_scroll',0x6ff},{'warp_control',0x6d6},{'scroll_lock',0x723},{'parser_task',0x71f},{'column',0x726},{'enemy_offset',0x739}}
local f=assert(io.open(job.out..'/trace.csv','w'))
f:write('frame,emulator_frame,x256,camera')
for _,w in ipairs(watch) do f:write(','..w[1]) end
f:write('\n')
emu.loadrom(job.rom)
for frame=1,job.finish do
 local input=job.inputs[frame] or {0,0,0}
 if input[1]==1 then emu.softreset() elseif input[1]==2 then emu.poweron() end
 joypad.set(1,input[2]);joypad.set(2,input[3]);emu.frameadvance()
 if frame>=job.start then
  f:write(frame..','..emu.framecount()..','..((r(0x6d)*256+r(0x86))*256+r(0x400))..','..(r(0x71a)*256+r(0x71c)))
  for _,w in ipairs(watch) do f:write(','..r(w[2])) end
  f:write('\n')
 end
end
f:close()
