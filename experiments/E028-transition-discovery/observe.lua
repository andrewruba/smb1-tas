-- E028 read-only fixed-input observation; inherited full-savestate controls.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('E028_TRANSITION_OUT'))
local finish=tonumber(os.getenv('E028_TRANSITION_END') or '6843')
local r=memory.readbyte
local watches={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},{'speed',0x57},{'force',0x705},{'abs_speed',0x700},{'friction_hi',0x701},{'friction_lo',0x702},{'running_speed',0x703},{'running_timer',0x783},{'y',0xce},{'yhigh',0xb5},{'yspeed',0x9f},{'state',0x1d},{'facing',0x33},{'moving',0x45},{'camera_page',0x71a},{'camera_x',0x71c},{'side_timer',0x785},{'scroll',0x6ff},{'pointer',0x750},{'entrance',0x751},{'area_type',0x74e},{'interval',0x77f},{'screen_timer',0x7a0},{'screen_task',0x73c},{'change_area',0x6de},{'alt_entrance',0x752},{'warp_control',0x6d6},{'collision',0x490},{'saved_pad',0x6fc},{'previous_ab',0xd}}
for _,w in ipairs({{'clock0',0x7f8},{'clock1',0x7f9},{'clock2',0x7fa},{'clock_timer',0x787},{'star_task',0x746},{'fireworks',0x6d7},{'flag_y',0xd4},{'flag_id',0x1b},{'flag_collision_y',0x70f},{'player_y_fraction',0x433},{'player_y_dummy',0x416},{'player_scroll_position',0x755},{'platform_scroll',0x3a1},{'whirlpool_flag',0x47d},{'scroll_lock',0x723},{'current_page',0x725},{'current_column',0x726},{'parser_task',0x71f},{'area_offset',0x72c},{'enemy_offset',0x739}}) do watches[#watches+1]=w end
for i=0,4 do for _,w in ipairs({{'whirlpool_page',0x46b},{'whirlpool_left',0x471},{'whirlpool_length',0x477}}) do watches[#watches+1]={w[1]..i,w[2]+i} end end
local function ram() local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b) end
local function step(f,mask)
 local row=job.inputs[f] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local original, counter=ram(),emu.framecount()
local function eval(trial,restore)
 if restore then savestate.load(state);assert(ram()==original and emu.framecount()==counter) end
 local changes={};for _,e in ipairs(trial.edits)do for f=e.frame,e.frame+e.length-1 do changes[f]=e.mask end end
 local lines={};local first40=nil
 for f=job.branch_frame+1,finish do
  step(f,changes[f]);if not first40 and r(0x57)==40 then first40=f end
  local line={f};for _,w in ipairs(watches)do line[#line+1]=r(w[2])end
  lines[#lines+1]=table.concat(line,',')
 end
 return table.concat(lines,'\n')..'\n',ram(),first40 or ''
end
local base,base_ram,base40=eval({id='baseline',edits={}},false)
local cf=assert(io.open(out..'/checkpoints.csv','w'));cf:write('trial_id,frame');for _,w in ipairs(watches)do cf:write(','..w[1])end;cf:write('\n')
local sf=assert(io.open(out..'/summary.csv','w'));sf:write('trial_id,first40\n')
local function save(id,lines,first)for line in lines:gmatch('[^\n]+')do cf:write(id..','..line..'\n')end;sf:write(id..','..first..'\n')end
save('baseline',base,base40)
for _,trial in ipairs(job.trials)do local lines,bytes,first=eval(trial,true);save(trial.id,lines,first)end
local repeat_lines,repeat_ram,repeat40=eval({edits={}},true);assert(repeat_lines==base and repeat_ram==base_ram and repeat40==base40)
cf:close();sf:close();local f=assert(io.open(out..'/complete.txt','w'));f:write('ok\n');f:close()
