-- Search stock Super Mario Bros. controller inputs from the first 4-2 clip.
assert(emu and emu.nesl)
local job = dofile(assert(os.getenv('SMB1_CLIP_JOB')))
local read = memory.readbyte

local function ram()
  local bytes = {}
  for address=0,2047 do bytes[#bytes+1] = string.char(read(address)) end
  return table.concat(bytes)
end

local function hex(data)
  return (data:gsub('.', function(byte) return string.format('%02x', byte:byte()) end))
end

local allowed = {}
for _,mask in ipairs(job.actions) do allowed[mask] = true end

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

local function capture(path, bytes)
  local n = {path=path, bytes=bytes or ram(), counter=emu.framecount(),
    x=read(0x6d)*256+read(0x86)+read(0x400)/256,
    y=read(0xce), speed=signed(read(0x57)), vy=signed(read(0x9f)),
    state=read(0x1d), moving=read(0x45), facing=read(0x33),
    force=read(0x705), timer=read(0x785), camera=read(0x71a)*256+read(0x71c)}
  n.save = savestate.create()
  savestate.save(n.save)
  n.separation = math.floor(n.x) - n.camera
  return n
end

local function restore(n, verify)
  savestate.load(n.save)
  assert(emu.framecount() == n.counter)
  if verify then assert(ram() == n.bytes, 'Restored 4-2 RAM differs') end
end

local function active()
  local x = read(0x6d)*256+read(0x86)
  return read(0x75f)==3 and read(0x75c)==1 and read(0x770)==1 and read(0x772)==3
     and read(0x0e)==8 and read(0xb5)==1 and x>=390 and x<=650 and read(0xce)<=192
end

local function calculate_scores(n, fixed, frame)
  local difference = math.abs(n.y-fixed.y)
  local separation = math.min(n.separation, 134)
  -- Before the descent, stay near the known clearing arc. The other two
  -- rankings allow different first contacts and shelf jumps to survive.
  local reference_weight = frame <= 6790 and 1.7 or 1.0
  n.scores = {
    n.x + n.speed*0.16 + separation*0.75 + n.timer*0.45 - difference*reference_weight,
    n.x + n.speed*0.20 + separation*2.25 + n.timer*0.45 - difference*0.25,
    n.x + n.speed*0.42 + separation*0.22 + n.timer*0.15 - difference*0.48,
  }
  n.bucket = table.concat({math.floor(n.x), math.floor(n.y/2), n.state, n.facing, n.moving,
      math.floor(n.vy/2), math.floor(n.speed/4), math.floor(n.timer/4)}, ':')
end

local function select_layer(choices, fixed)
  local nodes, selected = {fixed}, {}
  for ranking=1,3 do
    table.sort(choices, function(a,b)
      if a.scores[ranking] ~= b.scores[ranking] then return a.scores[ranking] > b.scores[ranking] end
      return a.path < b.path
    end)
    local bins = {}
    local limit = math.floor(job.width*ranking/3)
    for _,n in ipairs(choices) do
      if #nodes >= limit then break end
      if not selected[n] and (bins[n.bucket] or 0) < 3 then
        nodes[#nodes+1] = n
        selected[n] = true
        bins[n.bucket] = (bins[n.bucket] or 0) + 1
      end
    end
  end
  return nodes
end

local paths = assert(io.open(job.out..'/paths.csv','w'))
paths:write('kind,frame,rank,x,y,speed,vy,state,facing,moving,force,timer,camera,separation,masks_hex,ram_hex\n')
local function save(kind, frame, index, n)
  paths:write(table.concat({kind,frame,index,n.x,n.y,n.speed,n.vy,n.state,n.facing,n.moving,
      n.force,n.timer,n.camera,n.separation,hex(n.path),hex(n.bytes)}, ','), '\n')
end

emu.loadrom(job.rom)
for frame=1,job.branch do step(frame) end
assert(active(), 'The original movie has not reached the 4-2 branch')
local initial = capture('')
assert(hex(initial.bytes) == job.anchor[job.branch], 'Original-start 4-2 branch differs from pinned FCEUX')
local inherited, path = {}, ''
for frame=job.branch+1,job.last do
  step(frame)
  path = path..string.char(job.inputs[frame][2])
  inherited[frame] = capture(path)
  assert(hex(inherited[frame].bytes) == job.anchor[frame], 'Pinned FCEUX differs at '..frame)
end

local layers = assert(io.open(job.out..'/layers.csv','w'))
layers:write('frame,expanded,unique,retained,max_x,protected\n')
local nodes, expanded = {initial}, 0
for frame=job.branch+1,job.last do
  local choices, seen = {}, {}
  local fixed = inherited[frame]
  local max_x, matched = fixed.x, false
  for _,parent in ipairs(nodes) do
    for index,mask in ipairs(job.actions) do
      restore(parent,index==1)
      step(frame,mask)
      expanded = expanded + 1
      assert(expanded <= job.expansion_limit)
      local next_path = parent.path..string.char(mask)
      if next_path == fixed.path then
        assert(ram() == fixed.bytes and emu.framecount() == fixed.counter)
        matched = true
      elseif active() then
        local bytes = ram()
        if not seen[bytes] then
          local next_node = capture(next_path,bytes)
          calculate_scores(next_node,fixed,frame)
          choices[#choices+1] = next_node
          seen[bytes] = true
          max_x = math.max(max_x, next_node.x)
        end
      end
    end
  end
  if not allowed[job.inputs[frame][2]] then
    -- The parent has one Up press outside the adaptive input alphabet.
    restore(nodes[1],true)
    step(frame)
    assert(ram() == fixed.bytes and emu.framecount() == fixed.counter)
  else
    assert(matched, 'Inherited controller path was lost')
  end
  nodes = select_layer(choices,fixed)
  if frame==6786 or frame==6789 or frame==6796 or frame==6814 or frame==job.last then
    for index,n in ipairs(nodes) do save('retained',frame,index,n) end
  end
  layers:write(table.concat({frame,expanded,#choices,#nodes,max_x,1},','), '\n')
  layers:flush()
  choices,seen = nil,nil
  collectgarbage('collect')
end

restore(initial,true)
for frame=job.branch+1,job.last do
  step(frame)
  assert(ram() == inherited[frame].bytes and emu.framecount() == inherited[frame].counter,
         'Restored original movie differs at '..frame)
end
layers:close(); paths:close()
local complete = assert(io.open(job.out..'/complete.txt','w'))
complete:write(expanded,'\n',job.last-job.branch,'\n')
complete:close()
