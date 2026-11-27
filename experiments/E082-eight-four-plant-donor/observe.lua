-- Original-start FCEUX playback with read-only CPU and RAM callbacks.
local out = assert(os.getenv('SMB1_E082_OUT'))
local first = assert(tonumber(os.getenv('SMB1_E082_FIRST')))
local last = assert(tonumber(os.getenv('SMB1_E082_LAST')))
assert(rom.gethash('md5'):lower() == '8e3630186e35d477231bf8fd50e54cdd')
emu.setreadonly(true)
emu.speedmode('maximum')

local read = memory.readbyte
local fields = {
  {'world', 0x75f}, {'level', 0x75c}, {'mode', 0x770}, {'task', 0x772},
  {'engine', 0x00e}, {'state', 0x01d}, {'area_pointer', 0x750}, {'entrance', 0x751},
  {'x_page', 0x06d}, {'x', 0x086}, {'x_sub', 0x400}, {'speed', 0x057},
  {'y', 0x0ce}, {'y_speed', 0x09f}, {'camera_page', 0x71a}, {'camera_x', 0x71c},
  {'parser_page', 0x725}, {'parser_column', 0x726}, {'parser_task', 0x71f},
  {'enemy_offset', 0x739}, {'saved_pad', 0x6fc}, {'collision', 0x490},
}
for slot = 0, 5 do
  for _, field in ipairs({
    {'flag', 0x00f}, {'id', 0x016}, {'state', 0x01e}, {'page', 0x06e},
    {'x', 0x087}, {'y', 0x0cf}, {'y_high', 0x0b6}, {'y_speed', 0x0a0},
  }) do
    fields[#fields + 1] = {field[1] .. slot, field[2] + slot}
  end
end

local trace = assert(io.open(out .. '/trace.csv', 'w'))
local events = assert(io.open(out .. '/events.csv', 'w'))
local function header(file, prefix)
  local cells = {prefix}
  for _, field in ipairs(fields) do cells[#cells + 1] = field[1] end
  file:write(table.concat(cells, ',') .. '\n')
end
local function snapshot(file, prefix)
  local cells = {prefix}
  for _, field in ipairs(fields) do cells[#cells + 1] = read(field[2]) end
  file:write(table.concat(cells, ',') .. '\n')
end
header(trace, 'frame')
header(events, 'frame,site,cpu_x,carry')

local function observe_event(site, plants_only)
  local frame = emu.framecount()
  if frame < first or frame > last or read(0x75f) ~= 7 or read(0x75c) ~= 3 then return end
  local slot = memory.getregister('x')
  if plants_only and read(0x016 + slot) ~= 13 then return end
  local carry = memory.getregister('p') % 2
  snapshot(events, table.concat({frame, site, slot, carry}, ','))
end

memory.registerexec(0x9902, function() observe_event('pipe_slot_return', false) end)
memory.registerexec(0xc787, function() observe_event('plant_init', true) end)
memory.registerexec(0xc998, function() observe_event('plant_erase', true) end)
emu.registerafter(function()
  local frame = emu.framecount()
  if frame >= first and frame <= last then snapshot(trace, frame) end
end)
while emu.framecount() < last do emu.frameadvance() end
trace:close()
events:close()
local done = assert(io.open(out .. '/complete.txt', 'w'))
done:write('ok\n')
done:close()
emu.exit()
