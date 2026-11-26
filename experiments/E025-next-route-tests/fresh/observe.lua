-- E025 existing-movie diagnostics. Observers read RAM/CPU registers only.
-- All instruction addresses match the verified PRG0 smb1.lst. No gameplay writes.
local out=assert(os.getenv('SMB1_E025_FRESH_OUT'))
local last=assert(tonumber(os.getenv('SMB1_E025_FRESH_END')))
local coins=os.getenv('SMB1_E025_FRESH_COINS')=='1'
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true);emu.speedmode('maximum')
local r=memory.readbyte
local fields={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},
 {'state',0x1d},{'area_type',0x74e},{'area_pointer',0x750},{'entrance',0x751},
 {'x_page',0x6d},{'x',0x86},{'x_sub',0x400},{'speed',0x57},{'force',0x705},
 {'y',0xce},{'y_high',0xb5},{'y_speed',0x9f},{'y_force',0x433},{'facing',0x33},
 {'camera_page',0x71a},{'camera_x',0x71c},{'right_page',0x71b},{'right_x',0x71d},
 {'current_page',0x725},{'current_column',0x726},{'block_column',0x6a0},
 {'area_offset',0x72c},{'enemy_offset',0x739},{'parser_task',0x71f},{'scroll_lock',0x723},
 {'side_timer',0x785},{'collision',0x490},{'interval',0x77f},{'star_task',0x746},
 {'clock0',0x7f8},{'clock1',0x7f9},{'clock2',0x7fa},{'coin_tally',0x75e},
 {'player_size',0x754},{'player_status',0x756},{'saved_pad',0x6fc},
 {'scratch2',2},{'scratch3',3},{'scratch4',4},{'scratch6',6},{'scratch7',7}}
for i=0,5 do for _,v in ipairs({{'enemy_flag',0xf},{'enemy_id',0x16},{'enemy_state',0x1e},
 {'enemy_page',0x6e},{'enemy_x',0x87},{'enemy_y',0xcf},{'enemy_y_high',0xb6},
 {'enemy_speed',0x58},{'enemy_dir',0x46}}) do fields[#fields+1]={v[1]..i,v[2]+i} end end
local trace=assert(io.open(out..'/trace.csv','w'))
local events=assert(io.open(out..'/events.csv','w'))
local columns=assert(io.open(out..'/columns.csv','w'))
local ct=assert(io.open(out..'/coins.csv','w'))
trace:write('frame,visit');events:write('frame,visit,site,cpu_a,cpu_x,cpu_y,cpu_p')
for _,v in ipairs(fields) do trace:write(','..v[1]);events:write(','..v[1]) end
trace:write('\n');events:write('\n')
columns:write('frame,visit,world,level,area_type,area_pointer,entrance,world_column,buffer_column,tiles_hex\n')
ct:write('frame,visit,phase,world,level,area_type,area_pointer,player_x,x_sub,player_y,state,y_speed,probe_index,probe_x,probe_y,metatile,block_pointer,row_offset,foot_after,side_after,land_after,impede_after')
for i=0,6 do ct:write(',probe'..i) end
ct:write('\n')
local visit=0
local coin_frame=-1
local coin_info=nil
local foot_after,side_after,land_after,impede_after=0,0,0,0
local probe_index,probe_x,probe_y=-1,-1,-1
local last_slot5=''
local function snap(file,prefix)
 file:write(prefix);for _,v in ipairs(fields) do file:write(','..r(v[2])) end;file:write('\n')
end
local function event(site)
 local frame=emu.framecount();if frame<1 or frame>last then return end
 snap(events,frame..','..visit..','..site..','..memory.getregister('a')..','..
  memory.getregister('x')..','..memory.getregister('y')..','..memory.getregister('p'))
end
local function tile(x,y)
 local row=math.floor((y%256)/16)-2
 if row<0 or row>12 then return -1 end
 local col=math.floor(x/16)%32
 return r((col<16 and 0x500 or 0x5d0)+(col%16)+16*row)
end
local function probes()
 local start=14
 if r(0x714)==0 and r(0x754)==0 then start=(r(0x704)==0 and 0 or 7) end
 local t={};local px=r(0x6d)*256+r(0x86)
 for i=0,6 do t[#t+1]=tile(px+r(0xe3b0+start+i),r(0xce)+r(0xe3cc+start+i)) end
 return t
end
local function coinrow(phase)
 local c=assert(coin_info)
 ct:write(emu.framecount()..','..visit..','..phase..','..r(0x75f)..','..r(0x75c)..','..r(0x74e)..','..r(0x750)..','..
  (r(0x6d)*256+r(0x86))..','..r(0x400)..','..r(0xce)..','..r(0x1d)..','..r(0x9f)..','..
  c.index..','..c.x..','..c.y..','..c.tile..','..c.pointer..','..c.row..','..
  foot_after..','..side_after..','..land_after..','..impede_after)
 local t=probes();for _,v in ipairs(t) do ct:write(','..v) end;ct:write('\n')
end
local hooks={}
local function hook(address,fn) hooks[#hooks+1]=address;memory.registerexec(address,fn) end
hook(0x8fe4,function() visit=visit+1;event('initialize_area') end)
-- Castle's own return site, before PLA: X and carry still identify allocation.
hook(0x9852,function() event('castle_slot_return') end)
hook(0x9868,function() event('castle_star_created') end)
hook(0x99cf,function() event('pole_flag_created') end)
hook(0xb2bf,function() event('pole_slide_missing_flag') end)
-- Hook only the actual player probes; indices use the verified ROM adder tables.
hook(0xe3f0,function()
 if coins and memory.getregister('x')==0 then
  probe_index=memory.getregister('y')
  probe_x=r(0x6d)*256+r(0x86)+r(0xe3b0+probe_index)
  probe_y=(r(0xce)+r(0xe3cc+probe_index))%256
 end
end)
hook(0xde05,function()
 if not coins then return end
 coin_frame=emu.framecount();foot_after=0;side_after=0;land_after=0;impede_after=0
 coin_info={index=probe_index,x=probe_x,y=probe_y,tile=r(3),pointer=r(6)+256*r(7),row=r(2)}
 event('coin_collection');coinrow('before')
end)
hook(0xdcf6,function() if emu.framecount()==coin_frame then foot_after=foot_after+1 end end)
hook(0xdd5e,function() if emu.framecount()==coin_frame then side_after=side_after+1 end end)
hook(0xdd44,function() if emu.framecount()==coin_frame then land_after=land_after+1 end end)
hook(0xdf4b,function() if emu.framecount()==coin_frame then impede_after=impede_after+1 end end)
-- At this RTS all13 rows have actually been written to the collision buffer.
hook(0x9503,function()
 if not coins then return end
 local column=r(0x725)*16+r(0x726);local physical=r(0x6a0)
 assert(column%32==physical,'renderer/physical column mismatch')
 local hex={};for row=0,12 do hex[#hex+1]=string.format('%02x',r((physical<16 and 0x500 or 0x5d0)+(physical%16)+16*row)) end
 columns:write(emu.framecount()..','..visit..','..r(0x75f)..','..r(0x75c)..','..r(0x74e)..','..r(0x750)..','..
  r(0x751)..','..column..','..physical..','..table.concat(hex)..'\n')
end)
emu.registerafter(function()
 local frame=emu.framecount()
 if frame>=1 and frame<=last then
  snap(trace,frame..','..visit)
  local current=r(0x14)..':'..r(0x1b)
  if current~=last_slot5 then event('slot5_after_frame_change');last_slot5=current end
  if frame==coin_frame then coinrow('after') end
 end
end)
while emu.framecount()<last do emu.frameadvance() end
emu.registerafter(nil);for _,address in ipairs(hooks) do memory.registerexec(address,nil) end
trace:close();events:close();columns:close();ct:close()
local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();emu.exit()
