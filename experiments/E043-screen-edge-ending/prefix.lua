-- E043 unchanged-input observation. No writes to RAM or ROM; probes are post-frame reconstruction.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('E043_JOB')))
local out=assert(os.getenv('E043_OUT'))
local r=memory.readbyte
local watches={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},{'speed',0x57},{'force',0x705},{'abs_speed',0x700},{'friction_hi',0x701},{'friction_lo',0x702},{'running_speed',0x703},{'running_timer',0x783},{'y',0xce},{'yhigh',0xb5},{'yspeed',0x9f},{'state',0x1d},{'facing',0x33},{'moving',0x45},{'camera_page',0x71a},{'camera_x',0x71c},{'side_timer',0x785},{'scroll',0x6ff},{'pointer',0x750},{'entrance',0x751},{'area_type',0x74e},{'interval',0x77f},{'screen_timer',0x7a0},{'screen_task',0x73c},{'change_area',0x6de},{'alt_entrance',0x752},{'warp_control',0x6d6},{'collision',0x490},{'saved_pad',0x6fc},{'previous_ab',0xd}}
for _,w in ipairs({{'clock0',0x7f8},{'clock1',0x7f9},{'clock2',0x7fa},{'clock_timer',0x787},{'star_task',0x746},{'fireworks',0x6d7},{'flag_y',0xd4},{'flag_id',0x1b},{'flag_collision_y',0x70f},{'player_y_fraction',0x433},{'player_y_dummy',0x416},{'player_scroll_position',0x755},{'platform_scroll',0x3a1},{'whirlpool_flag',0x47d},{'scroll_lock',0x723},{'current_page',0x725},{'current_column',0x726},{'parser_task',0x71f},{'area_offset',0x72c},{'enemy_offset',0x739}}) do watches[#watches+1]=w end

for _,w in ipairs({{'frame_counter',0x09},{'climb_timer',0x789},{'relative_x',0x3ad},{'right_page',0x71b},{'right_x',0x71d},{'player_size',0x754},{'player_status',0x756},{'crouch',0x714},{'swimming',0x704},{'collision_disabled',0x716}})do watches[#watches+1]=w end
for i=0,5 do for _,w in ipairs({{'enemy_flag',0xf},{'enemy_id',0x16},{'enemy_state',0x1e},{'enemy_page',0x6e},{'enemy_x',0x87},{'enemy_y',0xcf},{'enemy_yhigh',0xb6},{'enemy_speed',0x58},{'enemy_direction',0x46}})do watches[#watches+1]={w[1]..i,w[2]+i}end end
local function ram()local b={};for a=0,2047 do b[#b+1]=string.char(r(a))end;return table.concat(b)end
local function hex(s)return(s:gsub('.',function(c)return string.format('%02x',string.byte(c))end))end
local function step(f)
 local row=assert(job.inputs[f]);if row[1]==1 then emu.softreset()elseif row[1]==2 then emu.poweron()end
 joypad.set(1,row[2]);joypad.set(2,row[3]);emu.frameadvance()
end
-- No extra startup command: use precisely the same loadrom and input rows as donor-001.
assert(job.parent=='donor' and job.end_frame==13000)
local trace=assert(io.open(out..'/trace.csv','w'))
trace:write('frame,native_counter');for _,w in ipairs(watches)do trace:write(','..w[1])end;trace:write('\n')
local snapshots=assert(io.open(out..'/startup-ram.csv','w'));snapshots:write('frame,ram_hex\n')
local transitions=assert(io.open(out..'/transitions.csv','w'));transitions:write('frame,mode,task,world,level,engine,xpage,x,y,area_type\n')
local previous=nil
local function sample(f)
 local line={f,emu.framecount()};for _,w in ipairs(watches)do line[#line+1]=r(w[2])end;trace:write(table.concat(line,',')..'\n')
 if f<=260 or f==job.end_frame then snapshots:write(f..','..hex(ram())..'\n')end
 local key=table.concat({r(0x770),r(0x772),r(0x75f),r(0x75c),r(0xe)},',')
 if key~=previous then transitions:write(f..','..key..','..r(0x6d)..','..r(0x86)..','..r(0xce)..','..r(0x74e)..'\n');previous=key end
end
emu.loadrom(job.rom);sample(0)
for f=1,job.end_frame do assert(job.inputs[f][1]==0,'original donor has no reset commands');step(f);sample(f)end
trace:close();snapshots:close();transitions:close()
local t=assert(io.open(out..'/terminal-ram.hex','w'));t:write(hex(ram())..'\n');t:close()
local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close()
