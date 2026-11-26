-- Read-only E023 observer adapted from the independently verified E020 worker.
-- These addresses are from the byte-identical Japan/USA PRG0 build; observers
-- read RAM/registers only. FCEUX plays the original movie from reset/power.
local out = assert(os.getenv('SMB1_E023_OUT'))
local first = assert(tonumber(os.getenv('SMB1_E023_START')))
local last = assert(tonumber(os.getenv('SMB1_E023_END')))
local capture_all = os.getenv('SMB1_E023_CAPTURE_ALL') == '1'
assert(rom.gethash('md5'):lower() == '8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true)
emu.speedmode('maximum')
local r = memory.readbyte
local fields = {
 {'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},
 {'state',0x1d},{'area_type',0x74e},{'area_pointer',0x750},{'entrance_page',0x751},
 {'x_page',0x6d},{'x',0x86},{'x_sub',0x400},{'x_speed',0x57},{'x_force',0x705},
 {'x_absolute',0x700},{'facing',0x33},{'moving',0x45},{'friction_high',0x701},
 {'friction_low',0x702},{'running_speed',0x703},{'running_timer',0x783},
 {'cap_left',0x450},{'cap_right',0x456},{'y',0xce},{'y_high',0xb5},
 {'y_speed',0x9f},{'y_fraction',0x433},{'y_dummy',0x416},{'vertical_force',0x709},
 {'collision',0x490},{'side_timer',0x785},{'camera_page',0x71a},{'camera_x',0x71c},
 {'scroll',0x6ff},{'pos_for_scroll',0x755},{'platform_scroll',0x3a1},
 {'scroll_amount',0x775},{'saved_pad',0x6fc},{'ab',0xa},{'lr',0xc},{'ud',0xb},
 {'previous_ab',0xd},{'swimming',0x704},{'interval',0x77f},{'screen_timer',0x7a0},
 {'screen_task',0x73c},{'end_timer',0x7a1},{'pause',0x776},{'pause_timer',0x777},
 {'frame_counter',9},{'timer_divider',0x787},{'clock0',0x7f8},{'clock1',0x7f9},
 {'clock2',0x7fa},{'vine_count',0x398},{'vine_height',0x399},{'right_page',0x71b},
 {'right_x',0x71d},{'climb_timer',0x789},{'scratch4',4},{'scratch6',6},{'scratch7',7},
 {'change_timer',0x6de},{'current_page',0x725},{'area_offset',0x72c},
 {'enemy_offset',0x739},{'area_parser_task',0x71f},{'scroll_lock',0x723},
 {'bb_0574',0x574},{'bb_0584',0x584},{'bb_0594',0x594},
 {'player_size',0x754},{'player_status',0x756},{'primary_hard',0x76a},
 {'secondary_hard',0x6cc},{'vertical_force_down',0x70a},{'object_offset',0x8},
 {'scratch0',0},{'scratch1',1},{'scratch2',2},{'scratch3',3},{'scratch5',5},
 {'player_bbox_ctrl',0x499},{'player_bbox_left',0x4ac},{'player_bbox_top',0x4ad},
 {'player_bbox_right',0x4ae},{'player_bbox_bottom',0x4af}
}
for i=0,6 do fields[#fields+1] = {'rng'..i,0x7a7+i} end
for i=0,5 do
 for _,v in ipairs({{'enemy_flag',0xf},{'enemy_id',0x16},{'enemy_state',0x1e},
                   {'enemy_page',0x6e},{'enemy_x',0x87},{'enemy_y',0xcf},
                   {'enemy_dir',0x46},{'cannon_timer',0x47d},{'enemy_y_high',0xb6},
                   {'enemy_y_speed',0xa0},{'enemy_y_force',0x434},{'enemy_y_dummy',0x417},
                   {'platform_collision',0x3a2},{'enemy_bbox_ctrl',0x49a}}) do
  fields[#fields+1] = {v[1]..i,v[2]+i}
 end
 for _,v in ipairs({{'enemy_bbox_left',0x4b0},{'enemy_bbox_top',0x4b1},
                   {'enemy_bbox_right',0x4b2},{'enemy_bbox_bottom',0x4b3}}) do
  fields[#fields+1] = {v[1]..i,v[2]+4*i}
 end
end
local f = assert(io.open(out..'/trace.csv','w'))
local h = assert(io.open(out..'/hooks.csv','w'))
f:write('frame')
h:write('frame,site,cpu_a,cpu_x,cpu_y')
for _,w in ipairs(fields) do f:write(','..w[1]); h:write(','..w[1]) end
f:write('\n'); h:write('\n')
local function wanted(frame) return frame >= first and frame <= last end

-- ScrollHandler $AF93: smb1.lst:5670 / prg.asm:4165.
-- PlayerBGCollision $DC64: smb1.lst:12605 / prg.asm:11100.
-- Entry callbacks observe the state before the named instruction executes.
-- Background collision begins after ScrollHandler's screen correction.
-- Added sites resolved against local/reference/smb1-disassembly/smb1.lua:
-- platform_test: ChkForPlayerC_LargeP; platform_collision: ProcLPlatCollisions;
-- platform_top_check: ChkForTopCollision; platform_land: SetCollisionFlag;
-- platform_position: PositionPlayerOnVPlat. X/object_offset identify the slot;
-- platform_position is before the player receives platformY-32.
-- jump_check/proc_jump/jump_start are CheckForJumping/ProcJumping/InitJS.
-- foot_tiles: ChkFootMTile; here scratch0/1 hold right/left foot metatiles,
-- scratch2 is the sampled row, scratch4 the player Y nibble, and scratch6/7
-- the block-buffer pointer. These scratch meanings do not hold at other sites.
local hooks = {
 {'scroll_entry',0xAF93},{'bg_collision',0xDC64},
 {'flag_contact',0xDE41},{'axe_contact',0xDE0E},
 {'vine_attach',0xDE88},{'vine_offset',0xDEA1},{'vine_exit',0xDEBC},
 {'climb_move',0xB3CF},{'climb_swap',0xB40A},{'screen_clamp',0xB013},
 {'pipe_check',0xDDBB},
 {'platform_test',0xDB5F},{'platform_collision',0xDBBC},
 {'platform_top_check',0xDBCF},{'platform_land',0xDBEB},{'platform_position',0xDC21},
 {'jump_check',0xB479},{'proc_jump',0xB48B},{'jump_start',0xB4A0},
 {'foot_check',0xDCF6},{'foot_tiles',0xDD1D},{'ground_land',0xDD44}
}
for _,hook in ipairs(hooks) do
 local label, address = hook[1], hook[2]
 memory.registerexec(address, function()
  local frame = emu.framecount()
  if wanted(frame) then
   h:write(frame..','..label..','..memory.getregister('a')..','..
           memory.getregister('x')..','..memory.getregister('y'))
   for _,w in ipairs(fields) do h:write(','..r(w[2])) end
   h:write('\n')
  end
 end)
end
emu.registerafter(function()
 local frame = emu.framecount()
 if frame == first or frame == last or (capture_all and wanted(frame)) then
  gui.savescreenshotas(out..'/frame-'..frame..'.png')
 end
 if wanted(frame) then
  f:write(frame)
  for _,w in ipairs(fields) do f:write(','..r(w[2])) end
  f:write('\n')
 end
end)
local neutral = {A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
while emu.framecount() < last do
 if not movie.playing() then joypad.set(1,neutral); joypad.set(2,neutral) end
 emu.frameadvance()
end
emu.registerafter(nil)
for _,hook in ipairs(hooks) do memory.registerexec(hook[2],nil) end
f:close(); h:close()
local done = assert(io.open(out..'/complete.txt','w'))
done:write('ok\n'); done:close()
emu.exit()
