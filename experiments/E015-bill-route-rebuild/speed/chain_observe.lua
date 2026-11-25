assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')));local out=assert(os.getenv('SMB1_BILL_OUT'));local r=memory.readbyte
local function mx()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function ram()local b={};for a=0,2047 do b[#b+1]=string.char(r(a)) end;return table.concat(b) end
local function step(f,override)local row=job.inputs[f] or {0,0,0};if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end;joypad.set(1,override==nil and row[2] or override);joypad.set(2,row[3]);emu.frameadvance() end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local initial_ram=ram();local initial_count=emu.framecount()
local sf=assert(io.open(out..'/summary.csv','w'));local cf=assert(io.open(out..'/checkpoints.csv','w'))
sf:write('trial_id,demote2,demote3,demote4,first_ground_frame,ground_x,ground_y,ground_speed,death_frame,below_playfield_frame,lose_life_frame,end_x,end_y,end_y_high,end_engine,end_speed\n')
cf:write('trial_id,frame,x,y,y_high,state,speed,engine,slot2_id,slot2_state,slot3_id,slot3_state,slot4_id,slot4_state,cannon3_timer\n')
local ck={};for _,f in ipairs({12037,12038,12039,12059,12073,12087,12089,12097,12099,12100,12101,12102,12105,12110,12120,12130,12140,12150}) do ck[f]=true end
local function evaluate(t,write)
 savestate.load(state);assert(ram()==initial_ram and emu.framecount()==initial_count)
 local overrides={};for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do overrides[f]=e.mask end end
 local demote={};local prev={};for i=0,5 do prev[i]=r(0x16+i) end
 local ground,gx,gy,gs,death,below,loss;local checks={}
 for f=job.branch_frame+1,job.end_frame do
  step(f,overrides[f])
  for i=2,4 do if not demote[i] and prev[i]==14 and r(0x16+i)==0 and r(0x0f+i)~=0 then demote[i]=f end end
  for i=0,5 do prev[i]=r(0x16+i) end
  if not ground and f>=12080 and mx()>=2760 and r(0x1d)==0 and r(0xe)==8 and r(0x75f)==7 and r(0x75c)==1 and r(0xb5)==1 then ground,gx,gy,gs=f,mx(),r(0xce),r(0x57) end
  if not death and r(0xe)==11 then death=f end
  if not below and r(0x75f)==7 and r(0x75c)==1 and r(0x770)==1 and r(0xb5)>1 then below=f end
  if not loss and r(0x770)==1 and r(0xe)==6 then loss=f end
  if ck[f] then local line=table.concat({t.id,f,mx(),r(0xce),r(0xb5),r(0x1d),r(0x57),r(0xe),r(0x18),r(0x20),r(0x19),r(0x21),r(0x1a),r(0x22),r(0x480)},',');checks[#checks+1]=line;if write then cf:write(line..'\n') end end
 end
 local s=table.concat({t.id,demote[2] or '',demote[3] or '',demote[4] or '',ground or '',gx or '',gy or '',gs or '',death or '',below or '',loss or '',mx(),r(0xce),r(0xb5),r(0xe),r(0x57)},',');if write then sf:write(s..'\n') end;return s,ram(),table.concat(checks,'\n')
end
local base={id='baseline',edits={}};local a,b,c=evaluate(base,true);for _,t in ipairs(job.trials) do evaluate(t,true) end;local d,e,f=evaluate(base,false);assert(a==d and b==e and c==f,'Baseline replay diverged');sf:close();cf:close();local done=assert(io.open(out..'/complete.txt','w'));done:write('ok\n');done:close()
