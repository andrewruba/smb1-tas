-- E025 coin/contact finite input gate, adapted from E023. No memory writes; full savestate restoration.
assert(emu and emu.nesl)
local j=dofile(assert(os.getenv('SMB1_HARNESS_JOB')));local r=memory.readbyte
local fields={{'world',0x75f},{'level',0x75c},{'engine',0xe},{'state',0x1d},{'x_page',0x6d},{'x',0x86},{'x_sub',0x400},{'speed',0x57},{'force',0x705},{'facing',0x33},{'moving',0x45},{'y',0xce},{'y_high',0xb5},{'y_speed',0x9f},{'camera_page',0x71a},{'camera_x',0x71c},{'screen_right_page',0x71b},{'vine_count',0x398},{'vine_height',0x399},{'vine_x',0x8c},{'vine_page',0x73},{'vine_y',0xd4},{'climb_timer',0x789},{'collision',0x490},{'destination',0x750},{'entrance',0x751},{'saved_pad',0x6fc},{'bb_0500',0x500},{'bb_0510',0x510},{'bb_0520',0x520},{'bb_0530',0x530},{'bb_0540',0x540},{'bb_0550',0x550},{'bb_0561',0x561},{'bb_0572',0x572}}
for _,f in ipairs({{'mode',0x770},{'task',0x772},{'area_type',0x74e},{'pause',0x776},{'frame_counter',9},{'scroll_lock',0x723},{'current_page',0x725},{'area_offset',0x72c},{'enemy_offset',0x739},{'area_parser_task',0x71f},{'scroll_amount',0x775},{'player_scroll',0x6ff},{'side_timer',0x785},{'bb_0504',0x504},{'bb_0574',0x574},{'bb_0584',0x584},{'bb_0594',0x594},{'bb_05a4',0x5a4},{'bb_05b4',0x5b4}}) do fields[#fields+1]=f end
for _,f in ipairs({{'player_size',0x754},{'player_status',0x756},{'primary_hard',0x76a},{'secondary_hard',0x6cc},{'interval',0x77f}}) do fields[#fields+1]=f end
-- Lift phase, jump-edge, and camera state are observations only. Full enemy
-- identity/position is retained so a recycled slot is not mistaken for a lift.
for _,f in ipairs({{'previous_ab',0xd},{'ab',0xa},{'lr',0xc},{'ud',0xb},
 {'pos_for_scroll',0x755},{'platform_scroll',0x3a1},{'vertical_force',0x709},
 {'vertical_force_down',0x70a},{'y_fraction',0x433},{'y_dummy',0x416},
 {'player_bbox_ctrl',0x499},{'player_bbox_left',0x4ac},{'player_bbox_top',0x4ad},
 {'player_bbox_right',0x4ae},{'player_bbox_bottom',0x4af}}) do fields[#fields+1]=f end
for i=0,5 do
 for _,f in ipairs({{'enemy_flag',0xf},{'enemy_id',0x16},{'enemy_state',0x1e},
  {'enemy_page',0x6e},{'enemy_x',0x87},{'enemy_y',0xcf},{'enemy_y_high',0xb6},
  {'enemy_y_speed',0xa0},{'enemy_y_force',0x434},{'enemy_y_dummy',0x417},
  {'platform_collision',0x3a2},{'enemy_bbox_ctrl',0x49a}}) do
  fields[#fields+1]={f[1]..i,f[2]+i}
 end
 for _,f in ipairs({{'enemy_bbox_left',0x4b0},{'enemy_bbox_top',0x4b1},
  {'enemy_bbox_right',0x4b2},{'enemy_bbox_bottom',0x4b3}}) do
  fields[#fields+1]={f[1]..i,f[2]+4*i}
 end
end
for _,f in ipairs({{'corner_coin',0x67d},{'corner_brick144',0x64e},{'corner_brick160',0x65e},{'corner_brick176',0x66e},{'corner_brick192',0x67e}}) do fields[#fields+1]=f end
local function ram()local b={};for i=0,2047 do b[#b+1]=string.char(r(i)) end;return table.concat(b)end
local function step(n,mask)local row=j.inputs[n] or {0,0,0};if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end;joypad.set(1,mask==nil and row[2] or mask);joypad.set(2,row[3]);emu.frameadvance()end
emu.loadrom(j.rom);for n=1,j.branch_frame do step(n) end
assert(r(0x75f)==3 and r(0x75c)==1 and r(0x74e)==2 and r(0xe)==8 and r(0x1d)==0)
assert(r(0x6d)==1 and r(0x86)==173 and r(0x400)==112 and r(0xce)==176 and r(0x57)==38 and r(0x705)==128 and r(0x33)==2 and r(0x71a)==1 and r(0x71c)==61 and r(0x785)==0 and r(0x67d)==0xc2)
local s=savestate.create();savestate.save(s);local branchram=ram();local counter=emu.framecount()
local snapshot=assert(io.open(j.out..'/branch-ram.hex','w'));snapshot:write(branchram:gsub('.',function(b)return string.format('%02x',b:byte())end)..'\n');snapshot:close()
gui.savescreenshotas(j.out..'/branch.png')
local trace=assert(io.open(j.out..'/trace.csv','w'));trace:write('id,frame');for _,f in ipairs(fields) do trace:write(','..f[1]) end;trace:write('\n')
local results=assert(io.open(j.out..'/results.csv','w'));results:write('id,first_vine,first_attach,first_large_page,max_page,ram_sha_placeholder,ram_hex\n')
local function run(t,restore,log)
 if restore then savestate.load(s);assert(emu.framecount()==counter and ram()==branchram) end
 local changes={};for _,e in ipairs(t.edits) do for n=e.frame,e.frame+e.length-1 do changes[n]=e.mask end end
 local fv,fa,fp=nil,nil,nil;local maxp=0
 for n=j.branch_frame+1,j.end_frame do
  step(n,changes[n]);if not fv and r(0x398)>0 then fv=n end;if not fa and r(0x1d)==3 then fa=n end;if not fp and r(0x6d)>8 then fp=n end;maxp=math.max(maxp,r(0x6d))
  if log then trace:write(t.id..','..n);for _,f in ipairs(fields) do trace:write(','..r(f[2])) end;trace:write('\n') end
 end
 local bytes=ram();if log then results:write(t.id..','..(fv or '')..','..(fa or '')..','..(fp or '')..','..maxp..',,'..bytes:gsub('.',function(b)return string.format('%02x',b:byte())end)..'\n') end
 return bytes
end
local base=run({id='baseline',edits={}},false,true)
for _,t in ipairs(j.trials) do run(t,true,true) end
assert(run({id='repeat',edits={}},true,false)==base,'Baseline restoration failed')
trace:close();results:close();local f=assert(io.open(j.out..'/complete.txt','w'));f:write('ok\n');f:close()
