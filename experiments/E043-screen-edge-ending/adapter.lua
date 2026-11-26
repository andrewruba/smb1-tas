-- E043 unchanged-input observation. No writes to RAM or ROM; probes are post-frame reconstruction.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('E043_JOB')))
local out=assert(os.getenv('E043_OUT'))
local r=memory.readbyte
local reference={}
local input=assert(io.open(assert(os.getenv('E043_REFERENCE')),'r'))
assert(input:read('*l')=='frame,ram_hex')
for line in input:lines()do local frame,bytes=line:match('^(%d+),([0-9a-f]+)$');assert(frame and #bytes==4096);reference[tonumber(frame)]=bytes end
input:close();assert(#reference==13000)
local function compare(frame,bytes)
 if reference[frame]~=bytes then
  local f=assert(io.open(out..'/mismatch.txt','w'));f:write('frame='..frame..'\nactual='..bytes..'\nexpected='..(reference[frame]or'absent')..'\n');f:close()
  error('Canonical FCEUX RAM mismatch at inputframe '..frame)
 end
end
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
local function section(level,area,x,y,pointer)
 return r(0x75f)==3 and r(0x75c)==level and r(0x770)==1 and r(0x772)==3 and r(0xe)==8 and r(0x74e)==area and r(0x6d)==0 and r(0x86)==x and r(0xce)==y and r(0xb5)==1 and (not pointer or r(0x750)==pointer)
end
local function probe(f)
 local start=14;if r(0x714)==0 and r(0x754)==0 then start=(r(0x704)==0 and 0 or 7)end
 local lines={};local px=r(0x6d)*256+r(0x86)
 for i=0,6 do
  local x=px+r(0xe3b0+start+i);local y=(r(0xce)+r(0xe3cc+start+i))%256
  local col=math.floor(x/16)%32;local row=math.floor(y/16)-2
  -- Exact 8-bit row subtraction from BlockBufferCollision, including status-area wrap.
  local address=(col<16 and 0x500 or 0x5d0)+(col%16)+(row*16)%256
  lines[#lines+1]=table.concat({f,i,start,x,y,address,r(address)},',')
 end
 return table.concat(lines,'\n')
end
local function line(f)local values={f};for _,w in ipairs(watches)do values[#values+1]=r(w[2])end;return table.concat(values,',')end
assert(job.parent=='donor' and job.end_frame==13000)
emu.loadrom(job.rom)
-- Reproduce the existing power-on movie startup deadframe before original row1.
-- This does not insert an FM2 command or alter any controller row.
emu.poweron()
local branch=nil
for f=1,job.end_frame do
 assert(job.inputs[f][1]==0,'original donor has no reset commands');step(f)
 if f<=260 then compare(f,hex(ram()))end
 if f==260 then local g=assert(io.open(out..'/startup-gate.txt','w'));g:write('260 full RAM frames match canonical FCEUX\n');g:close()end
 if section(0,1,40,176)then assert(f>260);branch=f;compare(f,hex(ram()));break end
end
assert(branch,'4-1 control not reached within fixed horizon')
local state=savestate.create();savestate.save(state)
local original,counter=ram(),emu.framecount()
local function evaluate(restore)
 if restore then savestate.load(state);assert(ram()==original and emu.framecount()==counter,'full-state branch restore')end
 local trace,snapshots,probes={line(branch)},{hex(original)},{probe(branch)}
 local last,target=branch,nil
 for f=branch+1,job.end_frame do
  assert(job.inputs[f][1]==0,'unexpected reset in section')
  local before=emu.framecount();step(f);assert(emu.framecount()==before+1,'frame counter')
  trace[#trace+1]=line(f);snapshots[#snapshots+1]=hex(ram());compare(f,snapshots[#snapshots]);probes[#probes+1]=probe(f);last=f
  if section(1,2,40,48,65)then target=f;break end
 end
 return trace,snapshots,probes,last,target,ram()
end
local trace,snapshots,probes,last,target,terminal=evaluate(false)
local again,again_ram,again_probes,again_last,again_target,again_terminal=evaluate(true)
assert(last==again_last and target==again_target and terminal==again_terminal,'repeat terminal/target')
assert(#trace==#again and #snapshots==#again_ram and #probes==#again_probes)
for i=1,#trace do assert(trace[i]==again[i] and snapshots[i]==again_ram[i] and probes[i]==again_probes[i],'repeat frame '..(branch+i-1))end
local function write(name,text)local f=assert(io.open(out..'/'..name,'w'));f:write(text);f:close()end
local header={'frame'};for _,w in ipairs(watches)do header[#header+1]=w[1]end
write('trace.csv',table.concat(header,',')..'\n'..table.concat(trace,'\n')..'\n')
local ramlines={'frame,ram_hex'};for i,s in ipairs(snapshots)do ramlines[#ramlines+1]=(branch+i-1)..','..s end
write('ram.csv',table.concat(ramlines,'\n')..'\n')
write('post-frame-probes.csv','frame,probe_index,adder_start,world_x,y,buffer_address,tile\n'..table.concat(probes,'\n')..'\n')
write('branch-ram.hex',hex(original)..'\n');write('terminal-ram.hex',hex(terminal)..'\n')
write('summary.csv','branch_frame,terminal_frame,target_frame,repeat_frames\n'..branch..','..last..','..(target or '')..','..#trace..'\n')
write('complete.txt','ok\n')
