-- E042 bounded interior search. Controller inputs and full savestate restores only.
assert(emu and emu.nesl)
local j=dofile(assert(os.getenv('SMB1_E042_INTERIOR_JOB')))
local r=memory.readbyte
local function ram()local t={};for a=0,2047 do t[#t+1]=string.char(r(a))end;return table.concat(t)end
local function hex(s)local t={};for i=1,#s do t[#t+1]=string.format('%02x',s:byte(i))end;return table.concat(t)end
local function signed(v)return v>=128 and v-256 or v end
local function snapshot()local s=savestate.create();savestate.save(s);return s end
local function step(f,mask)
 local row=assert(j.inputs[f]);if row[1]==1 then emu.softreset()elseif row[1]==2 then emu.poweron()end
 -- Queued input is outside savestates: always set both ports.
 joypad.set(1,mask==nil and row[2]or mask);joypad.set(2,row[3]);emu.frameadvance()
end
local function active()
 return r(0x75f)==3 and r(0x75c)==1 and r(0x770)==1 and r(0x772)==3
  and r(0xe)==8 and r(0x74e)==2 and r(0xb5)==1
end
local function source_entry()
 return r(0x75f)==3 and r(0x75c)==1 and r(0x770)==1 and r(0x772)==3
  and r(0xe)==3 and r(0x74e)==2
end
local function node(path,bytes,f)
 local n={path=path,ram=bytes or ram(),state=snapshot(),counter=emu.framecount(),frame=f,
  x=r(0x6d)*256+r(0x86)+r(0x400)/256,vx=signed(r(0x57)),cached=r(0x700),
  y=r(0xce),yspeed=signed(r(0x9f)),motion=r(0x1d),engine=r(0xe),area_type=r(0x74e),yhigh=r(0xb5),force=r(0x705),sub=r(0x400),
  yfraction=r(0x433),ydummy=r(0x416),facing=r(0x33),moving=r(0x45),
  collision=r(0x490),side_timer=r(0x785),scroll=r(0x6ff),
  camera=r(0x71a)*256+r(0x71c),pointer=r(0x750),entrance=r(0x751),
  plant0_y=r(0xcf),plant0_timer=r(0x78a),plant1_y=r(0xd0),plant1_timer=r(0x78b)}
 n.sep=n.x-n.camera;n.integer_sep=math.floor(n.x)-n.camera
 n.region=1;for _,boundary in ipairs(j.region_boundaries)do if n.x>=boundary then n.region=n.region+1 end end
 local motion=n.motion==0 and(n.cached<25 and 1 or 2)or(n.yspeed<0 and 3 or 4)
 n.phase=(n.region-1)*4+motion
 n.score=n.x+3*n.vx/16-2*math.max(j.separation_goal-n.integer_sep,0)
  -0.5*math.max(n.y-j.height_targets[n.region],0)
 n.acceleration_score=n.x+20*n.vx/16-0.5*math.max(n.y-j.height_targets[n.region],0)
 n.offset_rank=math.min(n.integer_sep,j.offset_rank_cap)
 local ref=assert(j.reference[f]);n.dx=n.x-ref.x
 n.events={exit=n.x>=1184 and n.integer_sep>=132,
  block=n.motion==0 and n.y==112 and n.x>=1204 and n.x<1245,
  tall=n.motion==0 and n.y==64 and n.x>=1236 and n.x<1277,
  upper=n.motion==0 and n.y==112 and n.x>=1268 and n.x<1309,
  position_with_offset=n.integer_sep>=132 and n.x>ref.x}
 n.strong=n.x>=j.strong_x7141 and n.vx==40 and n.integer_sep>=132 and n.pointer==47 and n.entrance==0
 return n
end
local function progress(a,b)
 if a.score~=b.score then return a.score>b.score end
 if a.cached~=b.cached then return a.cached>b.cached end
 return a.path<b.path
end
local function offset(a,b)
 if a.offset_rank~=b.offset_rank then return a.offset_rank>b.offset_rank end
 return progress(a,b)
end
local function acceleration(a,b)
 if a.acceleration_score~=b.acceleration_score then return a.acceleration_score>b.acceleration_score end
 if a.cached~=b.cached then return a.cached>b.cached end
 return a.path<b.path
end
local function final_order(a,b)
 if a.strong~=b.strong then return a.strong end
 if a.events.position_with_offset~=b.events.position_with_offset then return a.events.position_with_offset end
 return progress(a,b)
end
local fields='frame,x,signed_speed,cached_speed,y,yspeed,state,engine,area_type,yhigh,camera,separation,integer_separation,score,acceleration_score,phase,region,force,xsub,y_fraction,y_dummy,facing,moving,collision,side_timer,scroll,pointer,entrance,plant0_y,plant0_timer,plant1_y,plant1_timer,e017_x_delta,strong,masks_hex'
local function values(n)
 return table.concat({n.frame,n.x,n.vx,n.cached,n.y,n.yspeed,n.motion,n.engine,n.area_type,n.yhigh,n.camera,n.sep,n.integer_sep,n.score,n.acceleration_score,n.phase,n.region,
 n.force,n.sub,n.yfraction,n.ydummy,n.facing,n.moving,n.collision,n.side_timer,n.scroll,n.pointer,n.entrance,
 n.plant0_y,n.plant0_timer,n.plant1_y,n.plant1_timer,n.dx,n.strong and 1 or 0,hex(n.path)},',')
end
local function open(name,header)local f=assert(io.open(j.out..'/'..name,'w'));f:write(header,'\n');return f end
emu.loadrom(j.rom);for f=1,j.branch do step(f)end
assert(active(),'Unexpected branch room')
assert(hex(ram())==j.prior_ram[j.branch],'Actual pilot branch RAM differs')
local initial=node('',nil,j.branch)
local baseline={};local path=''
local controls=open('controls.csv','kind,'..fields..',ram_hex')
controls:write('branch,',values(initial),',',hex(initial.ram),'\n')
for f=j.branch+1,j.last do
 step(f);path=path..string.char(j.inputs[f][2]);local bytes=ram()
 assert(active(),'Protected parent left active room inside window')
 if j.prior_ram[f]then assert(hex(bytes)==j.prior_ram[f],'Prior full RAM differs')end
 for name,address in pairs(j.watches)do assert(r(address)==j.parent_watches[f][name],'Prior watch differs: '..f..':'..name)end
 local n=node(path,bytes,f);baseline[f]=n
 controls:write('parent,',values(n),',',hex(bytes),'\n')
end
controls:close()
local layers=open('layers.csv','frame,expanded,generated_unique_active,retained,protected_paths,events,best_score,best_x,best_integer_separation,parent_score,phase_counts')
local events=open('events.csv','event_id,reasons,'..fields)
local layerbest=open('layer-best.csv',fields)
local nodes,expanded,event_count={initial},0,0
for f=j.branch+1,j.last do
 local candidates,seen,by_path={},{},{}
 for _,parent in ipairs(nodes)do
  for index,mask in ipairs(j.actions)do
   savestate.load(parent.state);assert(emu.framecount()==parent.counter)
   if index==1 then assert(ram()==parent.ram,'Parent restore RAM differs')end
   step(f,mask);assert(emu.framecount()==baseline[f].counter,'Advanced child counter differs')
   expanded=expanded+1;assert(expanded<=j.maximum_expansions)
   local bytes=ram()
   if not seen[bytes]then
    seen[bytes]=true
    local is_active,is_entry=active(),source_entry()
    if is_active or is_entry then
     local n=node(parent.path..string.char(mask),bytes,f)
     local reasons={}
     if is_entry then reasons[1]='source_pipe_entry'
     else
      candidates[#candidates+1]=n;by_path[n.path]=n
      for _,key in ipairs({'exit','block','tall','upper','position_with_offset'})do
       if n.events[key]and not parent.events[key]then reasons[#reasons+1]=key end
      end
     end
     if #reasons>0 then
      event_count=event_count+1;events:write(event_count,',',table.concat(reasons,'+'),',',values(n),'\n')
     end
    end
   end
  end
 end
 local protected=by_path[baseline[f].path]or baseline[f]
 assert(protected.ram==baseline[f].ram and protected.counter==baseline[f].counter)
 table.sort(candidates,progress)
 nodes={};local selected,selected_ram,counts={},{},{}
 local function add(n)
  if #nodes>=j.width or selected[n.path]or selected_ram[n.ram]then return false end
  nodes[#nodes+1]=n;selected[n.path]=true;selected_ram[n.ram]=true
  counts[n.phase]=(counts[n.phase]or 0)+1;return true
 end
 assert(add(protected))
 -- Protect acceleration separately from the offset-weighted global score.
 -- The protected node counts in this first four-slot part of its phase quota.
 local by_acceleration={};for i,n in ipairs(candidates)do by_acceleration[i]=n end;table.sort(by_acceleration,acceleration)
 for phase=1,j.phases do
  for _,n in ipairs(by_acceleration)do
   if (counts[phase]or 0)>=j.phase_progress then break end
   if n.phase==phase then add(n)end
  end
 end
 local by_offset={};for i,n in ipairs(candidates)do by_offset[i]=n end;table.sort(by_offset,offset)
 for phase=1,j.phases do
  for _,n in ipairs(by_offset)do
   if (counts[phase]or 0)>=j.phase_quota then break end
   if n.phase==phase then add(n)end
  end
 end
 for _,n in ipairs(candidates)do add(n)end
 assert(#nodes<=j.width and selected[baseline[f].path])
 local best=candidates[1]or protected;local maxx,maxsep=-math.huge,-math.huge
 for _,n in ipairs(candidates)do maxx=math.max(maxx,n.x);maxsep=math.max(maxsep,n.integer_sep)end
 if #candidates==0 then maxx=protected.x;maxsep=protected.integer_sep end
 local phases={};for phase=1,j.phases do phases[#phases+1]=counts[phase]or 0 end
 layers:write(table.concat({f,expanded,#candidates,#nodes,1,event_count,best.score,maxx,maxsep,baseline[f].score,table.concat(phases,':')},','),'\n')
 layerbest:write(values(best),'\n');layers:flush();events:flush();layerbest:flush()
 candidates=nil;seen=nil;by_path=nil;by_offset=nil;by_acceleration=nil;collectgarbage('collect')
end
table.sort(nodes,final_order)
local finals=open('finals.csv','final_id,selected,'..fields..',ram_hex')
for rank,n in ipairs(nodes)do finals:write(rank,',',rank<=j.keep_final and 1 or 0,',',values(n),',',hex(n.ram),'\n')end
finals:close();layers:close();events:close();layerbest:close()
savestate.load(initial.state);assert(ram()==initial.ram and emu.framecount()==initial.counter)
for f=j.branch+1,j.last do
 step(f);assert(ram()==baseline[f].ram and emu.framecount()==baseline[f].counter,'Protected parent repeat differs')
end
local done=assert(io.open(j.out..'/complete.txt','w'))
done:write(expanded,'\n',event_count,'\n',#nodes,'\n',math.min(j.keep_final,#nodes),'\n',j.last-j.branch,'\n');done:close()
print('E042 interior complete',expanded,'branches',event_count,'archived events',math.min(j.keep_final,#nodes),'final exports')
