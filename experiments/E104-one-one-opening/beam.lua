-- Adapt E037's startup search for the original NES 1-1 opening.
assert(emu and emu.nesl)
local j = dofile(assert(os.getenv('SMB1_E104_JOB')))
local r = memory.readbyte
local function ram()
  local bytes = {}
  for address=0,2047 do bytes[#bytes+1]=string.char(r(address)) end
  return table.concat(bytes)
end
local function signed(value) return value>=128 and value-256 or value end
local function x() return r(0x6d)*256+r(0x86)+r(0x400)/256 end
local function snapshot()
  local state=savestate.create(); savestate.save(state); return state
end
local function step(frame,mask)
  local row=j.inputs[frame]
  if row[1]==1 then emu.softreset() elseif row[1]==2 then emu.poweron() end
  joypad.set(1,mask==nil and row[2] or mask); joypad.set(2,row[3]); emu.frameadvance()
end
local function hex(path)
  local result={}
  for i=1,#path do result[#result+1]=string.format('%02x',path:byte(i)) end
  return table.concat(result)
end
local function node(path,bytes)
  local fields={}
  for _,address in ipairs(j.bucket_addresses) do fields[#fields+1]=r(address) end
  fields[#fields+1]=r(0x6d)*256+r(0x86)-(r(0x71a)*256+r(0x71c))
  local px,vx=x(),signed(r(0x57))
  return {state=snapshot(),ram=bytes or ram(),counter=emu.framecount(),path=path,
          x=px,vx=vx,score=px+vx*j.speed_weight/16,bucket=table.concat(fields,':'),
          y=r(0xce),yhigh=r(0xb5),yspeed=signed(r(0x9f)),motion=r(0x1d),
          engine=r(0xe),force=r(0x705),sub=r(0x400),yfraction=r(0x433)}
end
local function eligible()
  return r(0x75f)==0 and r(0x75c)==0 and r(0x770)==1 and r(0x772)==3
         and r(0xe)==8 and r(0xb5)==1 and r(0x74e)==1 and r(0x750)==194
end
local function score_order(a,b)
  if a.score~=b.score then return a.score>b.score end
  if a.x~=b.x then return a.x>b.x end
  return a.path<b.path
end
local function x_order(a,b)
  if a.x~=b.x then return a.x>b.x end
  return score_order(a,b)
end
emu.loadrom(j.rom)
for frame=1,j.branch do step(frame) end
local initial=node('')
assert(eligible(),'Unexpected branch state')
local baseline,path={},''
for frame=j.branch+1,j.last do
  step(frame); path=path..string.char(j.inputs[frame][2]); baseline[frame]=node(path)
  assert(eligible(),'Baseline leaves startup eligibility')
end
local baseline_x,baseline_ram=x(),ram()
savestate.load(initial.state)
assert(ram()==initial.ram and emu.framecount()==initial.counter)

local layers=assert(io.open(j.out..'/layers.csv','w'))
layers:write('frame,expanded,unique,retained,baseline_x,best_generated_x,best_retained_x,best_generated_delta,best_score_delta,useful_paths,baseline_protected,retained_grounded,retained_airborne\n')
local header='kind,frame,rank,x,x_delta,signed_speed,score,score_delta,y,yhigh,yspeed,state,engine,force,xsub,y_fraction,masks_hex\n'
local paths=assert(io.open(j.out..'/paths.csv','w')); paths:write(header)
local useful=assert(io.open(j.out..'/useful.csv','w')); useful:write(header)
local events=assert(io.open(j.out..'/events.csv','w')); events:write(header)
local function save(stream,kind,frame,rank,n)
  local b=baseline[frame]
  stream:write(table.concat({kind,frame,rank,n.x,n.x-b.x,n.vx,n.score,n.score-b.score,
    n.y,n.yhigh,n.yspeed,n.motion,n.engine,n.force,n.sub,n.yfraction,hex(n.path)},','),'\n')
end
local nodes,expanded={initial},0
for frame=j.branch+1,j.last do
  local candidates,seen={},{}
  local b=baseline[frame]
  local useful_count=0
  for _,parent in ipairs(nodes) do
    for index,mask in ipairs(j.actions) do
      savestate.load(parent.state)
      assert(emu.framecount()==parent.counter)
      if index==1 then assert(ram()==parent.ram,'Parent RAM restore mismatch') end
      step(frame,mask); expanded=expanded+1
      assert(expanded<=j.maximum_expansions,'Expansion ceiling exceeded')
      local bytes=ram()
      if not seen[bytes] then
        seen[bytes]=true
        if eligible() then
          local n=node(parent.path..string.char(mask),bytes)
          candidates[#candidates+1]=n
          if n.x>b.x or n.score>b.score or n.vx>b.vx then
            useful_count=useful_count+1; save(useful,'useful',frame,useful_count,n)
          end
        elseif x()>b.x then
          save(events,'ineligible_lead',frame,expanded,node(parent.path..string.char(mask),bytes))
        end
      end
    end
  end
  table.sort(candidates,score_order)
  assert(#candidates>0,'All generated states lost')
  local best_x=candidates[1]
  for _,n in ipairs(candidates) do if x_order(n,best_x) then best_x=n end end
  save(paths,'layer_x',frame,1,best_x)
  save(paths,'layer_score',frame,1,candidates[1])
  nodes={}; local bins={}
  local function retain(n)
    if bins[n.bucket] or #nodes>=j.width then return false end
    nodes[#nodes+1]=n; bins[n.bucket]=true
    return true
  end
  local reserved={ground=0, air=0}
  for _,n in ipairs(candidates) do
    local lane=n.motion==0 and 'ground' or 'air'
    if reserved[lane]<j.quota and retain(n) then reserved[lane]=reserved[lane]+1 end
  end
  for _,n in ipairs(candidates) do retain(n) end
  local have=false
  for _,n in ipairs(nodes) do
    if n.path==b.path then assert(n.ram==b.ram); have=true; break end
  end
  if not have then
    if #nodes>=j.width then nodes[#nodes]=b else nodes[#nodes+1]=b end
  end
  local retained=-math.huge
  local protected=false
  local grounded=0
  for _,n in ipairs(nodes) do
    retained=math.max(retained,n.x)
    if n.path==b.path then protected=true end
    if n.motion==0 then grounded=grounded+1 end
  end
  assert(protected and #nodes<=j.width)
  layers:write(table.concat({frame,expanded,#candidates,#nodes,b.x,best_x.x,retained,
    best_x.x-b.x,candidates[1].score-b.score,useful_count,1,grounded,#nodes-grounded},','),'\n')
  layers:flush(); paths:flush(); useful:flush(); events:flush()
  candidates=nil; seen=nil; collectgarbage('collect')
end
table.sort(nodes,x_order)
for rank=1,math.min(j.keep,#nodes) do save(paths,'final',j.last,rank,nodes[rank]) end
layers:close(); paths:close(); useful:close(); events:close()

-- Repeat the original continuation, comparing every frame's RAM and counter.
savestate.load(initial.state)
assert(ram()==initial.ram and emu.framecount()==initial.counter)
for frame=j.branch+1,j.last do
  step(frame)
  assert(ram()==baseline[frame].ram and emu.framecount()==baseline[frame].counter,
         'Baseline repeat mismatch at '..frame)
end
assert(ram()==baseline_ram)
local done=assert(io.open(j.out..'/complete.txt','w'))
done:write(expanded,'\n',baseline_x,'\n',nodes[1].x,'\n'); done:close()
print('E104 opening complete',expanded,'baseline X',baseline_x,'best retained X',nodes[1].x)
