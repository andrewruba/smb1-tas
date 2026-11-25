assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')))
local out=assert(os.getenv('SMB1_BILL_OUT'));local r=memory.readbyte
local function mx()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function ram()local t={};for a=0,2047 do t[#t+1]=string.char(r(a))end;return table.concat(t)end
local function step(f,v)local row=job.inputs[f] or{0,0,0};if row[1]==1 then emu.softreset()elseif row[1]==2 then emu.poweron()end;joypad.set(1,v==nil and row[2]or v);joypad.set(2,row[3]);emu.frameadvance()end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f)end
local state=savestate.create();savestate.save(state);local initial=ram();local count=emu.framecount()
local sf=assert(io.open(out..'/summary.csv','w'));local cf=assert(io.open(out..'/checkpoints.csv','w'))
sf:write('trial_id,goomba0_stomp,goomba0_gravity,goomba1_stomp,goomba1_gravity,death_frame,end_x,end_y,end_y_high,end_speed,end_state,end_engine\n')
cf:write('trial_id,frame,x,y,y_high,state,engine,speed,gravity,fall_gravity,stomp_timer,slot0_flag,slot0_id,slot0_state,slot1_flag,slot1_id,slot1_state\n')
local selected={};for _,f in ipairs({12100,12101,12102,12103,12104,12105,12106,12107,12108,12130,12140,12145,12147,12150,12155,12160,12170,12180,12199,12223,12240,12280})do selected[f]=true end
local function evaluate(t,write)
 savestate.load(state);assert(initial==ram()and count==emu.framecount());local edits={};for _,e in ipairs(t.edits)do for f=e.frame,e.frame+e.length-1 do edits[f]=e.mask end end
 local stomp,grav={},{};local death;local checkrows={}
 for f=job.branch_frame+1,job.end_frame do
  step(f,edits[f]);if not death and r(0xe)==11 and r(0x770)==1 then death=f end
  for i=0,1 do if not stomp[i]and r(0xf+i)~=0 and r(0x16+i)==6 and r(0x1e+i)==4 then stomp[i]=f;grav[i]=r(0x70a)end end
  if selected[f]then local row=table.concat({t.id,f,mx(),r(0xce),r(0xb5),r(0x1d),r(0xe),r(0x57),r(0x709),r(0x70a),r(0x791),r(0xf),r(0x16),r(0x1e),r(0x10),r(0x17),r(0x1f)},',');checkrows[#checkrows+1]=row;if write then cf:write(row..'\n')end end
 end
 local row=table.concat({t.id,stomp[0]or'',grav[0]or'',stomp[1]or'',grav[1]or'',death or'',mx(),r(0xce),r(0xb5),r(0x57),r(0x1d),r(0xe)},',');if write then sf:write(row..'\n')end;return row,ram(),table.concat(checkrows,'\n')
end
local control={id='baseline',edits={}};local a,b,c=evaluate(control,true);for _,t in ipairs(job.trials)do evaluate(t,true)end;local d,e,f=evaluate(control,false);assert(a==d and b==e and c==f);sf:close();cf:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close()
