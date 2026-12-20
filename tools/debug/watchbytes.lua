-- Log value changes of RAM bytes/words each frame: --var "WATCHB={0x020284E5}" --var "WATCHH={0x02028574}"
local last = {}
local function chk(n, a, v, w)
  local k = w .. a
  if last[k] ~= v then L.log(string.format("%d %08X=%X", n, a, v)); last[k] = v end
end
L.on_frame(function(n)
  for _, a in ipairs(WATCHB or {}) do chk(n, a, memory.readbyte(a), "b") end
  for _, a in ipairs(WATCHH or {}) do chk(n, a, memory.readword(a), "h") end
  for _, a in ipairs(WATCHW or {}) do chk(n, a, memory.readdword(a), "w") end
end)
