-- Read-only observations of exactly the already-defined harness inputs.
assert(emu and emu.nesl)
local job=dofile(assert(os.getenv('SMB1_HARNESS_JOB')));local out=assert(os.getenv('SMB1_EFFECT_OUT'));local r=memory.readbyte
local function ram()local t={};for i=0,2047 do t[#t+1]=string.char(r(i)) end;return table.concat(t) end
local function step(f,o)local v=job.inputs[f] or {0,0,0};if v[1]==1 then emu.softreset() elseif v[1]==2 then emu.poweron() end;joypad.set(1,o==nil and v[2] or o);joypad.set(2,v[3]);emu.frameadvance() end
local function mx()return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function ex(i)return r(0x6e+i)*256+r(0x87+i) end
emu.loadrom(job.rom);for f=1,job.branch_frame do step(f) end
local state=savestate.create();savestate.save(state);local initial,count=ram(),emu.framecount()
local sf=assert(io.open(out..'/effects.csv','w'));local cf=assert(io.open(out..'/checkpoints.csv','w'))
sf:write('trial_id,paused_frames,first_lower_spawn,first_lower_right,right_game_frame,right_slot,first_lower_left,first_upper_right,death_frame,end_x,end_y,end_engine\n')
cf:write('trial_id,frame,game_frame,paused,frame_counter,interval,game_timer,game_timer_divider,mario_x,mario_y,state,engine,rng0,rng1,rng2,rng3,rng4,rng5,rng6,cannon0,cannon1,cannon2,cannon3,cannon4,cannon5\n')
local function evaluate(t,write)
 savestate.load(state);assert(initial==ram() and count==emu.framecount())
 local overrides={};for _,e in ipairs(t.edits) do for f=e.frame,e.frame+e.length-1 do overrides[f]=e.mask end end
 local p,d=t.id:match('p(%d+)%-d(%d+)');p=tonumber(p);d=tonumber(d)
 local paused=0;local spawn,right,left,upper,death,slot;local checks={}
 for f=job.branch_frame+1,job.end_frame do
  step(f,overrides[f]);if r(0x776)%2==1 then paused=paused+1 end
  if not death and r(0xe)==11 then death=f end
  for i=0,2 do
   if r(0xf+i)~=0 and r(0x16+i)==51 then
    local y,s,dir=r(0xcf+i),r(0x1e+i),r(0x46+i)
    if not spawn and y==184 and s==0 and ex(i)==3056 then spawn=f end
    if not right and y==184 and s==1 and dir==1 and ex(i)>=3056 then right=f;slot=i end
    if not left and y==184 and s==1 and dir==2 then left=f end
    if not upper and y==152 and s==1 and dir==1 then upper=f end
   end
  end
  local gf=f-paused
  if (p and (f==p-1 or f==p or f==p+d-1 or f==p+d)) or (gf==12225 and r(0x776)%2==0) then
   local v={t.id,f,gf,r(0x776),r(9),r(0x77f),100*r(0x7f8)+10*r(0x7f9)+r(0x7fa),r(0x787),mx(),r(0xce),r(0x1d),r(0xe)}
   for i=0,6 do v[#v+1]=r(0x7a7+i) end;for i=0,5 do v[#v+1]=r(0x47d+i) end
   local line=table.concat(v,',');checks[#checks+1]=line;if write then cf:write(line..'\n') end
  end
 end
 local line=table.concat({t.id,paused,spawn or '',right or '',right and right-paused or '',slot or '',left or '',upper or '',death or '',mx(),r(0xce),r(0xe)},',')
 if write then sf:write(line..'\n') end;return line,ram(),table.concat(checks,'\n')
end
local base={id='baseline',edits={}};local a,b,c=evaluate(base,true);for _,t in ipairs(job.trials) do evaluate(t,true) end;local d,e,f=evaluate(base,false);assert(a==d and b==e and c==f,'Restoration mismatch')
sf:close();cf:close();print('E019 pause observer restoration passed')
