-- Controller-only search using E037's full-state branch and restore pattern.
assert(emu and emu.nesl)
local j = dofile(assert(os.getenv('SMB1_E107_JOB')))
local r = memory.readbyte

local function ram()
  local bytes = {}
  for address = 0, 2047 do bytes[#bytes + 1] = string.char(r(address)) end
  return table.concat(bytes)
end

local function signed(value)
  return value >= 128 and value - 256 or value
end

local function step(frame, mask)
  local row = j.inputs[frame]
  if row[1] == 1 then emu.softreset() elseif row[1] == 2 then emu.poweron() end
  joypad.set(1, mask == nil and row[2] or mask)
  joypad.set(2, row[3])
  emu.frameadvance()
end

local function classify(x, y, vx, vy, state)
  if state == 0 and y == 32 then
    local turn_x = x + math.max(vx, 0)^2 / 57
    local score = x - 957 - 0.5 * math.max(turn_x - 964, 0)
    return vx >= 26 and 1 or vx >= 0 and 2 or 3, score
  end
  if x >= 976 and y < 128 then
    return 8, 960 - x - 0.35 * math.max(128 - y, 0) - vx / 8
  end
  if y <= 36 then
    local score = -math.abs(x - 957) + 0.15 * (y - 32) - 0.06 * math.abs(vx)
    return vy < 0 and 4 or 5, score
  end
  if y < 40 then
    return 6, -math.abs(x - 955) + (vy >= 0 and 4 or 0) - vx / 8
  end
  if y < 56 then
    return 7, 960 - x + 0.5 * (y - 40) - vx / 8
  end
  local score = 70 - (x - 930) - 0.625 * math.max(128 - y, 0) - vx / 8
  return state == 0 and y >= 128 and 10 or 9, score
end

local function node(path, bytes)
  local x = r(0x6d) * 256 + r(0x86) + r(0x400) / 256
  local camera = r(0x71a) * 256 + r(0x71c)
  local y, vx, vy, state = r(0xce), signed(r(0x57)), signed(r(0x9f)), r(0x1d)
  local phase, score = classify(x, y, vx, vy, state)
  local fields = {math.floor(x), camera}
  for _, address in ipairs(j.bucket_addresses) do fields[#fields + 1] = r(address) end
  local snapshot = savestate.create()
  savestate.save(snapshot)
  return {save = snapshot, ram = bytes or ram(), counter = emu.framecount(), path = path,
          x = x, y = y, vy = vy, vx = vx, state = state, phase = phase, score = score,
          bucket = table.concat(fields, ':'), collision = r(0x490), timer = r(0x785),
          facing = r(0x33), moving = r(0x45), force = r(0x705), cache = r(0x700)}
end

local function eligible()
  local x = r(0x6d) * 256 + r(0x86)
  return x >= 880 and x <= 1002 and r(0x75f) == 3 and r(0x75c) == 1
         and r(0x770) == 1 and r(0x772) == 3 and r(0xe) == 8
         and r(0xb5) == 1 and r(0xce) <= 208 and r(0x74e) == 1
         and r(0x750) == 47 and r(0x751) == 0 and r(0x6d6) == 6
end

local function restore(n, compare_ram)
  savestate.load(n.save)
  assert(emu.framecount() == n.counter)
  if compare_ram then assert(ram() == n.ram, 'Parent RAM restore mismatch') end
end

local function by_score(a, b)
  if a.score ~= b.score then return a.score > b.score end
  if a.x ~= b.x then return a.x < b.x end
  return a.path < b.path
end

local function by_west(a, b)
  if b == nil or a.x < b.x then return true end
  if a.x > b.x then return false end
  if a.vx ~= b.vx then return a.vx < b.vx end
  return a.path < b.path
end

local function hex(path)
  return (path:gsub('.', function(c) return string.format('%02x', c:byte()) end))
end

emu.loadrom(j.rom)
for frame = 1, j.branch do step(frame) end
assert(eligible())
local initial = node('')
assert(initial.x == 917.0625 and initial.vx == 40 and initial.y == 32 and initial.force == 192)
local baseline, fixed_pad = {}, ''
for frame = j.branch + 1, j.last do
  step(frame)
  fixed_pad = fixed_pad .. string.char(j.inputs[frame][2])
  assert(eligible(), 'Baseline leaves active warp room')
  baseline[frame] = node(fixed_pad)
end
restore(initial, true)

local layers = assert(io.open(j.out .. '/layers.csv', 'w'))
layers:write('frame,expanded,eligible_unique,retained,clearances,corrections,supports,conditional_supports,phase_counts\n')
local paths = assert(io.open(j.out .. '/paths.csv', 'w'))
local observations = assert(io.open(j.out .. '/observations.csv', 'w'))
local header = 'kind,frame,rank,x,y,raw_x,raw_y,state,facing,moving,force,cache,collision,side_timer,phase,deadline_x,masks_hex\n'
paths:write(header)
observations:write(header)
local function write(stream, kind, frame, rank, n)
  local deadline_x = n.x - 2.5 * (7710 - frame)
  stream:write(table.concat({kind, frame, rank, n.x, n.y, n.vx, n.vy, n.state,
    n.facing, n.moving, n.force, n.cache, n.collision, n.timer, n.phase,
    deadline_x, hex(n.path)}, ','), '\n')
end

local nodes, expanded = {initial}, 0
for frame = j.branch + 1, j.last do
  local candidates, seen = {}, {}
  local best_clearance, best_support, best_correction, best_corner
  local clearances, corrections, supports, conditional = 0, 0, 0, 0
  for _, parent in ipairs(nodes) do
    for index, mask in ipairs(j.actions) do
      restore(parent, index == 1)
      step(frame, mask)
      expanded = expanded + 1
      assert(expanded <= j.maximum_expansions)
      if eligible() then
        local bytes = ram()
        if not seen[bytes] then
          seen[bytes] = true
          local n = node(parent.path .. string.char(mask), bytes)
          candidates[#candidates + 1] = n
          if n.x <= 957.9375 and n.y >= 37 and n.y <= 55 and by_west(n, best_corner) then
            best_corner = n
          end
          if n.x <= 958.9375 and n.vx < 0 and n.y >= 56 and n.y <= 63 then
            clearances = clearances + 1
            if by_west(n, best_clearance) then best_clearance = n end
          end
          if n.x <= 957.9375 and n.y >= 37 and n.y <= 55 and n.vx == 0
             and n.timer == 16 and n.x <= parent.x - 0.75 then
            corrections = corrections + 1
            if by_west(n, best_correction) then best_correction = n end
          end
          if n.x < 960 and n.y >= 128 and n.state == 0 and parent.state ~= 0 then
            supports = supports + 1
            if by_west(n, best_support) then best_support = n end
            if n.x - 2.5 * (7710 - frame) <= 812.9375 then
              conditional = conditional + 1
              write(observations, 'conditional', frame, conditional, n)
              if conditional <= 8 then write(paths, 'conditional', frame, conditional, n) end
            end
          end
        end
      end
    end
  end
  local count = #candidates
  assert(count > 0)
  table.sort(candidates, by_score)
  write(paths, 'guide', frame, 1, candidates[1])
  if best_clearance then write(paths, 'clearance', frame, 1, best_clearance) end
  if best_corner then write(paths, 'corner', frame, 1, best_corner) end
  if best_correction then write(paths, 'correction', frame, 1, best_correction) end
  if best_support then write(paths, 'support', frame, 1, best_support) end
  write(observations, 'baseline', frame, 1, baseline[frame])

  nodes = {}
  local bins, reserved = {}, {}
  local function retain(n)
    if bins[n.bucket] or #nodes >= j.width then return false end
    nodes[#nodes + 1] = n
    bins[n.bucket] = true
    return true
  end
  for _, n in ipairs(candidates) do
    local n_reserved = reserved[n.phase] or 0
    if n_reserved < j.quota and retain(n) then reserved[n.phase] = n_reserved + 1 end
  end
  for _, n in ipairs(candidates) do retain(n) end
  local has_baseline = false
  for _, n in ipairs(nodes) do
    if n.path == baseline[frame].path then
      assert(n.ram == baseline[frame].ram)
      has_baseline = true
      break
    end
  end
  if not has_baseline then nodes[math.min(#nodes + 1, j.width)] = baseline[frame] end
  local phase_counts = {0, 0, 0, 0, 0, 0, 0, 0, 0, 0}
  for _, n in ipairs(nodes) do phase_counts[n.phase] = phase_counts[n.phase] + 1 end
  layers:write(table.concat({frame, expanded, count, #nodes, clearances, corrections,
    supports, conditional, table.concat(phase_counts, ':')}, ','), '\n')
  layers:flush()
  paths:flush()
  observations:flush()
  candidates = nil
  seen = nil
  collectgarbage('collect')
end

table.sort(nodes, by_score)
for rank = 1, math.min(24, #nodes) do write(paths, 'final', j.last, rank, nodes[rank]) end
paths:close()
layers:close()
observations:close()

restore(initial, true)
for frame = j.branch + 1, j.last do
  step(frame)
  assert(emu.framecount() == baseline[frame].counter and ram() == baseline[frame].ram,
         'Parent repeat mismatch at ' .. frame)
end
local complete = assert(io.open(j.out .. '/complete.txt', 'w'))
complete:write(expanded, '\n', j.last - j.branch, '\n')
complete:close()
