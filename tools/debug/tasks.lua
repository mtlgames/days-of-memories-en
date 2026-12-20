-- Log the game's active task handlers whenever the set changes (task pool 0x02028388.., 0x40 per slot, +0 handler).
-- Handlers name screens: docs/re/debug.md. Use with a route and --shot-every to label them.
local last = ""
L.on_frame(function(n)
  local hs = {}
  for a = 0x02028388, 0x02028A34, 0x40 do
    local h = memory.readdword(a)
    if h >= 0x02000000 and h < 0x02400000 and h ~= 0x020014AC and h ~= 0x02001DC8 then hs[#hs + 1] = string.format("%08X", h) end
  end
  local s = table.concat(hs, " ") .. string.format(" | s1D=%02X", memory.readbyte(0x020284E5))
  if s ~= last then L.log(n .. " " .. s); last = s end
end)
