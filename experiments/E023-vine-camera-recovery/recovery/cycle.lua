-- E023 one-round recurrence; identical finite beam algorithm. Controller inputs only; branches restore full savestates.
-- RAM-only duplicate suppression is heuristic and is not an equivalence proof.
assert(emu and emu.nesl)
local j = dofile(assert(os.getenv('SMB1_E023_CYCLE_JOB')))
local r = memory.readbyte
local function ram()
 local bytes={}; for n=0,2047 do bytes[#bytes+1]=string.char(r(n)) end
 return table.concat(bytes)
end
local function hexfile(name,bytes)
 local f=assert(io.open(j.out..'/'..name,'w'))
 f:write(bytes:gsub('.',function(b)return string.format('%02x',b:byte()) end),'\n'); f:close()
end
local function px() return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function cam() return r(0x71a)*256+r(0x71c) end
local function vx() local v=r(0x57); if v>=128 then v=v-256 end; return v end
local function same()
 return r(0x75f)==j.world and r(0x75c)==j.level and r(0x74e)==j.area_type
  and r(0x770)==1 and r(0x772)==3 and r(0xe)==8 and r(0xb5)==1
end
local function pending(frame)
 if same() and r(0x6d)>8 then
  return {frame=frame,x=r(0x6d)*256+r(0x86),y=r(0xce),camera=cam(),scroll=r(0x6ff),facing=r(0x33)}
 end
 return nil
end
local function alive(p)
 return same() and (p~=nil or (r(0xce)>=16 and r(0xce)<=208 and px()>=900 and px()<=1120))
end
local function score(p)
 if p then return 100000 end
 if r(0x1d)==3 and r(0x33)==1 and r(0x6d)*256+r(0x86)==1017 and r(0x6ff)>=1 and r(0x6ff)<=3 then return 10000 end
 local bonus=0; if r(0x1d)==0 and r(0xce)<=112 then bonus=12 end
 return -0.6*math.abs(px()-1014)-1.5*math.abs(r(0xce)-48)+bonus+vx()/32
end
local function bucket(mask)
 local v=vx();local sign=0;if v>0 then sign=1 elseif v<0 then sign=-1 end
 return table.concat({math.floor(px()/8),math.floor(r(0xce)/8),r(0x1d),r(0x33),sign,mask%2,r(0x789)==0 and 1 or 0},':')
end
local function step(frame,mask)
 local row=j.inputs[frame] or {0,0,0}
 if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
 joypad.set(1,mask==nil and row[2] or mask); joypad.set(2,row[3]); emu.frameadvance()
end
local function snapshot() local s=savestate.create();savestate.save(s);return s end
local function node(path,p,mask)
 return {state=snapshot(),path=path,pending=p,score=score(p),bucket=bucket(mask),x=px(),y=r(0xce),camera=cam()}
end
local function ranked(a,b)
 if a.score~=b.score then return a.score>b.score end
 return a.path<b.path
end
local function goalrank(a,b)
 if a.frame~=b.frame then return a.frame<b.frame end
 if a.delta~=b.delta then return a.delta>b.delta end
 if a.camera~=b.camera then return a.camera>b.camera end
 return a.path<b.path
end

emu.loadrom(j.rom)
for frame=1,j.branch do step(frame) end
assert(same() and r(0x1d)==j.branch_state and r(0xce)==j.branch_y,'Unexpected pinned branch state/Y')
local initial=snapshot(); local initial_ram=ram(); local counter=emu.framecount()
local branch_x,branch_y,branch_camera=px(),r(0xce),cam()
hexfile('branch-ram.hex',initial_ram)
for frame=j.branch+1,j.last do step(frame) end
local baseline=ram(); local baseline_x=px(); hexfile('baseline-ram.hex',baseline)
savestate.load(initial); assert(ram()==initial_ram and emu.framecount()==counter)
local nodes={node('',nil,0)}
local best=nodes[1]; local expanded=0; local completed_layer=0; local goal=nil
local log=assert(io.open(j.out..'/layers.csv','w'))
log:write('layer,frame,expanded_this_layer,expanded_total,unique,retained,goals,best_score,best_x,best_y,best_camera\n')
for layer=1,j.layers do
 local candidates,seen,goals={},{},{}
 local before=expanded
 for _,parent in ipairs(nodes) do
  for _,mask in ipairs(j.actions) do
   savestate.load(parent.state)
   local path=parent.path;local p=parent.pending;local dead=false;local reached=false
   for offset=1,j.chunk do
    local frame=j.branch+(layer-1)*j.chunk+offset
    step(frame,mask);path=path..string.char(mask)
    if p and same() and frame==p.frame+1 and r(0x6d)*256+r(0x86)==cam() and cam()>p.camera then
     goals[#goals+1]={state=snapshot(),path=path,frame=frame,camera=cam(),delta=cam()-p.camera,
                     x=px(),y=r(0xce),placement=p}
     reached=true;break
    end
    p=pending(frame)
    if not alive(p) then dead=true;break end
   end
   expanded=expanded+1
   assert(expanded<=j.max_expansions)
   if not dead and not reached then
    local key=ram()
    if not seen[key] then seen[key]=true;candidates[#candidates+1]=node(path,p,mask) end
   end
  end
 end
 completed_layer=layer
 if #goals>0 then
  table.sort(goals,goalrank);goal=goals[1]
  log:write(layer,',',j.branch+layer*j.chunk,',',expanded-before,',',expanded,',',#candidates,',0,',#goals,
            ',100000,',goal.x,',',goal.y,',',goal.camera,'\n')
  log:flush();break
 end
 table.sort(candidates,ranked)
 nodes={};local bins={}
 for _,candidate in ipairs(candidates) do
  local count=bins[candidate.bucket] or 0
  if count<j.per_bucket and #nodes<j.width then
   nodes[#nodes+1]=candidate;bins[candidate.bucket]=count+1
  end
 end
 if #nodes>0 then best=nodes[1] end
 log:write(layer,',',j.branch+layer*j.chunk,',',expanded-before,',',expanded,',',#candidates,',',#nodes,',0,',
           best.score,',',best.x,',',best.y,',',best.camera,'\n')
 log:flush()
 if #nodes==0 then break end
 candidates=nil;seen=nil;goals=nil;collectgarbage('collect')
end
log:close()
local selected=goal or best
savestate.load(selected.state)
local selected_ram=ram();hexfile('selected-ram.hex',selected_ram)
local pathout=assert(io.open(j.out..'/path.txt','w'))
for i=1,#selected.path do pathout:write(selected.path:byte(i),' ') end
pathout:write('\n');pathout:close()
local result={expanded=expanded,layer=completed_layer,last_frame=j.branch+#selected.path,
 goal_frame=goal and goal.frame or -1,placement_frame=goal and goal.placement.frame or -1,
 goal_camera_delta=goal and goal.delta or 0,goal_camera=goal and goal.camera or -1,
 branch_x=branch_x,branch_y=branch_y,branch_camera=branch_camera,baseline_x=baseline_x,
 selected_x=px(),selected_y=r(0xce),selected_camera=cam(),selected_state=r(0x1d),
 selected_score=goal and 100000 or best.score,automatic_controls=2}
if goal then
 local event=assert(io.open(j.out..'/goal.csv','w'))
 event:write('placement_frame,placement_x,placement_y,placement_facing,saved_scroll,placement_camera,correction_frame,correction_x,correction_y,correction_camera,camera_delta\n')
 local p=goal.placement
 event:write(p.frame,',',p.x,',',p.y,',',p.facing,',',p.scroll,',',p.camera,',',goal.frame,',',goal.x,',',goal.y,',',goal.camera,',',goal.delta,'\n')
 event:close()
end
savestate.load(initial);assert(ram()==initial_ram and emu.framecount()==counter)
for frame=j.branch+1,j.last do step(frame) end
assert(ram()==baseline,'Baseline restoration mismatch')
local output=assert(io.open(j.out..'/result.json','w'))
output:write('{"restoration_control_passed":true')
for _,key in ipairs({'expanded','layer','last_frame','goal_frame','placement_frame','goal_camera_delta','goal_camera',
 'branch_x','branch_y','branch_camera','baseline_x','selected_x','selected_y','selected_camera','selected_state',
 'selected_score','automatic_controls'}) do output:write(',"',key,'":',result[key]) end
output:write('}\n');output:close()
local done=assert(io.open(j.out..'/complete.txt','w'));done:write('ok\n');done:close()
print('Complete',expanded,result.goal_frame,result.selected_x,result.selected_y,result.selected_camera)
