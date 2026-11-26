-- Read-only mapping of already tested E028 movies. No RAM/register writes.
local j=dofile(assert(os.getenv('E028_REPLAY_JOB')))
local r=memory.readbyte
local fields={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},
 {'state',0x1d},{'x_page',0x6d},{'x',0x86},{'x_sub',0x400},{'speed',0x57},{'force',0x705},
 {'y',0xce},{'y_high',0xb5},{'y_speed',0x9f},{'facing',0x33},{'moving',0x45},
 {'camera_page',0x71a},{'camera_x',0x71c},{'right_page',0x71b},{'right_x',0x71d},
 {'scroll',0x6ff},{'side_timer',0x785},{'collision',0x490},{'player_size',0x754},
 {'pointer',0x750},{'entrance',0x751},{'area_type',0x74e},{'warp_control',0x6d6},
 {'scroll_lock',0x723},{'parser_task',0x71f},{'column_sets',0x71e},{'current_page',0x725},
 {'current_column',0x726},{'area_offset',0x72c},{'buffer_column',0x6a0},{'scroll32',0x73d},
 {'interval',0x77f},{'saved_pad',0x6fc},{'previous_ab',0xd},
 {'s0',0},{'s1',1},{'s2',2},{'s3',3},{'s4',4},{'s5',5},{'s6',6},{'s7',7},
 {'object_offset',8},{'adder',0xeb},
 {'abs_speed',0x700},{'friction_hi',0x701},{'friction_lo',0x702},
 {'clock0',0x7f8},{'clock1',0x7f9},{'clock2',0x7fa},{'clock_timer',0x787},
 {'star_task',0x746},{'fireworks',0x6d7},{'flag_y',0xd4},{'flag_id',0x1b},{'flag_collision_y',0x70f}}
local function bytes()local b={};for a=0,2047 do b[#b+1]=string.char(r(a))end;return table.concat(b)end
local function hex(s)return(s:gsub('.',function(b)return string.format('%02x',b:byte())end))end
local function values()local v={};for _,f in ipairs(fields)do v[#v+1]=r(f[2])end;return table.concat(v,',')end
local function header(file,prefix,suffix)file:write(prefix);for _,f in ipairs(fields)do file:write(','..f[1])end;file:write(suffix..'\n')end
local trace=assert(io.open(j.out..'/trace.csv','w'));header(trace,'frame',',ram_hex')
local function line(frame)return frame..','..values()..','..hex(bytes())..'\n'end
local shots={};for _,n in ipairs(j.shots or{})do shots[n]=true end
if emu.nesl then
 local function step(n)
  local row=j.inputs[n]or{0,0,0}
  if row[1]==1 then emu.softreset()elseif row[1]==2 then emu.poweron()end
  joypad.set(1,row[2]);joypad.set(2,row[3]);emu.frameadvance()
 end
 emu.loadrom(j.rom);for n=1,j.first-1 do step(n)end
 local s=savestate.create();savestate.save(s);local initial,counter=bytes(),emu.framecount()
 local saved={}
 for n=j.first,j.last do step(n);saved[#saved+1]=line(n);trace:write(saved[#saved]);if shots[n]then gui.savescreenshotas(j.out..'/frame-'..n..'.png')end end
 local ending=bytes();savestate.load(s);assert(bytes()==initial and emu.framecount()==counter)
 for n=j.first,j.last do step(n);assert(line(n)==saved[n-j.first+1])end
 assert(bytes()==ending)
else
 assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
 emu.setreadonly(true);emu.speedmode('maximum')
 local hooks=assert(io.open(j.out..'/hooks.csv','w'));header(hooks,'frame,site,cpu_a,cpu_x,cpu_y', '')
 -- All labels resolved in the byte-identical local smb1.lua symbol file.
 local sites={{'bg_entry',0xdc64},{'sample_begin',0xe3f0},{'sample_result',0xe42b},
  {'foot_check',0xdd1d},{'ground_land',0xdd44},{'side_check',0xdd9c},{'impede',0xdf4b},
  {'flag_contact',0xde41},{'flag_slide',0xb855},{'flag_finish',0xb899},
  {'timer_fireworks',0xd2f2},{'attach_pole',0xde88},{'friction',0xb5cc}}
 for _,site in ipairs(sites)do
  local name,address=site[1],site[2]
  memory.registerexec(address,function()
   local n=emu.framecount();if n<j.first or n>j.last then return end
   if(name=='sample_begin'or name=='sample_result')and memory.getregister('x')~=0 then return end
   hooks:write(n..','..name..','..memory.getregister('a')..','..memory.getregister('x')..','..memory.getregister('y')..','..values()..'\n')
  end)
 end
 emu.registerafter(function()
  local n=emu.framecount();if n>=j.first and n<=j.last then trace:write(line(n))end
  if shots[n]then gui.savescreenshotas(j.out..'/frame-'..n..'.png')end
 end)
 local neutral={A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
 while emu.framecount()<j.last do
  if not movie.playing()then joypad.set(1,neutral);joypad.set(2,neutral)end
  emu.frameadvance()
 end
 emu.registerafter(nil);for _,site in ipairs(sites)do memory.registerexec(site[2],nil)end
 hooks:close()
end
trace:close();local done=assert(io.open(j.out..'/complete.txt','w'));done:write('ok\n');done:close()
if not emu.nesl then emu.exit()end
