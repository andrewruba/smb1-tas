-- E039 contact-aware bounded controller search. No RAM, ROM or register writes.
assert(emu and emu.nesl)
local j=dofile(assert(os.getenv('SMB1_E039_JOB')))
local r=memory.readbyte
local function ram()
 local t={};for a=0,2047 do t[#t+1]=string.char(r(a))end;return table.concat(t)
end
local function hex(s)
 local t={};for i=1,#s do t[#t+1]=string.format('%02x',s:byte(i))end;return table.concat(t)
end
local function signed(v)return v>=128 and v-256 or v end
local function snapshot()local s=savestate.create();savestate.save(s);return s end
local function step(f,mask)
 local row=assert(j.inputs[f]);if row[1]==1 then emu.softreset()elseif row[1]==2 then emu.poweron()end
 joypad.set(1,mask==nil and row[2]or mask);joypad.set(2,row[3]);emu.frameadvance()
end
local function distance(x)
 return math.max(j.goal_x_min-x,0,x-(j.goal_x_max_exclusive-1/256))
end
local function room_ready()
 for _,condition in ipairs(j.room_predicate)do if r(condition[1])~=condition[2]then return false end end
 return true
end
local function active()
 return r(0x75f)==7 and r(0x75c)==3 and r(0x770)==1 and r(0x772)==3
  and r(0xe)==8 and r(0x74e)==3 and r(0xb5)==1 and not room_ready()
end
local function node(path,bytes,frame)
 local n={path=path,ram=bytes or ram(),state=snapshot(),counter=emu.framecount(),frame=frame,
  x=r(0x6d)*256+r(0x86)+r(0x400)/256,vx=signed(r(0x57)),y=r(0xce),yhigh=r(0xb5),
  yspeed=signed(r(0x9f)),motion=r(0x1d),engine=r(0xe),force=r(0x705),sub=r(0x400),
  yfraction=r(0x433),ydummy=r(0x416),cached=r(0x700),facing=r(0x33),moving=r(0x45),
  collision=r(0x490),side_timer=r(0x785),pointer=r(0x750),entrance=r(0x751),
  camera=r(0x71a)*256+r(0x71c)}
 n.loaded=n.pointer==2 and n.entrance==0
 if n.loaded then
  n.dx=distance(n.x)
  n.score=j.loaded_bonus-n.dx-distance(n.x+3*n.vx/16)/2-math.abs(n.y-j.goal_y)/2
  if n.x<j.near_wall_x then n.phase=8
  elseif n.motion==0 then n.phase=5
  elseif n.yspeed<0 then n.phase=6 else n.phase=7 end
 else
  n.dx=math.max(j.load_camera_goal-n.camera,0)
  local estimated_stop=n.x+math.max(n.vx,0)^2/57
  local approach_y=n.x<j.near_wall_x and j.goal_y or 128
  n.score=-n.dx-math.max(estimated_stop-j.turn_x_goal,0)/2-math.abs(n.y-approach_y)/4
  if n.motion==0 then n.phase=n.cached>=25 and 1 or 2
  elseif n.yspeed<0 then n.phase=3 else n.phase=4 end
 end
 local fields={}
 for _,address in ipairs(j.bucket_addresses)do fields[#fields+1]=r(address)end
 fields[#fields+1]=n.x-n.camera
 n.bucket=table.concat(fields,':')
 return n
end
local function order(a,b)
 if a.score~=b.score then return a.score>b.score end
 if a.loaded~=b.loaded then return a.loaded end
 if a.dx~=b.dx then return a.dx<b.dx end
 if a.cached~=b.cached then return a.cached>b.cached end
 return a.path<b.path
end
local function entry_order(a,b)
 local ac=a.pointer==2 and a.entrance==0
 local bc=b.pointer==2 and b.entrance==0
 if ac~=bc then return ac end
 if a.frame~=b.frame then return a.frame<b.frame end
 if math.abs(a.x-a.camera)~=math.abs(b.x-b.camera)then return math.abs(a.x-a.camera)<math.abs(b.x-b.camera)end
 return a.path<b.path
end
local function open(name,header)local f=assert(io.open(j.out..'/'..name,'w'));f:write(header,'\n');return f end
local fields='frame,x,signed_speed,score,phase,loaded,y,yhigh,yspeed,state,engine,force,xsub,y_fraction,y_dummy,cached_speed,facing,moving,collision,side_timer,pointer,entrance,camera,masks_hex'
local function values(n)
 return table.concat({n.frame,n.x,n.vx,n.score,n.phase,n.loaded and 1 or 0,n.y,n.yhigh,n.yspeed,n.motion,n.engine,
  n.force,n.sub,n.yfraction,n.ydummy,n.cached,n.facing,n.moving,n.collision,n.side_timer,
  n.pointer,n.entrance,n.camera,hex(n.path)},',')
end
emu.loadrom(j.rom);for f=1,j.branch do step(f)end
assert(active(),'Unexpected branch state')
local initial=node('',nil,j.branch)
local anchors,baseline={},nil
local controls=open('controls.csv','anchor_id,first_entry,room_ready,terminal_ram_hex')
for _,definition in ipairs(j.anchors)do
 savestate.load(initial.state);assert(ram()==initial.ram and emu.framecount()==initial.counter)
 local a={id=definition.id,masks=definition.masks,frames={},path='',entry=nil,ready=nil}
 for f=j.branch+1,j.transition_end do
  step(f,a.masks[f]);a.path=a.path..string.char(a.masks[f])
  local bytes=ram()
  local record={ram=bytes,counter=emu.framecount()}
  if f<=j.last then record.node=node(a.path,bytes,f);record.active=active()and not a.entry end
  a.frames[f]=record
  if not a.entry and r(0xe)==3 then a.entry=f end
  if not a.ready and room_ready()then a.ready=f end
 end
 controls:write(a.id,',',a.entry or'',',',a.ready or'',',',hex(ram()),'\n')
 anchors[#anchors+1]=a;if a.id=='r000' then baseline=a end
end
assert(baseline and baseline.entry==16549 and baseline.ready==j.baseline_room_ready)
controls:close()
local layers=open('layers.csv','frame,expanded,generated_active,retained,best_goal_score,baseline_goal_score,protected_paths,entry_count')
local paths=open('paths.csv','kind,rank,'..fields)
local useful=open('useful.csv','reason,'..fields)
local entries=open('entries.csv','entry_id,'..fields..',ram_hex')
local all_entry_best,group_best={},{}
local entry_count=0
local function retain_entry(n)
 entry_count=entry_count+1;n.entry_id=entry_count
 entries:write(n.entry_id,',',values(n),',',hex(n.ram),'\n')
 all_entry_best[#all_entry_best+1]=n;table.sort(all_entry_best,entry_order)
 while #all_entry_best>j.continuation_limit do table.remove(all_entry_best)end
 local key=table.concat({n.frame,n.pointer,n.entrance},':')
 local old=group_best[key]
 if not old or entry_order(n,old)then group_best[key]=n end
 local groups={};for k,v in pairs(group_best)do groups[#groups+1]={key=k,node=v}end
 table.sort(groups,function(a,b)return entry_order(a.node,b.node)end)
 for i=j.continuation_limit+1,#groups do group_best[groups[i].key]=nil end
end
local nodes,expanded={initial},0
for f=j.branch+1,j.last do
 local candidates,seen,by_path={},{},{}
 for _,parent in ipairs(nodes)do
  for index,mask in ipairs(j.actions)do
   savestate.load(parent.state);assert(emu.framecount()==parent.counter)
   if index==1 then assert(ram()==parent.ram,'Parent restore mismatch')end
   step(f,mask);expanded=expanded+1;assert(expanded<=j.maximum_expansions)
   local bytes=ram()
   if not seen[bytes]then
    seen[bytes]=true
    local is_active=active()
    local is_entry=r(0x75f)==7 and r(0x75c)==3 and r(0x770)==1 and r(0x772)==3 and r(0xe)==3 and r(0x74e)==3
    if is_active or is_entry then
     local n=node(parent.path..string.char(mask),bytes,f)
     if is_entry then retain_entry(n)
     else
      candidates[#candidates+1]=n;by_path[n.path]=n
      local b=baseline.frames[f].node
      local reason=n.loaded and not b.loaded and'early_destination'
       or n.loaded and n.motion==0 and n.vx<=0 and'return_ground'
       or n.x>=3392 and n.x<3424 and n.y<=87 and'pipe_clearance'
       or n.loaded and n.x>=j.goal_x_min and n.x<j.goal_x_max_exclusive and'alignment'
       or n.loaded and b.loaded and n.x<b.x and'leftward_position_lead'
      if reason then useful:write(reason,',',values(n),'\n')end
     end
    end
   end
  end
 end
 local protected,protected_paths={},{}
 for _,a in ipairs(anchors)do
  local record=a.frames[f]
  if record.active and not protected_paths[record.node.path]then
   local n=by_path[record.node.path]or record.node
   assert(n.ram==record.ram and n.counter==record.counter)
   protected[#protected+1]=n;protected_paths[n.path]=true
  end
 end
 table.sort(candidates,order)
 nodes={};local selected,buckets,counts={},{},{}
 local function add(n,force)
  if #nodes>=j.width or selected[n.path]or(not force and buckets[n.bucket])then return false end
  nodes[#nodes+1]=n;selected[n.path]=true;buckets[n.bucket]=true
  counts[n.phase]=(counts[n.phase]or 0)+1;return true
 end
 for _,n in ipairs(protected)do assert(add(n,true))end
 for phase=1,8 do
  for _,n in ipairs(candidates)do
   if (counts[phase]or 0)>=j.phase_quota then break end
   if n.phase==phase then add(n,false)end
  end
 end
 for _,n in ipairs(candidates)do add(n,false)end
 assert(#nodes<=j.width)
 for _,n in ipairs(protected)do assert(selected[n.path])end
 if #candidates>0 then paths:write('layer_goal,1,',values(candidates[1]),'\n')end
 layers:write(table.concat({f,expanded,#candidates,#nodes,#candidates>0 and candidates[1].score or'',baseline.frames[f].node.score,#protected,entry_count},','),'\n')
 layers:flush();paths:flush();useful:flush();entries:flush()
 candidates=nil;seen=nil;by_path=nil;collectgarbage('collect')
 if #nodes==0 then break end
end
table.sort(nodes,order)
for rank=1,math.min(j.keep_final,#nodes)do paths:write('final_goal,',rank,',',values(nodes[rank]),'\n')end
local selected_entries={};for _,n in pairs(group_best)do selected_entries[#selected_entries+1]=n end
table.sort(selected_entries,entry_order)
local selected_ids={};for _,n in ipairs(selected_entries)do selected_ids[n.entry_id]=true end
for _,n in ipairs(all_entry_best)do
 if #selected_entries>=j.continuation_limit then break end
 if not selected_ids[n.entry_id]then selected_entries[#selected_entries+1]=n;selected_ids[n.entry_id]=true end
end
table.sort(selected_entries,entry_order);assert(#selected_entries<=j.continuation_limit)
local continuations=open('continuations.csv','entry_id,entry_frame,room_ready,continuation_frames,terminal_ram_hex')
local continuation_frames,best_ready=0,nil
for rank,n in ipairs(selected_entries)do
 paths:write('entry_selected,',rank,',',values(n),'\n')
 savestate.load(n.state);assert(ram()==n.ram and emu.framecount()==n.counter)
 local ready=nil
 for f=n.frame+1,j.transition_end do
  step(f);continuation_frames=continuation_frames+1
  assert(continuation_frames<=j.maximum_continuation_frames)
  if not ready and room_ready()then ready=f end
 end
 if ready and(not best_ready or ready<best_ready)then best_ready=ready end
 continuations:write(n.entry_id,',',n.frame,',',ready or'',',',j.transition_end-n.frame,',',hex(ram()),'\n');continuations:flush()
end
layers:close();paths:close();useful:close();entries:close();continuations:close()
for _,a in ipairs(anchors)do
 savestate.load(initial.state);assert(ram()==initial.ram and emu.framecount()==initial.counter)
 for f=j.branch+1,j.transition_end do
  step(f,a.masks[f]);assert(ram()==a.frames[f].ram and emu.framecount()==a.frames[f].counter,'Anchor repeat mismatch')
 end
end
local done=assert(io.open(j.out..'/complete.txt','w'))
done:write(expanded,'\n',#selected_entries,'\n',continuation_frames,'\n',baseline.ready,'\n',best_ready or'','\n');done:close()
print('E039 complete',expanded,'expansions',#selected_entries,'entry continuations','best room',best_ready or'none')
