-- Short controller-only flag-base search. Restore complete native states.
assert(emu and emu.nesl, 'Run with the pinned native nesl build')
local j = dofile(assert(os.getenv('SMB1_E080_CONTACT_JOB')))
local read = memory.readbyte

local function ram()
  local bytes = {}
  for address = 0, 2047 do
    bytes[#bytes + 1] = string.char(read(address))
  end
  return table.concat(bytes)
end

local function hex(bytes)
  return (bytes:gsub('.', function(byte) return string.format('%02x', byte:byte()) end))
end

local function signed(value)
  return value < 128 and value or value - 256
end

local function position()
  return read(0x6d) * 256 + read(0x86) + read(0x400) / 256
end

local function capture(bytes)
  local state = savestate.create()
  savestate.save(state)
  return {state = state, bytes = bytes or ram(), counter = emu.framecount()}
end

local function restore(point, check_ram)
  savestate.load(point.state)
  assert(emu.framecount() == point.counter, 'Restored movie counter mismatch')
  if check_ram then
    assert(ram() == point.bytes, 'Restored full RAM mismatch')
  end
end

local updates = 0
local function advance(frame, mask)
  local row = assert(j.inputs[frame])
  if row[1] == 1 then
    assert(frame <= j.common, 'Reset within edited suffix')
    emu.softreset()
  elseif row[1] == 2 then
    assert(frame <= j.common, 'Power command within edited suffix')
    emu.poweron()
  else
    assert(row[1] == 0, 'Unsupported FM2 command')
  end
  local before = emu.framecount()
  joypad.set(1, mask == nil and row[2] or mask)
  joypad.set(2, row[3])
  emu.frameadvance()
  assert(emu.framecount() == before + 1, 'Movie counter failed to advance by one')
  updates = updates + 1
end

local function in_section()
  return read(0x75f) == 0 and read(0x75c) == 0 and read(0x770) == 1
     and read(0x772) == 3 and read(0x750) == 194 and read(0x751) == 0
     and read(0xb5) == 1
end

local function active()
  return in_section() and read(0x0e) == 8
end

local function node(path, bytes)
  local point = capture(bytes)
  local x = position()
  local y = read(0xce)
  local motion = read(0x1d)
  local moving = read(0x45)
  local vx = signed(read(0x57))
  local vy = signed(read(0x9f))
  local collision = read(0x490)
  -- The pole's left-side grab window is X3158 through integer X3161.
  -- A falling path seeks floor support; rising paths seek the low shaft.
  local x_distance = math.max(3158 - x, x - 3161.9375, 0)
  local y_distance = math.abs(y - 173)
  local bonus = 0
  if motion == 0 and y == 176 then
    bonus = 10
    y_distance = 0
  elseif vy < 0 then
    bonus = 7
    y_distance = math.max(162 - y, y - 167, 0)
  end
  point.path = path
  point.score = bonus - 5 * x_distance - y_distance + vx / 20
  point.phase = table.concat({math.floor(x), math.floor(y / 3), motion,
                              moving, math.floor(vx / 8), math.floor(vy / 2)}, ':')
  point.detail = table.concat({math.floor(x), y, motion, moving, vx, vy, collision}, ':')
  return point
end

local function rank(a, b)
  if a.score ~= b.score then return a.score > b.score end
  return a.path < b.path
end

local function retain(candidates, protected)
  table.sort(candidates, rank)
  local kept, included, phase_counts, detail_counts = {}, {}, {}, {}
  local function add(point)
    kept[#kept + 1] = point
    included[point] = true
    phase_counts[point.phase] = (phase_counts[point.phase] or 0) + 1
    detail_counts[point.detail] = (detail_counts[point.detail] or 0) + 1
  end
  if protected then add(protected) end
  -- Reserve the first pass for broad position and motion classes. Use the
  -- remaining capacity for exact movement classes and extra force/subpixels.
  for _, point in ipairs(candidates) do
    if #kept >= math.floor(j.width * 3 / 4) then break end
    if not included[point] and (phase_counts[point.phase] or 0) < 3 then
      add(point)
    end
  end
  for _, point in ipairs(candidates) do
    if #kept >= j.width then break end
    if not included[point] and (detail_counts[point.detail] or 0) < 2 then
      add(point)
    end
  end
  for _, point in ipairs(candidates) do
    if #kept >= j.width then break end
    if not included[point] then add(point) end
  end
  return kept
end

assert(j.common < j.branch and j.branch < j.last and j.width >= 2 and #j.seeds > 0)
local actions = {}
for _, mask in ipairs(j.actions) do
  assert(mask % 1 == 0 and mask >= 0 and mask <= 255 and not actions[mask])
  actions[mask] = true
end
assert(#j.actions == 16)
for _, horizontal in ipairs({0, 64, 128, 192}) do
  for buttons = 0, 3 do assert(actions[horizontal + buttons], 'Missing controller mask') end
end
assert(j.max_expansions == #j.seeds * (j.last - j.branch) * j.width * #j.actions)

local function output(name, header)
  local stream = assert(io.open(j.out .. '/' .. name, 'w'))
  stream:write(header, '\n')
  return stream
end

local grabs = output('grabs.csv', 'seed,frame,x,y,moving,fraction,masks_hex,ram_hex')
local layers = output('layers.csv', 'seed,frame,parents,expanded,active,unique,retained,engine4,engine5,other,protected')
local totals = {expanded = 0, engine4 = 0, engine5 = 0, controls = 0, compared_frames = 0}
emu.loadrom(j.rom)
for frame = 1, j.common do advance(frame) end
local common = capture()

for _, seed in ipairs(j.seeds) do
  assert(seed.id:match('^[%w_.%-]+$'), 'Invalid seed identifier')
  restore(common, true)
  local fixed, fixed_path = {}, ''
  local initial
  for frame = j.common + 1, j.last do
    local mask = assert(seed.masks[frame], 'Missing seed controller row')
    advance(frame, mask)
    if frame > j.branch then
      assert(actions[mask], 'Seed suffix mask is outside action set')
      fixed_path = fixed_path .. string.char(mask)
    end
    fixed[frame] = {bytes = ram(), counter = emu.framecount(), path = fixed_path, active = active()}
    if frame == j.branch then
      assert(active(), 'Seed is not in live 1-1 control at branch')
      assert(hex(fixed[frame].bytes) == seed.branch_ram_hex, 'Seed prefix disagrees with archived branch RAM')
      initial = node('', fixed[frame].bytes)
    end
  end

  local nodes = {assert(initial)}
  for frame = j.branch + 1, j.last do
    local candidates, seen = {}, {}
    local counts = {expanded = 0, active = 0, engine4 = 0, engine5 = 0, other = 0}
    local protected, matched = nil, false
    local parent_count = #nodes
    local expected = fixed[frame]
    for _, parent in ipairs(nodes) do
      for index, mask in ipairs(j.actions) do
        restore(parent, index == 1)
        advance(frame, mask)
        counts.expanded = counts.expanded + 1
        totals.expanded = totals.expanded + 1
        assert(totals.expanded <= j.max_expansions, 'Expansion ceiling exceeded')
        local path = parent.path .. string.char(mask)
        local engine = read(0x0e)
        local bytes
        local exact = path == expected.path
        if exact then
          bytes = ram()
          assert(bytes == expected.bytes and emu.framecount() == expected.counter,
                 'Fixed suffix disagrees inside beam at frame ' .. frame)
          matched = true
        end
        if active() then
          counts.active = counts.active + 1
          bytes = bytes or ram()
          local prior = seen[bytes]
          if exact then
            protected = node(path, bytes)
            if prior then
              candidates[prior] = protected
            else
              candidates[#candidates + 1] = protected
              seen[bytes] = #candidates
            end
          elseif not prior then
            candidates[#candidates + 1] = node(path, bytes)
            seen[bytes] = #candidates
          end
        elseif engine == 5 and in_section() and read(0x1d) == 3 then
          -- Score and log every direct grab, even if its state or history
          -- would be discarded by duplicate detection or phase quotas.
          counts.engine5 = counts.engine5 + 1
          grabs:write(table.concat({seed.id, frame, position(), read(0xce), read(0x45),
                                    read(0x400) / 256, hex(path), hex(bytes or ram())}, ','), '\n')
        elseif engine == 4 and in_section() then
          counts.engine4 = counts.engine4 + 1
        else
          counts.other = counts.other + 1
        end
      end
    end
    if fixed[frame - 1].active then assert(matched, 'Protected fixed prefix was lost') end
    if matched and expected.active then assert(protected, 'Live fixed path was not captured') end
    nodes = retain(candidates, protected)
    totals.engine4 = totals.engine4 + counts.engine4
    totals.engine5 = totals.engine5 + counts.engine5
    layers:write(table.concat({seed.id, frame, parent_count, counts.expanded, counts.active,
                              #candidates, #nodes, counts.engine4, counts.engine5,
                              counts.other, protected and 1 or 0}, ','), '\n')
    grabs:flush()
    layers:flush()
    candidates = nil
    seen = nil
    collectgarbage('collect')
  end

  restore(common, true)
  for frame = j.common + 1, j.last do
    advance(frame, seed.masks[frame])
    local expected = fixed[frame]
    assert(ram() == expected.bytes and emu.framecount() == expected.counter,
           'Independent seed prefix/continuation mismatch at frame ' .. frame)
    totals.compared_frames = totals.compared_frames + 1
  end
  totals.controls = totals.controls + 1
end

grabs:close()
layers:close()
local complete = output('complete.txt', 'status=ok')
complete:write('seeds=', #j.seeds, '\nupdates=', updates, '\n')
for _, name in ipairs({'expanded', 'engine4', 'engine5', 'controls', 'compared_frames'}) do
  complete:write(name, '=', totals[name], '\n')
end
complete:close()
print('E080 flag contact search complete: ' .. totals.expanded .. ' expansions')
