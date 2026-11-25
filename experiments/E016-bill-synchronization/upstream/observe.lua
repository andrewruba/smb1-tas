-- Read-only history observations; controller inputs are from the unchanged harness job.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')));local out=assert(os.getenv('SMB1_HISTORY_OUT'));local r=memory.readbyte
local function mx()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function ex(i)return r(0x6e+i)*256+r(0x87+i) end
local function ram()local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b) end
local function step(f,o)local t=job.inputs[f] or {0,0,0};if t[1]==1 then emu.softreset() elseif t[1]==2 then emu.poweron() end;joypad.set(1,o==nil and t[2] or o);joypad.set(2,t[3]);emu.frameadvance() end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local init_ram,init_count=ram(),emu.framecount()
local sf=assert(io.open(out..'/summary.csv','w'));local ef=assert(io.open(out..'/events.csv','w'));local cf=assert(io.open(out..'/checkpoints.csv','w'))
sf:write('trial_id,death_frame,below_frame,koopa0_demote,koopa1_demote,first_bill_stomp,first_bill_clear,next1680_spawn,first_ground_after11559,ground_x,ground_y,end_x,end_y,end_y_page,end_state,end_engine,end_speed,cannon0,cannon1,cannon2,cannon3,cannon4,cannon5\n')
ef:write('trial_id,frame,mario_x,mario_y,mario_state,mario_speed,slot,flag,id,state,direction,x,y,cannon1,cannon3\n')
cf:write('trial_id,frame,mario_x,mario_y,mario_state,mario_speed,engine,cannon0,cannon1,cannon2,cannon3,cannon4,cannon5,slot0_flag,slot0_id,slot0_state,slot1_flag,slot1_id,slot1_state,slot2_flag,slot2_id,slot2_state\n')
local ck={};for _,f in ipairs({11541,11553,11559,11574,11580,11585,11599,11601,11602,11611,11633,11638,11647,11680,11683,11690,11743,11816,11820,11950,12030,12053,12098,12105,12131,12148,12223,12225,12280}) do ck[f]=true end
local function evaluate(t,write)
 savestate.load(state);assert(ram()==init_ram and emu.framecount()==init_count)
 local edits={};for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do edits[f]=e.mask end end
 local previous={};for i=0,5 do previous[i]={r(0xf+i),r(0x16+i),r(0x1e+i),r(0x46+i)} end
 local death,below,k0,k1,stomp,clear,spawn,ground,gx,gy;local events,checks={},{}
 for f=job.branch_frame+1,job.end_frame do
  step(f,edits[f])
  if not death and r(0xe)==11 then death=f end
  if not below and r(0x75f)==7 and r(0x75c)==1 and r(0xb5)>1 then below=f end
  if not ground and f>11559 and r(0xe)==8 and r(0x1d)==0 and r(0xb5)==1 then ground,gx,gy=f,mx(),r(0xce) end
  if not k0 and previous[0][2]==14 and r(0x16)==0 and r(0xf)~=0 then k0=f end
  if not k1 and previous[1][2]==14 and r(0x17)==0 and r(0x10)~=0 then k1=f end
  if not stomp and r(0x11)~=0 and r(0x18)==51 and ex(2)<1510 and r(0x20)>=32 then stomp=f end
  if not clear and previous[2][2]==51 and (r(0x11)==0 or r(0x18)~=51) then clear=f end
  for i=0,5 do
   if not spawn and r(0xf+i)~=0 and r(0x16+i)==51 and r(0x1e+i)==0 and ex(i)==1680 then spawn=f end
   local now={r(0xf+i),r(0x16+i),r(0x1e+i),r(0x46+i)};local p=previous[i]
   if now[1]~=p[1] or now[2]~=p[2] or now[3]~=p[3] or now[4]~=p[4] then
    local s=table.concat({t.id,f,mx(),r(0xce),r(0x1d),r(0x57),i,now[1],now[2],now[3],now[4],ex(i),r(0xcf+i),r(0x47e),r(0x480)},',');events[#events+1]=s;if write then ef:write(s..'\n') end
   end
   previous[i]=now
  end
  if ck[f] then
   local v={t.id,f,mx(),r(0xce),r(0x1d),r(0x57),r(0xe)};for i=0,5 do v[#v+1]=r(0x47d+i) end;for i=0,2 do v[#v+1]=r(0xf+i);v[#v+1]=r(0x16+i);v[#v+1]=r(0x1e+i) end
   local s=table.concat(v,',');checks[#checks+1]=s;if write then cf:write(s..'\n') end
  end
 end
 local v={t.id,death or '',below or '',k0 or '',k1 or '',stomp or '',clear or '',spawn or '',ground or '',gx or '',gy or '',mx(),r(0xce),r(0xb5),r(0x1d),r(0xe),r(0x57)};for i=0,5 do v[#v+1]=r(0x47d+i) end
 local s=table.concat(v,',');if write then sf:write(s..'\n') end;return s,ram(),table.concat(events,'\n'),table.concat(checks,'\n')
end
local base={id='baseline',edits={}};local a,b,c,d=evaluate(base,true);for _,t in ipairs(job.trials) do evaluate(t,true) end;local e,f,g,h=evaluate(base,false);assert(a==e and b==f and c==g and d==h,'Restoration mismatch')
sf:close();ef:close();cf:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close()
