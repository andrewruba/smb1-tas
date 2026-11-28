-- Branch on controller input in the stock NES 8-4 fish room.
assert(emu and emu.nesl)
local job = dofile(assert(os.getenv('SMB1_E212_JOB')))
local r = memory.readbyte
local floor, max, min, abs = math.floor, math.max, math.min, math.abs
local rank_file = assert(io.open(job.ranks, 'rb'))
local distances = rank_file:read('*a')
rank_file:close()
local stride = (job.max_owed + 1) * 81 * 16
assert(#distances == (job.deadline - job.branch + 1) * stride * 2)

local function ram()
    local values = {}
    for address = 0, 2047 do values[#values + 1] = r(address) end
    return string.char(unpack(values))
end

local function hex(value)
    return (value:gsub('.', function(c) return string.format('%02x', string.byte(c)) end))
end

local function step(frame, mask)
    local input = assert(job.inputs[frame])
    if input[1] == 1 then emu.softreset()
    elseif input[1] == 2 then emu.poweron() end
    joypad.set(1, mask == nil and input[2] or mask)
    joypad.set(2, input[3])
    emu.frameadvance()
end

local function common()
    return r(0x075f) == 7 and r(0x075c) == 3 and r(0x0770) == 1 and r(0x0772) == 3
end

local function loaded()
    return r(0x0750) == 2 and r(0x0751) == 0
end

local function water()
    return common() and loaded() and r(0x074e) == 0 and r(0x000e) == 8
end

local function castle()
    return common() and r(0x074e) == 3
end

local function preserve(node, bytes)
    node.ram = bytes or ram()
    node.state = savestate.create()
    savestate.save(node.state)
    node.counter = emu.framecount()
    return node
end

local function restore(node, compare)
    savestate.load(node.state)
    assert(emu.framecount() == node.counter, 'Frame counter after restore')
    if compare then assert(ram() == node.ram, 'RAM after restore') end
end

local function signed(value)
    return value >= 128 and value - 256 or value
end

local function rank_distance(remaining, owed, speed, fraction)
    local offset = remaining * stride + (owed * 81 + speed + 40) * 16 + fraction
    local low, high = distances:byte(2 * offset + 1, 2 * offset + 2)
    return low + (high >= 128 and high - 256 or high) * 256
end

local function group(node)
    local grounded = node.motion == 0
    if node.loaded then
        if node.x < 3421 * 16 then return 11 end
        if node.recross then return 12 end
        if grounded then return 8 end
        return node.vy < 0 and 9 or 10
    end
    if node.recross then return 7 end
    if node.x < 3421 * 16 then
        if not grounded then return 3 end
        return node.y == 80 and 2 or 1
    end
    if grounded then return 4 end
    return node.vy < 0 and 5 or 6
end

local function observe(frame, path, parent)
    local node = {
        frame = frame, path = path, engine = r(0x000e),
        x = (r(0x006d) * 256 + r(0x0086)) * 16 + r(0x0400) / 16,
        y = r(0x00ce), speed = signed(r(0x0057)), vy = signed(r(0x009f)),
        cached = r(0x0700), motion = r(0x001d), force = r(0x0705),
        camera = r(0x071a) * 256 + r(0x071c), loaded = loaded(),
        pointer = r(0x0750), entrance = r(0x0751),
    }
    local pixel = floor(node.x / 16)
    node.peak = max(pixel, parent and parent.peak or pixel)
    node.recross = parent and (parent.recross or
        (parent.camera < 3345 and node.camera > parent.camera and pixel <= parent.peak)) or false
    node.phase = group(node)
    local owed = node.loaded and 0 or max(0, 3345 - node.camera)
    if owed > job.max_owed then owed = job.max_owed end
    local remaining = max(0, job.deadline - frame)
    local speed = max(-40, min(40, node.speed))
    local travel = rank_distance(remaining, owed, speed, node.x % 16)
    local toward = node.x + travel - 3404 * 16 - 15
    local approach_y = (node.loaded or pixel < 3421) and 80 or 128
    local height = abs(node.y - approach_y)
    local out_of_mouth = node.loaded and max(0, 3396 * 16 - node.x) or 0
    if travel == 30000 then
        node.score = 10000 + 24 * owed + max(0, node.x - 3457 * 16) + height
    else
        node.score = max(-32, toward) + height + out_of_mouth * 2
    end
    if node.loaded and node.motion == 0 and node.y == 128 and node.x < 3440 * 16 then
        node.score = node.score + 40
    end
    local fields = {}
    for index, address in ipairs(job.bucket_addresses) do fields[index] = r(address) end
    node.bucket = string.char(unpack(fields)) .. ':' .. tostring(node.recross and 0 or node.peak)
    return node
end

local function rank_order(a, b)
    if a.score ~= b.score then return a.score < b.score end
    if a.loaded ~= b.loaded then return a.loaded end
    if a.cached ~= b.cached then return a.cached > b.cached end
    return a.path < b.path
end

local function entry_order(a, b)
    if a.frame ~= b.frame then return a.frame < b.frame end
    if a.x ~= b.x then return a.x < b.x end
    return a.path < b.path
end

local function output(name, columns)
    local stream = assert(io.open(job.out .. '/' .. name, 'w'))
    stream:write(columns, '\n')
    return stream
end

local function values(node)
    return table.concat({node.frame, node.x / 16, node.y, node.speed, node.force,
        node.camera, node.pointer, node.entrance, node.phase, node.peak,
        node.recross and 1 or 0, node.score, hex(node.path)}, ',')
end

local columns = 'frame,x,y,speed,force,camera,pointer,entrance,phase,peak,recross,score,masks_hex'
local layers = output('layers.csv', 'frame,expansions,active,beam,recross,loaded,entries,best_score')
local paths = output('paths.csv', 'kind,rank,' .. columns)
local controls = output('controls.csv', 'anchor_id,pipe,water,compared_updates')
local entries = output('entries.csv', columns)

emu.loadrom(job.rom)
for frame = 1, job.branch do step(frame) end
local initial = preserve(observe(job.branch, '', nil))
assert(castle() and initial.engine == 8 and initial.x == 3348.25 * 16 and initial.camera == 3236)
local anchors = {}
for _, definition in ipairs(job.anchors) do
    restore(initial, true)
    local path, prior = '', initial
    local first_entry, ready
    local saved, active = {}, {}
    for frame = job.branch + 1, job.transition do
        local mask = definition.masks[frame]
        step(frame, mask)
        path = path .. string.char(mask)
        saved[frame] = ram()
        if frame <= job.last and not first_entry and castle() and r(0x00b5) == 1 then
            local node = observe(frame, path, prior)
            prior = node
            if node.engine == 8 then active[frame] = preserve(node, saved[frame]) end
        end
        if not first_entry and castle() and r(0x000e) == 3 then first_entry = frame end
        if not ready and water() then ready = frame end
    end
    if definition.id == 'stock' then assert(first_entry == 16549 and ready == 16719) end
    restore(initial, true)
    for frame = job.branch + 1, job.transition do
        step(frame, definition.masks[frame])
        assert(emu.framecount() == initial.counter + frame - job.branch)
        assert(ram() == saved[frame], 'Anchor repeat mismatch')
    end
    anchors[#anchors + 1] = active
    controls:write(definition.id, ',', first_entry or '', ',', ready or '', ',', job.transition - job.branch, '\n')
end
controls:close()

local beam, expanded, entry_count = {initial}, 0, 0
local water_entries = {}
for frame = job.branch + 1, job.last do
    local candidates = {}
    for _, parent in ipairs(beam) do
        for index, mask in ipairs(job.actions) do
            restore(parent, index == 1)
            step(frame, mask)
            expanded = expanded + 1
            assert(expanded <= job.maximum)
            local engine = r(0x000e)
            if (engine == 3 or engine == 8) and castle() and r(0x00b5) == 1 then
                local node = observe(frame, parent.path .. string.char(mask), parent)
                if engine == 3 then
                    entry_count = entry_count + 1
                    entries:write(values(node), '\n')
                    if node.loaded then water_entries[#water_entries + 1] = node end
                else
                    node.parent, node.mask = parent, mask
                    candidates[#candidates + 1] = node
                end
            end
        end
    end
    table.sort(candidates, rank_order)
    local next_beam, seen_paths, seen_buckets, seen_ram, phase_count = {}, {}, {}, {}, {}
    local function select(node, protected)
        if #next_beam == job.width or seen_paths[node.path] then return end
        if not protected then
            if seen_buckets[node.bucket] then return end
            restore(node.parent, false)
            step(frame, node.mask)
            local repeat_node = observe(frame, node.path, node.parent)
            assert(repeat_node.bucket == node.bucket and repeat_node.score == node.score)
            local bytes = ram()
            if seen_ram[bytes] then return end
            preserve(node, bytes)
            node.parent, node.mask = nil, nil
        end
        next_beam[#next_beam + 1] = node
        seen_paths[node.path], seen_buckets[node.bucket], seen_ram[node.ram] = true, true, true
        phase_count[node.phase] = (phase_count[node.phase] or 0) + 1
    end
    for _, anchor in ipairs(anchors) do
        if anchor[frame] then select(anchor[frame], true) end
    end
    local first_recross
    for _, node in ipairs(candidates) do
        if (phase_count[node.phase] or 0) < job.quota then select(node, false) end
        if node.recross and not first_recross then first_recross = node end
    end
    for _, node in ipairs(candidates) do select(node, false) end
    local recross, loaded_count = 0, 0
    for _, node in ipairs(next_beam) do
        if node.recross then recross = recross + 1 end
        if node.loaded then loaded_count = loaded_count + 1 end
    end
    if candidates[1] then paths:write('layer,1,', values(candidates[1]), '\n') end
    if first_recross then paths:write('recross,1,', values(first_recross), '\n') end
    layers:write(table.concat({frame, expanded, #candidates, #next_beam, recross, loaded_count,
        entry_count, candidates[1] and candidates[1].score or ''}, ','), '\n')
    layers:flush()
    entries:flush()
    beam = next_beam
    if #beam == 0 then break end
end
layers:close()
entries:close()

table.sort(water_entries, entry_order)
local replies = output('continuations.csv', 'rank,entry,water,x,recross')
local seen, selected, best = {}, 0, nil
for _, node in ipairs(water_entries) do
    if selected == job.keep then break end
    local signature = table.concat({node.frame, node.x, node.speed, node.force, node.recross and 1 or 0}, ':')
    if not seen[signature] then
        seen[signature] = true
        selected = selected + 1
        restore(initial, true)
        for frame = job.branch + 1, node.frame do step(frame, node.path:byte(frame - job.branch)) end
        assert(castle() and loaded() and r(0x000e) == 3)
        local resumed = observe(node.frame, node.path, nil)
        assert(resumed.x == node.x and resumed.camera == node.camera and resumed.speed == node.speed)
        local ready
        for frame = node.frame + 1, job.transition do
            step(frame)
            if not ready and water() then ready = frame end
        end
        if ready and (not best or ready < best) then best = ready end
        replies:write(selected, ',', node.frame, ',', ready or '', ',', node.x / 16, ',', node.recross and 1 or 0, '\n')
        paths:write('entry,', selected, ',', values(node), '\n')
    end
end
paths:close()
replies:close()
local complete = assert(io.open(job.out .. '/complete.txt', 'w'))
complete:write(expanded, '\n', entry_count, '\n', #water_entries, '\n', selected, '\n', best or 0, '\n')
complete:close()
