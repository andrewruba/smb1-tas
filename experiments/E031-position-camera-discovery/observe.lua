-- E031 read-only spring observer; adapted from E026 without gameplay writes.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('E031_SPRING_OUT'))
local finish=job.end_frame
local r=memory.readbyte
local watches={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'xpage',0x6d},{'x',0x86},{'xsub',0x400},{'speed',0x57},{'force',0x705},{'abs_speed',0x700},{'friction_hi',0x701},{'friction_lo',0x702},{'running_speed',0x703},{'running_timer',0x783},{'y',0xce},{'yhigh',0xb5},{'yspeed',0x9f},{'state',0x1d},{'facing',0x33},{'moving',0x45},{'camera_page',0x71a},{'camera_x',0x71c},{'side_timer',0x785},{'scroll',0x6ff},{'pointer',0x750},{'entrance',0x751},{'area_type',0x74e},{'interval',0x77f},{'screen_timer',0x7a0},{'screen_task',0x73c},{'change_area',0x6de},{'alt_entrance',0x752},{'warp_control',0x6d6},{'collision',0x490},{'saved_pad',0x6fc},{'previous_ab',0xd}}
for _,w in ipairs({{'spring_control',0x70e},{'spring_timer',0x786},{'spring_force',0x6db},{'scroll_position',0x755},{'relative_x',0x3ad},{'scroll_amount',0x775},{'platform_scroll',0x3a1},{'player_size',0x754},{'player_status',0x756},{'spring_flag',0x11},{'spring_id',0x18},{'spring_x',0x89},{'spring_y',0xd1},{'y_fraction',0x433},{'y_dummy',0x416},{'vertical_force',0x709},{'vertical_force_down',0x70a}}) do watches[#watches+1]=w end
local function ram() local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b) end
local function step(f,mask)
 local row=job.inputs[f] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()
end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local original, counter=ram(),emu.framecount()
local snapshot=assert(io.open(out..'/branch-ram.hex','w'));snapshot:write(original:gsub('.',function(b)return string.format('%02x',b:byte())end)..'\n');snapshot:close()
local full=assert(io.open(out..'/ram-window.csv','w'));full:write('trial_id,frame,ram_hex\n')
local function eval(trial,restore)
 if restore then savestate.load(state);assert(ram()==original and emu.framecount()==counter) end
 local changes={};for _,e in ipairs(trial.edits)do for f=e.frame,e.frame+e.length-1 do changes[f]=e.mask end end
 local lines={};local first40=nil
 for f=job.branch_frame+1,finish do
  step(f,changes[f]);if trial.id and f<=11420 then full:write(trial.id..','..f..','..ram():gsub('.',function(b)return string.format('%02x',b:byte())end)..'\n') end;if not first40 and r(0x57)==40 then first40=f end
  local line={f};for _,w in ipairs(watches)do line[#line+1]=r(w[2])end
  lines[#lines+1]=table.concat(line,',')
 end
 return table.concat(lines,'\n')..'\n',ram(),first40 or ''
end
local base,base_ram,base40=eval({id='baseline',edits={}},false)
local cf=assert(io.open(out..'/checkpoints.csv','w'));cf:write('trial_id,frame');for _,w in ipairs(watches)do cf:write(','..w[1])end;cf:write('\n')
local sf=assert(io.open(out..'/summary.csv','w'));sf:write('trial_id,first40\n')
local tf=assert(io.open(out..'/terminal.csv','w'));tf:write('trial_id,ram_hex\n')
local function terminal(id,bytes)tf:write(id..','..bytes:gsub('.',function(b)return string.format('%02x',b:byte())end)..'\n')end
local function save(id,lines,first)for line in lines:gmatch('[^\n]+')do cf:write(id..','..line..'\n')end;sf:write(id..','..first..'\n')end
save('baseline',base,base40);terminal('baseline',base_ram)
for _,trial in ipairs(job.trials)do local lines,bytes,first=eval(trial,true);save(trial.id,lines,first);terminal(trial.id,bytes)end
local repeat_lines,repeat_ram,repeat40=eval({edits={}},true);assert(repeat_lines==base and repeat_ram==base_ram and repeat40==base40)
cf:close();sf:close();tf:close();full:close();local f=assert(io.open(out..'/complete.txt','w'));f:write('ok\n');f:close()
