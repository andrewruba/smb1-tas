local out=assert(os.getenv('SMB1_BILL_VERIFY_OUT'));local first=tonumber(os.getenv('SMB1_BILL_VERIFY_START'));local last=tonumber(os.getenv('SMB1_BILL_VERIFY_END'))
assert(rom.gethash('md5'):lower()=='8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true);emu.speedmode('maximum');local r=memory.readbyte
local fields={{'world',0x75f},{'level',0x75c},{'mode',0x770},{'task',0x772},{'engine',0xe},{'area_type',0x74e},{'area_pointer',0x750},{'entrance_page',0x751},{'x_page',0x6d},{'x',0x86},{'x_sub',0x400},{'x_speed',0x57},{'y',0xce},{'y_high',0xb5},{'state',0x1d},{'camera_page',0x71a},{'camera_x',0x71c},{'timer_control',0x747},{'hard_mode',0x6cc}}
for i=0,5 do
 for _,s in ipairs({{'flag',0xf},{'id',0x16},{'state',0x1e},{'page',0x6e},{'x',0x87},{'y',0xcf},{'dir',0x46},{'fraction',0x401},{'cannon_page',0x46b},{'cannon_x',0x471},{'cannon_y',0x477},{'cannon_timer',0x47d},{'rng',0x7a7}}) do fields[#fields+1]={s[1]..i,s[2]+i} end
end
for _,w in ipairs({{'game_timer_hundreds',0x7f8},{'game_timer_tens',0x7f9},{'game_timer_ones',0x7fa},{'game_timer_control',0x787},{'fireworks',0x6d7}}) do fields[#fields+1]=w end
local f=assert(io.open(out..'/trace.csv','w'));f:write('frame');for _,w in ipairs(fields) do f:write(','..w[1]) end;f:write('\n')
local captured=false;local captured_fireworks=false
emu.registerafter(function()
 local frame=emu.framecount()
 if frame>=first and (frame==12475 or frame==12525 or (not captured_fireworks and r(0x6d7)>0 and r(0x6d7)<7)) then gui.savescreenshotas(out..'/timer-'..frame..'.png');if r(0x6d7)>0 and r(0x6d7)<7 then captured_fireworks=true end end
 if frame>=first then f:write(frame);for _,w in ipairs(fields) do f:write(','..r(w[2])) end;f:write('\n') end
 if not captured and frame>=first then
  for i=0,2 do
   if r(0xf+i)~=0 and r(0x16+i)==51 and r(0x1e+i)==1 and r(0xcf+i)==184 and r(0x6e+i)==11 and r(0x87+i)>=238 and r(0x87+i)<=242 then
    gui.savescreenshotas(out..'/first-lower-bill.png');captured=true;break
   end
  end
 end
end)
local neutral={A=false,B=false,start=false,select=false,up=false,down=false,left=false,right=false}
while emu.framecount()<last do
 if not movie.playing() then joypad.set(1,neutral);joypad.set(2,neutral) end
 emu.frameadvance()
end
emu.registerafter(nil);f:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close();emu.exit()
