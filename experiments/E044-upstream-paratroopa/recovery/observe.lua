-- E044: reobserve only the four fixed histories in the completed harness job.
-- Based on E028; all observation is read-only, with complete state controls.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('E044_OBSERVATION_OUT'))
local finish=job.end_frame
assert(job.branch_frame==16085 and finish==16420 and #job.trials==31)
local r=memory.readbyte
local watches={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},{'speed',0x57},{'force',0x705},{'abs_speed',0x700},{'friction_hi',0x701},{'friction_lo',0x702},{'running_speed',0x703},{'running_timer',0x783},{'y',0xce},{'yhigh',0xb5},{'yspeed',0x9f},{'state',0x1d},{'facing',0x33},{'moving',0x45},{'camera_page',0x71a},{'camera_x',0x71c},{'side_timer',0x785},{'scroll',0x6ff},{'pointer',0x750},{'entrance',0x751},{'area_type',0x74e},{'interval',0x77f},{'screen_timer',0x7a0},{'screen_task',0x73c},{'change_area',0x6de},{'alt_entrance',0x752},{'warp_control',0x6d6},{'collision',0x490},{'saved_pad',0x6fc},{'previous_ab',0xd}}
for _,w in ipairs({{'clock0',0x7f8},{'clock1',0x7f9},{'clock2',0x7fa},{'clock_timer',0x787},{'star_task',0x746},{'fireworks',0x6d7},{'flag_y',0xd4},{'flag_id',0x1b},{'flag_collision_y',0x70f},{'player_y_fraction',0x433},{'player_y_dummy',0x416},{'player_scroll_position',0x755},{'platform_scroll',0x3a1},{'whirlpool_flag',0x47d},{'scroll_lock',0x723},{'current_page',0x725},{'current_column',0x726},{'parser_task',0x71f},{'area_offset',0x72c},{'enemy_offset',0x739}}) do watches[#watches+1]=w end
for i=0,4 do for _,w in ipairs({{'whirlpool_page',0x46b},{'whirlpool_left',0x471},{'whirlpool_length',0x477}}) do watches[#watches+1]={w[1]..i,w[2]+i} end end
for _,w in ipairs({{'vertical_force',0x709},{'vertical_force_down',0x70a},{'frame_counter',0x09},{'timer_control',0x747},{'stomp_timer',0x791},{'stomp_chain',0x484},{'player_size',0x754},{'player_status',0x756},{'injury_timer',0x79e},{'player_bbox',0x499},{'jump_origin_y',0x708},{'jump_origin_page',0x707},{'diff_to_halt_jump',0x706}}) do watches[#watches+1]=w end
for i=0,5 do
 for _,w in ipairs({{'enemy_flag',0x0f},{'enemy_id',0x16},{'enemy_state',0x1e},{'enemy_page',0x6e},{'enemy_x',0x87},{'enemy_xsub',0x401},{'enemy_y',0xcf},{'enemy_y_high',0xb6},{'enemy_yspeed',0xa0},{'enemy_speed',0x58},{'enemy_dir',0x46},{'enemy_collision',0x491},{'enemy_bbox',0x49a},{'enemy_y_fraction',0x434},{'enemy_y_dummy',0x417}}) do watches[#watches+1]={w[1]..i,w[2]+i} end
end
local function ram() local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b) end
local function hex(bytes) return (bytes:gsub('.',function(b)return string.format('%02x',b:byte())end)) end
local function step(f,mask)
 local row=assert(job.inputs[f])
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
local function target()
 for _,p in ipairs(job.target) do if r(p[1])~=p[2] then return false end end
 return #job.target>0
end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local original,counter=ram(),emu.framecount()
local branch=assert(io.open(out..'/branch-ram.hex','w'));branch:write(hex(original)..'\n');branch:close()
local wf=assert(io.open(out..'/watches.csv','w'));wf:write('name,address\n');for _,w in ipairs(watches) do wf:write(w[1]..','..w[2]..'\n') end;wf:close()
local function eval(trial,restore)
 if restore then savestate.load(state);assert(ram()==original and emu.framecount()==counter) end
 local changes={};for _,e in ipairs(trial.edits) do for f=e.frame,e.frame+e.length-1 do changes[f]=e.mask end end
 local lines,frames,first40,hit={},{},nil,nil
 for f=job.branch_frame+1,finish do
  step(f,changes[f]);if not first40 and r(0x57)==40 then first40=f end
  if not hit and target() then hit=f end
  local line={f};for _,w in ipairs(watches) do line[#line+1]=r(w[2]) end
  lines[#lines+1]=table.concat(line,',')
  frames[#frames+1]=f..','..hex(ram())
 end
 return table.concat(lines,'\n')..'\n',ram(),first40 or '',table.concat(frames,'\n')..'\n',hit or ''
end
local base,base_ram,base40,base_frames,base_hit=eval({id='baseline',edits={}},false)
local cf=assert(io.open(out..'/checkpoints.csv','w'));cf:write('trial_id,frame');for _,w in ipairs(watches) do cf:write(','..w[1]) end;cf:write('\n')
local gf=assert(io.open(out..'/geometry-ram.csv','w'));gf:write('trial_id,frame,ram_hex\n')
local sf=assert(io.open(out..'/summary.csv','w'));sf:write('trial_id,first40,target_frame\n')
local tf=assert(io.open(out..'/terminal.csv','w'));tf:write('trial_id,ram_hex\n')
local function save(id,lines,bytes,first,frames,hit)
 for line in lines:gmatch('[^\n]+') do cf:write(id..','..line..'\n') end
 for line in frames:gmatch('[^\n]+') do gf:write(id..','..line..'\n') end
 sf:write(id..','..first..','..hit..'\n');tf:write(id..','..hex(bytes)..'\n')
end
save('baseline',base,base_ram,base40,base_frames,base_hit)
for _,trial in ipairs(job.trials) do
 local lines,bytes,first,frames,hit=eval(trial,true)
 if trial.id=='noop' then assert(lines==base and bytes==base_ram and first==base40 and frames==base_frames and hit==base_hit) end
 save(trial.id,lines,bytes,first,frames,hit)
end
local lines,bytes,first,frames,hit=eval({edits={}},true)
assert(lines==base and bytes==base_ram and first==base40 and frames==base_frames and hit==base_hit)
cf:close();gf:close();sf:close();tf:close()
local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close()
