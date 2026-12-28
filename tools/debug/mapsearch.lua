-- Play city-map searches (script op 0x1F) with real input, after warp.lua has warped to the script. The VM reloads
-- the script after the map and resumes at the offset op 0x1F saved in 0x02028D22 (issue #1, docs/re/text.md).
--   emu.py ROM --out DIR --script tools/debug/warp.lua --script tools/debug/mapsearch.lua --frames 9000
--     --var "SCENE='dom1Athena_O0730_2@300'" --var "VARS={[5]=30,[6]=2,[9]=0}" --var "ORDER={2,3,4,5,7,8,6}"
-- ORDER: map cursor (1..8; script variable 8 gets cursor - 1) to pick on each map in turn, the last one repeated;
-- without it, the first place the cursor reaches. DoM1's summer map offers 2..8 only.
-- VARS: game variables to set first; the reload picks the script by 5 = day, 6 = time slot, 9 = heroine, 8 = place.
-- LOCK=1: instead of VARS, point every script name at this script for the reload (its real date is unknown).
-- MAXTEXT=n: stop n text records after the first resume. Without it the run goes on to the staff roll.
-- Logs MAP, PICK, RESUME (got / want = the op after 0x1F), TEXT_AT, SCRIPT (chained), BADOP (the VM reads data as
-- code), and ends with MAPSEARCH_DONE, CREDITS or STUCK. Lua 5.1 (DeSmuME).
local function p8(a) return memory.readbyte(a) end
local function p16(a) return memory.readword(a) end
local function p32(a) return memory.readdword(a) end
local VM, H_VM, H_MAP, H_TEXT, H_ROLL = 0x02028548, 0x021D5554, 0x021D7B8C, 0x021D3928, 0x021C1C5C
local NAMES, GAME_ID, RESUME, GVARS = 0x021E2288, 0x02028D1B, 0x02028D22, 0x02028DAC
local KEYS = { "RIGHT", "DOWN", "LEFT", "DOWN", "RIGHT", "UP" }
local at = SCENE:match("@(%x+)")
at = at and tonumber(at, 16)
local ready, held, maps, texts, nextpress, tries, bad, still = false, 0, 0, 0, 0, 0, 0, 0
local want, id, lastpc, inmap, resumed

local function task(h)
  for a = 0x02028388, 0x02028A34, 0x40 do if p32(a) == h then return a end end
end
local function finish(word, n)
  L.log(string.format("%s frame %d id %X pc %X", word, n, id or 0, p32(VM + 0x24)))
  L.shot("end.png")
  L.stop()
end

L.on_frame(function(n)
  VM = task(H_VM) or VM  -- the task gets another slot after the map
  local vm, pc = p32(VM) == H_VM, p32(VM + 0x24)
  local t = task(H_TEXT)
  local waits = t and p8(t + 0x24) == 1
  if not ready then
    held = (vm and waits and (not at or pc == at)) and held + 1 or 0
    if held < 120 then return end  -- warp.lua's own jump is over by then
    ready, id = true, p16(VM + 0x2C)
    for k, v in pairs(VARS or {}) do memory.writedword(GVARS + 4 * k, v) end
  end
  if p32(0x020284C8) == H_ROLL then finish("CREDITS", n); return end

  local m = task(H_MAP)
  if m then
    still = 0
    if not inmap then
      inmap, tries, maps = true, 0, maps + 1
      L.log(string.format("MAP %d frame %d resume %X", maps, n, p16(RESUME)))
      if LOCK then
        local base = NAMES + p8(GAME_ID) * 0x554
        local ptr = p32(base + id * 4)
        for i = 1, 340 do memory.writedword(base + i * 4, ptr) end
      end
    end
    local cur = p8(m + 0x28)
    local goal = ORDER and ORDER[math.min(maps, #ORDER)] or (cur > 0 and cur)
    if p8(m + 0x20) == 9 and n >= nextpress and L.route_done() then
      if p8(m + 0x28) == goal then
        if tries >= 0 then
          L.shot(string.format("map%d.png", maps))
          L.log(string.format("PICK %d cursor %d", maps, goal))
          tries = -1
        end
        L.press("A", 6)
        nextpress = n + 120
      elseif tries > 90 then
        finish("STUCK map", n)
      else
        L.press(KEYS[math.floor(tries / 3) % #KEYS + 1], 6)
        tries, nextpress = tries + 1, n + 14
      end
    end
    return
  end
  if inmap then inmap, resumed = false, true end
  if not vm then still = still + 1; if still > 1500 then finish("STUCK no script", n) end; return end
  local s = p32(VM + 0x14)
  local ip = s ~= 0 and p32(s + 0x0C) or 0
  if ip == 0 then return end
  local op, nid = p16(ip), p16(VM + 0x2C)
  if op == 0x1F then want = pc + 12 end
  if nid ~= id then L.log(string.format("SCRIPT %X -> %X frame %d", id, nid, n)); id = nid end
  if resumed and p16(RESUME) == 0 then
    L.log(string.format("RESUME %s got %X want %X", pc == want and "ok" or "BAD", pc, want or 0))
    resumed = false
  end
  if op > 0x2C and pc ~= lastpc and bad < 5 then bad = bad + 1; L.log(string.format("BADOP %04X at %X", op, pc)) end
  still = pc == lastpc and still + 1 or 0
  if still > 1500 then finish("STUCK", n); return end
  if op == 0 and pc ~= lastpc then
    if maps > 0 then texts = texts + 1 end
    L.log(string.format("TEXT_AT %X %X frame %d", nid, pc, n))
  end
  if op == 0 and maps > 0 and texts <= 2 and waits and still == 200 then L.shot(string.format("after%d.png", texts)) end
  lastpc = pc
  if MAXTEXT and texts > MAXTEXT then finish("MAPSEARCH_DONE", n); return end
  -- the first two pages after a map are left to finish drawing for their shot
  if n >= nextpress and L.route_done() and (op <= 1 or op > 0x2C) and (maps == 0 or texts > 2 or still > 210) then
    L.press("A", 4)
    nextpress = n + 10
  end
end)
