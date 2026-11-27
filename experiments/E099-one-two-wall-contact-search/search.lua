-- Offline Super Mario Bros. controller search. Read game state and restore full emulator snapshots.
assert(emu and emu.nesl)
local job = dofile(assert(os.getenv('E099_INPUT_JOB')))
local read = memory.readbyte

local function ram()
  local bytes = {}
  for address=0,2047 do bytes[#bytes+1] = string.char(read(address)) end
  return table.concat(bytes)
end

local function signed(value)
  return value < 128 and value or value - 256
end

local function step(frame, mask)
  local row = assert(job.inputs[frame])
  if row[1] == 1 then emu.softreset() elseif row[1] == 2 then emu.poweron() end
  joypad.set(1, mask == nil and row[2] or mask)
  joypad.set(2, row[3])
  emu.frameadvance()
end

local function observation(path)
  return {path=path, x=read(0x6d)*256+read(0x86)+read(0x400)/256,
          y=read(0xce), speed=signed(read(0x57)), vy=signed(read(0x9f)),
          state=read(0x1d), moving=read(0x45), facing=read(0x33),
          timer=read(0x785), camera=read(0x71a)*256+read(0x71c)}
end

local function active()
  if job.target_chamber then
    local x = read(0x6d)*256+read(0x86)
    local y = read(0xce)
    return read(0x75f)==3 and read(0x75c)==1 and read(0x770)==1 and read(0x772)==3
       and read(0x0e)==8 and read(0xb5)==1 and read(0x750)==47 and read(0x751)==0
       and x>=700 and x<=838 and y<=176
       and not (x>=768 and y<=36 and read(0x1d)==0)
  end
  return read(0x75f)==0 and read(0x75c)==1 and read(0x770)==1 and read(0x772)==3
     and read(0x0e)==8 and read(0xb5)==1 and read(0x6d)>=10 and read(0xce)<=144
end

local function capture(path, bytes)
  local n = observation(path)
  n.save = savestate.create()
  savestate.save(n.save)
  n.bytes, n.counter = bytes or ram(), emu.framecount()
  local height = math.min(math.abs(n.y-56), math.abs(n.y-64))
  n.score = n.x + n.speed / 12 - height / 4
  if n.x >= 2688 then n.score = n.score + (n.camera-2563) / 3 - n.timer / 8 end
  if job.target_height then
    local separation = math.floor(n.x) - n.camera
    n.score = n.x + n.speed / 12 - math.abs(n.y-job.target_height) / 3
      + (n.camera-2563) / 2 - n.timer / 6
      - math.max(separation-job.target_separation,0) * job.separation_weight
  end
  if job.target_chamber then
    local height = math.max(40-n.y,n.y-64,0)
    local move_bonus = n.moving==2 and n.x>=756 and n.y>=37 and n.y<=47 and 1 or 0
    n.score = n.x + n.speed/12 - height/2 + move_bonus
    if n.x>=784 and n.y>=64 then n.score = n.score + 64 end
  end
  n.bucket = table.concat({math.floor(n.x), math.floor(n.y/2), n.state,
      n.moving, math.floor(n.vy/2), math.floor(n.speed/4), math.floor(n.timer/4)}, ':')
  return n
end

local function restore(n, verify)
  savestate.load(n.save)
  assert(emu.framecount()==n.counter)
  if verify then assert(ram()==n.bytes, 'State restoration mismatch') end
end

local function rank(a,b)
  if a.score~=b.score then return a.score>b.score end
  return a.path<b.path
end

local paths = assert(io.open(job.out..'/paths.csv','w'))
paths:write('kind,frame,rank,x,y,speed,vy,state,facing,moving,timer,camera,masks_hex\n')
local function save(kind, frame, index, n)
  local hex = (n.path:gsub('.', function(byte) return string.format('%02x',byte:byte()) end))
  paths:write(table.concat({kind,frame,index,n.x,n.y,n.speed,n.vy,n.state,
                            n.facing,n.moving,n.timer,n.camera,hex},','),'\n')
end

emu.loadrom(job.rom)
for frame=1,job.branch do step(frame) end
assert(active())
local initial = capture('')
local inherited,path = {},''
for frame=job.branch+1,job.tail do
  step(frame)
  path = path .. string.char(job.inputs[frame][2])
  inherited[frame] = capture(path)
end

local layers = assert(io.open(job.out..'/layers.csv','w'))
if job.target_chamber then
  layers:write('frame,expanded,unique,retained,chamber_states,best_x,protected\n')
else
  layers:write('frame,expanded,unique,retained,leaders_at_2688,best_x,protected\n')
end
local nodes,expanded = {initial},0
for frame=job.branch+1,job.last do
  local choices,seen = {},{}
  local fixed = inherited[frame]
  local matched = false
  for _,parent in ipairs(nodes) do
    for index,mask in ipairs(job.actions) do
      restore(parent,index==1)
      step(frame,mask)
      expanded = expanded + 1
      assert(expanded<=job.expansion_limit)
      local next_path = parent.path..string.char(mask)
      if job.branch>=3572 and frame==job.branch+1 and mask==1 then
        save('head',frame,1,observation(next_path))
      end
      if next_path==fixed.path then
        assert(ram()==fixed.bytes and emu.framecount()==fixed.counter)
        matched = true
      elseif active() then
        local bytes = ram()
        if not seen[bytes] then
          choices[#choices+1] = capture(next_path,bytes)
          seen[bytes] = true
        end
      end
    end
  end
  assert(matched, 'Inherited controller path was lost')
  table.sort(choices,rank)
  nodes = {fixed}
  local bins,count,best,best_x = {},0,fixed.x,nil
  local best_top, best_deep, best_chamber
  for _,n in ipairs(choices) do
    if n.x > best then best,best_x = n.x,n end
    if job.target_chamber then
      if n.x>=784 and n.y>=64 then
        count=count+1
        if not best_chamber then best_chamber=n end
      elseif n.x>=752 and n.y==48 and n.state==0 and (not best_top or n.x>best_top.x) then
        best_top=n
      elseif n.x>=752 and n.y>=37 and n.y<=63 and (not best_deep or n.x>best_deep.x) then
        best_deep=n
      end
    elseif n.x>=2688 then
      count=count+1
    end
    if #nodes<job.width and (bins[n.bucket] or 0)<3 then
      nodes[#nodes+1] = n
      bins[n.bucket] = (bins[n.bucket] or 0)+1
    end
  end
  if job.target_chamber then
    if best_top then save('top',frame,1,best_top) end
    if best_deep then save('depth',frame,1,best_deep) end
    if best_chamber then save('chamber',frame,1,best_chamber) end
  elseif best_x and best_x.x>=2688 and best_x.x>fixed.x then
    save('crossing',frame,1,best_x)
  end
  layers:write(table.concat({frame,expanded,#choices,#nodes,count,best,1},','),'\n')
  layers:flush()
  choices,seen = nil,nil
  collectgarbage('collect')
end

local rows = assert(io.open(job.out..'/roof.csv','w'))
rows:write('frame,path_id,x,y,speed,timer,camera,state,live\n')
local finalists = {[32]={},[64]={}}
for index,n in ipairs(nodes) do
  restore(n,true)
  local suffix = n.path
  for frame=job.last+1,job.tail do
    step(frame,130)
    suffix = suffix..string.char(130)
    if frame==3635 or frame==job.tail then
      local p = observation(suffix)
      rows:write(table.concat({frame,index,p.x,p.y,p.speed,p.timer,p.camera,p.state,
                               active() and 1 or 0},','),'\n')
      if frame==job.tail and active() and finalists[p.y] and p.state==0 then
        p.score = 2*p.camera-p.x
        local at_height = finalists[p.y]
        at_height[#at_height+1] = p
      end
    end
  end
end
for _, height in ipairs({32,64}) do
  local at_height = finalists[height]
  table.sort(at_height,rank)
  local bins = {}
  local kind = height==32 and 'inside-roof' or 'roof'
  for index,n in ipairs(at_height) do
    local separation = math.floor(n.x)-n.camera
    if index<=16 or (bins[separation] or 0)<2 then
      save(kind,job.tail,index,n)
      bins[separation] = (bins[separation] or 0)+1
    end
  end
end
rows:close(); paths:close(); layers:close()

restore(initial,true)
for frame=job.branch+1,job.tail do
  step(frame)
  assert(ram()==inherited[frame].bytes and emu.framecount()==inherited[frame].counter,
         'Direct replay disagreement at '..frame)
end
local complete = assert(io.open(job.out..'/complete.txt','w'))
complete:write(expanded,'\n',job.tail-job.branch,'\n'); complete:close()
