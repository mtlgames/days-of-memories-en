-- Debug warp and string viewer for Days of Memories (NDS). From a cold boot it drives the menus by the game's own
-- state bytes and lands on any scene by name. RE notes: docs/re/debug.md. Scene list and proofs: tools/debug/scenes.tsv.
--   emu.py ROM --out work/qa/warp --script tools/debug/warp.lua --var "SCENE='dom1Athena_L01'" --frames 1500 --sheet
-- Scene names:
--   a key of MENUS below           (title, select, name_entry_dom1, config_dom2, album_heroines_dom3, credits, ...)
--   <script>                       a /Script/*.mes name (domN...): new game in DoM N, its first script load becomes
--                                  that script
--   <script>@<hex offset>          the same, then jump to the text/choice record at that offset (any string id)
-- String viewer (--var VIEW=1, story scenes): walk every text and choice record of the script in file order through
--   the game's own box; VIEW_FROM / VIEW_TO (1-based record numbers) limit it. Each record logs
--   "VIEW <script> <n> <offset hex> <op> frame <f>" and is shot, once its page is fully drawn, as
--   v<n>_<offset>.png, its later pages (\H) as v<n>_<offset>_p<page>.png; "VIEW_DONE <script> <count>" ends the run
--   (L.stop). VIEW_WAIT: frames a choice menu is given (default 30).
-- scene_states.py regen passes SCENE_FLAG/SCENE_VAL (the byte proving the scene); each scene also checks its task
--   handler (PROOF below). Logs SCENE_OK/SCENE_FAIL on each flip. No cheats: nothing to pin in this game.
-- Lua 5.1 (DeSmuME): no //, no goto.

local function peek(a) return memory.readbyte(a) end
local function peek16(a) return memory.readword(a) end
local function peek32(a) return memory.readdword(a) end
local function poke(a, v) memory.writebyte(a, v) end
local function poke16(a, v) memory.writeword(a, v) end
local function poke32(a, v) memory.writedword(a, v) end

-- Game state (docs/re/debug.md)
local MAIN_TASK = 0x020284C8      -- scene task: +0 handler
local H_OV1, H_FIELD, H_EXTRA = 0x021C1D84, 0x021CA0B0, 0x021C69F0
local OV1_STATE = 0x020284E5      -- OV1 sequence: 3 opening, 5 title, 9 game select, 0x0C new-game menu, 0x10 name entry
local FIELD_STATE = 0x020284F0    -- OV3 field sequence: 2 running, 8 opens the map-move screen
local EXTRA_CAT, EXTRA_MODE = 0x020284E0, 0x020284E1  -- Extra: category 0 album 1 ending 2 sound, 0x64 main menu; mode 3 game list, 1 inside
local SCRIPT_TASK = 0x02028548    -- script VM task: +0 handler 0x021D5554, +0x14 script sub-struct, +0x24 PC, +0x2C id
local H_SCRIPT = 0x021D5554
local SCRIPT_PC, SCRIPT_ID = SCRIPT_TASK + 0x24, SCRIPT_TASK + 0x2C
local BRIGHT = 0x020289C8  -- s8 brightness shadow per screen (main, sub); -16 = black, copied to MASTER_BRIGHT
local NAME_TABLE = 0x021E2288     -- OV3: per game 341 char* script names, stride 0x554
local CLEAR_FLAGS = 0x02028D40    -- 3 words, one per game: non-zero shows the Extra button and unlocks its game
local GAME_BTN = { "t64,54", "t190,54", "t64,136" }       -- title game select
local EXTRA_GAME = { "t214,38", "t140,86", "t66,146" }     -- Extra game list
local EXTRA_CAT_BTN = { [0] = "t186,26", [1] = "t130,92", [2] = "t90,152" }

-- task handler present anywhere in the pool (0x02028388.., 0x40 per slot)
local function has_task(h)
  for a = 0x02028388, 0x02028A34, 0x40 do if peek32(a) == h then return true end end
  return false
end

-- Step sequencer: each step waits for cond() to hold `settle` frames, then queues its presses.
local steps, si, held = {}, 1, 0
local function step(cond, presses, settle) steps[#steps + 1] = { cond = cond, presses = presses, settle = settle or 20 } end
local function ov1(v) return function() return peek32(MAIN_TASK) == H_OV1 and peek(OV1_STATE) == v end end
local function run_steps()
  local s = steps[si]
  if not s or not L.route_done() then return end
  if s.cond() then held = held + 1 else held = 0 end
  if held >= s.settle then
    local ps = type(s.presses) == "function" and s.presses() or s.presses
    for _, p in ipairs(ps) do L.press(p[1], p[2]) end
    L.log(string.format("STEP %d frame %d", si, L.frame))
    si, held = si + 1, 0
  end
end
local function tap(spec, after) return { { spec, 6 }, { "-", after or 30 } } end

local unlock = false  -- poke the clear flags (Extra button, all three games in Extra)
local function to_title()
  step(ov1(3), tap("t128,150"), 120)  -- skip the opening
  step(ov1(5), {}, 30)
end
local function to_select()
  to_title()
  step(ov1(5), tap("t128,150"), 1)
  step(ov1(9), {}, 30)
end
local function to_newgame_menu(g)
  to_select()
  step(ov1(9), tap(GAME_BTN[g], 60), 1)
  -- the tap may only select the game (star): A enters it
  step(function() return ov1(9)() or ov1(0x0C)() end, function() return ov1(9)() and tap("A") or {} end, 20)
  step(ov1(0x0C), {}, 30)
end
local function to_name_entry(g)
  to_newgame_menu(g)
  step(ov1(0x0C), tap("A"), 1)
  step(ov1(0x10), {}, 40)
end
local function new_game(g)
  if FROM_CONFIRM then
    step(ov1(0x10), { { "LEFT", 6 }, { "-", 15 }, { "A", 6 }, { "-", 30 } }, 5)
    return
  end
  to_name_entry(g)
  step(ov1(0x10), { { "t28,184", 6 }, { "-", 60 }, { "t28,184", 6 }, { "-", 60 }, { "LEFT", 6 }, { "-", 15 }, { "A", 6 }, { "-", 30 } }, 1)
end
-- a text page is fully drawn and waits for input: text window task (handler 0x021D3928) +0x24 == 1
local function text_waiting()
  for a = 0x02028388, 0x02028A34, 0x40 do
    if peek32(a) == 0x021D3928 then return peek(a + 0x24) == 1 end
  end
  return false
end
-- field idle: the opening script waits on its first text box
local function script_idle()
  return peek32(MAIN_TASK) == H_FIELD and peek32(SCRIPT_TASK) == H_SCRIPT and peek(FIELD_STATE) == 2 and text_waiting()
end
local function to_field(g)
  new_game(g)
  step(script_idle, {}, 90)
end
local function to_extra()
  unlock = true
  to_select()
  step(ov1(9), tap("t190,136", 60), 1)
  step(function() return ov1(9)() or peek32(MAIN_TASK) == H_EXTRA end,
       function() return ov1(9)() and tap("A") or {} end, 20)
  step(function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_CAT) == 0x64 end, {}, 30)
end
local function extra_cat(cat)  -- from the Extra main menu to category cat's game list
  to_extra()
  step(function() return peek(EXTRA_CAT) == 0x64 end, tap(EXTRA_CAT_BTN[cat]), 1)
  step(function() return peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == cat end, {}, 30)
end

-- Story warp: once OV3 is in, point every script name of game g at the target, restore after the first load.
local story
local function script_names(g)
  local t = {}
  for i = 0, 340 do
    local p = peek32(NAME_TABLE + g * 0x554 + i * 4)
    local s = {}
    if p >= 0x021BF120 and p < 0x021EE4A0 then
      for k = 0, 40 do local c = peek(p + k); if c == 0 then break end; s[#s + 1] = string.char(c) end
    end
    t[i] = { p = p, name = table.concat(s) }
  end
  return t
end
-- Record walker (docs/re/text.md: op u16; text 0 / choice 1 size s16 at +2; other ops 12 bytes)
local function sub() return peek32(SCRIPT_TASK + 0x14) end
local function buf() return peek32(sub()) end
local function ip() return peek32(sub() + 0x0C) end
local function signed16(v) return v >= 0x8000 and v - 0x10000 or v end
local function signed32(v) return v >= 0x80000000 and v - 0x100000000 or v end
local function op29_rel(b, off)
  local r16 = signed16(peek16(b + off + 2))
  return r16 == 0 and signed32(peek32(b + off + 4)) or r16
end
local function records()
  local b, off, list = buf(), 0, {}
  while off < 0x40000 do
    local op = peek16(b + off)
    if op > 0x2C then break end
    local size = (op <= 1) and peek16(b + off + 2) or 12
    if size >= 0x8000 or size < 12 then break end
    if op <= 1 then list[#list + 1] = { off = off, op = op } end
    off = off + size
  end
  return list
end

local function story_frame()
  if story.lit then return end
  if story.done then
    -- "_2" scripts open with no fade-in (the game enters them with the screens lit): the fresh game left both
    -- brightness shadows at -16 (docs/re/debug.md), so light them once the first page waits
    if text_waiting() then
      if peek(BRIGHT) == 0xF0 and peek(BRIGHT + 1) == 0xF0 then poke(BRIGHT, 0); poke(BRIGHT + 1, 0); L.log("LIT " .. SCENE) end
      story.lit = true
    end
    return
  end
  local base = NAME_TABLE + story.g * 0x554
  if not story.armed then
    if peek32(SCRIPT_TASK) == H_SCRIPT then error("warp.lua: a script loaded before the warp armed") end
    if peek32(0x021BF120) ~= 0xE92D4070 then return end  -- OV3 not loaded yet
    local t = script_names(story.g)  -- the overlay arrives over several frames: retry until the name resolves
    for i = 0, 340 do if t[i].name == story.script .. ".mes" then story.id, story.ptr = i, t[i].p end end
    if not story.id then
      story.tries = (story.tries or 0) + 1
      if story.tries > 600 then error("warp.lua: no script " .. story.script .. " in game " .. story.g) end
      return
    end
    story.saved = t
    for i = 1, 340 do poke32(base + i * 4, story.ptr) end
    story.armed = true
    L.log(string.format("ARMED %s id %d frame %d", story.script, story.id, L.frame))
  elseif not story.loaded and peek32(SCRIPT_TASK) == H_SCRIPT and peek16(SCRIPT_ID) ~= 0 and peek16(SCRIPT_ID) ~= 0xFFFF then
    local first = peek16(SCRIPT_ID)
    for i = 1, 340 do poke32(base + i * 4, story.saved[i].p) end
    poke16(SCRIPT_ID, story.id)  -- the loaded file is the target: keep the id in step (saves, chains)
    story.loaded = true
    L.log(string.format("WARP %s (load of id %d replaced) frame %d", SCENE, first, L.frame))
  elseif story.loaded then
    -- a fresh game fails the story-flag tests most scripts open with and chains away: make each conditional before
    -- the first text fall through (its s16 at +8 is relative to the instruction: 12 = next op). The file is
    -- decompressed a few frames after the load starts: patch on the first frame its buffer exists.
    local s = peek32(SCRIPT_TASK + 0x14)
    local b = s ~= 0 and peek32(s) or 0
    if b == 0 then return end
    local recs = records()
    local last = #recs > 0 and recs[#recs].off or 0
    local off, prev = 0, nil
    while off < 0x400 do
      local op = peek16(b + off)
      if op <= 1 or op > 0x2C then break end
      if op == 2 or op == 3 then poke16(b + off + 8, 12) end
      -- a jump past the last text/choice is an exit; in VIEW=1 also skip lead-in jumps (e.g. dom2Festival +67 KB)
      if op == 0x29 and (VIEW or off + op29_rel(b, off) > last) then poke16(b + off + 2, 12) end
      -- "chain to another event" right after a test, or a lead-in exit (0x2B before record 1, e.g. dom1OP_0701_1): make it a no-op jump
      if (op == 0x20 and (prev == 2 or prev == 3)) or (VIEW and op == 0x2B) then poke16(b + off, 0x29); poke16(b + off + 2, 12) end
      prev = op
      off = off + 12
    end
    story.done = true
    L.log(string.format("PATCHED %s buf %08X pc %X frame %d", SCENE, b, peek32(SCRIPT_PC), L.frame))
  end
end

-- Jumps (records above)
-- the VM waits on a text/choice record; on A it adds that record's s16 size: patch it to land on target
local held_wait = 0  -- frames the current page has been fully drawn (drawn() below)
local function press_a() held_wait = 0; L.press("A", 6) end
local function jump_to(target)
  local pc = peek32(SCRIPT_PC)
  poke16(ip() + 2, (target - pc) % 0x10000)
  press_a()
end
local function at_record()
  local op = peek16(ip())
  return op <= 1 and ip() - buf() == peek32(SCRIPT_PC)
end

-- Viewer: VIEW=1 walks records, or a single @offset jump
local view
-- drawn: text_waiting() held 3 frames; choice menus have no such flag: give them VIEW_WAIT frames (default 30)
local function drawn(op)
  if op == 1 then
    held_wait = held_wait + 1
    return held_wait >= (VIEW_WAIT or 30)
  end
  held_wait = text_waiting() and held_wait + 1 or 0
  return held_wait >= 3
end
local function view_frame(n)
  local v = view
  if v.state == "start" then
    if not at_record() then v.idle = 0; return end
    v.idle = v.idle + 1
    if v.idle < 30 or not drawn(peek16(ip())) then return end
    v.list = records()
    if v.single then
      local tgt = v.single
      if tgt < 0 then
        -- Find the text/choice record immediately preceding op 0x28 (staff roll trigger)
        local b = buf()
        tgt = v.list[#v.list].off
        for i = 1, #v.list do
          local r = v.list[i]
          local sz = peek16(b + r.off + 2)
          if peek16(b + r.off + sz) == 0x28 then tgt = r.off; break end
        end
      end
      v.list = { { off = tgt, op = peek16(buf() + tgt) } }
      v.k, v.last = 1, 1
    else
      v.k = math.max(1, VIEW_FROM or 1)
      v.last = math.min(#v.list, VIEW_TO or #v.list)
      L.log(string.format("VIEW_START %s records %d from %d to %d", story.script, #v.list, v.k, v.last))
    end
    if v.k > v.last then L.log("VIEW_DONE " .. story.script .. " 0"); L.stop(); return end
    v.state, v.t0 = "jump", n
    if peek32(SCRIPT_PC) == v.list[v.k].off then v.state = "show"; v.t0 = n else jump_to(v.list[v.k].off) end
  elseif v.state == "jump" or v.state == "tail" then
    -- after a press: the record moved on (jump: to the target), or the same record shows its next page (\H)
    if not L.route_done() then return end
    local cur = v.list[v.k]
    local pc = peek32(SCRIPT_PC)
    if v.state == "jump" and pc == cur.off then v.state, v.t0, v.page, v.wait = "show", n, 1, 0; return end
    local prev = v.state == "jump" and v.list[v.k - 1] or cur
    if prev and pc == prev.off and peek32(SCRIPT_TASK) == H_SCRIPT and drawn(prev.op) then  -- a further page
      v.page = (v.page or 1) + 1
      local k = v.state == "jump" and v.k - 1 or v.k
      L.shot(string.format("v%04d_%05X_p%d.png", k, prev.off, v.page))
      if v.page > 20 then error(string.format("warp.lua: viewer stuck on %X", prev.off)) end
      v.t0, v.tries = n, 0
      if v.state == "jump" then jump_to(cur.off) else press_a() end
      return
    end
    if v.state == "tail" and (pc ~= cur.off or peek32(SCRIPT_TASK) ~= H_SCRIPT) then
      L.log(string.format("VIEW_DONE %s %d", story.script, v.last - (VIEW_FROM or 1) + 1)); L.stop(); return
    end
    if n - v.t0 > 450 then  -- the press was eaten (box still opening or long page typing): press again
      v.tries = (v.tries or 0) + 1
      if v.tries > 5 then error(string.format("warp.lua: viewer stuck before %X (pc %X)", cur.off, pc)) end
      v.t0 = n
      if v.state == "jump" then jump_to(cur.off) else press_a() end
    end
  elseif v.state == "show" then
    local r = v.list[v.k]
    if not drawn(r.op) and n - v.t0 < 900 then return end
    if n - v.t0 < 4 or not L.route_done() then return end
    if v.single then
      if not v.logged then L.log(string.format("JUMP %s %X frame %d", story.script, r.off, n)); v.logged = true end
      if v.press_until and not v.press_until() and n % 40 == 0 then L.press("A", 6) end  -- play on (credits)
      return
    end
    L.shot(string.format("v%04d_%05X.png", v.k, r.off))
    L.log(string.format("VIEW %s %d %X %d frame %d", story.script, v.k, r.off, r.op, n))
    L.log(string.format("TEXT %08X %s#%d", (story.g + 1) * 0x1000000 + story.id * 0x1000 + v.k, story.script, v.k))
    if r.op == 0 then
      local sp = peek16(buf() + r.off + 6)
      if sp < 512 then L.log(string.format("TEXT %08X namelist1@%03d", 0x04000000 + sp, sp)) end
    end
    v.page, v.t0 = 1, n
    if v.k >= v.last then v.state = "tail"; press_a(); return end
    v.k, v.state, v.tries = v.k + 1, "jump", 0
    jump_to(v.list[v.k].off)
  end
end

-- Menu scenes: steps, then the proof (task handler or state) checked with the scenes.tsv byte
local MENUS, PROOF = {}, {}
MENUS.opening = function() step(ov1(3), {}, 60) end
PROOF.opening = function() return peek32(MAIN_TASK) == H_OV1 end
MENUS.title = to_title
MENUS.select = to_select
MENUS.select_extra = function() unlock = true; to_select() end
for g = 1, 3 do
  local d = "_dom" .. g
  MENUS["newgame_menu" .. d] = function() to_newgame_menu(g) end
  PROOF["newgame_menu" .. d] = function() return peek(0x02028D1B) == g - 1 end
  MENUS["name_entry" .. d] = function() to_name_entry(g) end
  PROOF["name_entry" .. d] = PROOF["newgame_menu" .. d]
  MENUS["name_given" .. d] = function()
    to_name_entry(g); step(ov1(0x10), tap("t28,184", 60), 1)
  end
  PROOF["name_given" .. d] = function() return PROOF["newgame_menu" .. d]() and peek(0x020285DA) == 0 end  -- no dialog
  MENUS["name_confirm" .. d] = function()
    to_name_entry(g); step(ov1(0x10), { { "t28,184", 6 }, { "-", 60 }, { "t28,184", 6 }, { "-", 60 } }, 1)
  end
  PROOF["name_confirm" .. d] = PROOF["newgame_menu" .. d]
  MENUS["field" .. d] = function() to_field(g) end
  PROOF["field" .. d] = function() return peek(0x02028D1B) == g - 1 and script_idle() end
  MENUS["config" .. d] = function() to_field(g); step(script_idle, tap("START", 60), 1) end
  PROOF["config" .. d] = function() return has_task(0x0201C3F4) end
  MENUS["save" .. d] = function() MENUS["config" .. d](); step(function() return has_task(0x0201C3F4) end, tap("t130,48", 90), 30) end
  PROOF["save" .. d] = function() return has_task(0x02020DD0) end
  MENUS["load" .. d] = function() MENUS["config" .. d](); step(function() return has_task(0x0201C3F4) end, tap("t130,82", 90), 30) end
  PROOF["load" .. d] = function() return has_task(0x02020FD4) end
  MENUS["msgspeed" .. d] = function() MENUS["config" .. d](); step(function() return has_task(0x0201C3F4) end, tap("t130,118", 90), 30) end
  PROOF["msgspeed" .. d] = function() return has_task(0x0201D138) end
  MENUS["backlog" .. d] = function() to_field(g); step(script_idle, tap("t14,180", 90), 1) end
  MENUS["mapmove" .. d] = function()
    to_field(g)
    step(script_idle, {}, 1)
    step(function() return true end, function() poke(FIELD_STATE, 8); return { { "-", 60 } } end, 1)
  end
  PROOF["mapmove" .. d] = function() return has_task(0x021D7B8C) end
  MENUS["album_heroines" .. d] = function()
    extra_cat(0); step(function() return peek(EXTRA_MODE) == 3 end, tap(EXTRA_GAME[g], 90), 1)
  end
  PROOF["album_heroines" .. d] = function() return has_task(0x021BFE8C) end
  MENUS["album_cgs" .. d] = function()
    MENUS["album_heroines" .. d](); step(function() return has_task(0x021BFE8C) end, tap("t44,28", 90), 60)
  end
  PROOF["album_cgs" .. d] = function() return has_task(0x021C0C88) end
  MENUS["ending_list" .. d] = function()
    extra_cat(1); step(function() return peek(EXTRA_MODE) == 3 end, tap(EXTRA_GAME[g], 120), 1)
  end
  PROOF["ending_list" .. d] = function() return has_task(0x021C415C) end
  MENUS["sound_list" .. d] = function()
    extra_cat(2); step(function() return peek(EXTRA_MODE) == 3 end, tap(EXTRA_GAME[g], 120), 1)
  end
  PROOF["sound_list" .. d] = function() return has_task(0x021C5790) end
  PROOF["backlog" .. d] = function() return peek32(MAIN_TASK) == H_FIELD and not has_task(0x021C2C34) end
end
MENUS.extra_album = function() extra_cat(0) end
PROOF.extra_album = function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == 0 end
MENUS.extra_menu = to_extra
PROOF.extra_menu = function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_CAT) == 0x64 end
MENUS.extra_ending = function() extra_cat(1) end
PROOF.extra_ending = function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == 1 end
MENUS.extra_sound = function() extra_cat(2) end
PROOF.extra_sound = function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == 2 end

local warped = SCENE == nil or SCENE == ""
local proof = function() return true end
if not warped then
  local script, g, at = SCENE:match("^(dom(%d)[%w_]+)@?(%x*)$")
  if g then
    story = { g = tonumber(g) - 1, script = script }
    new_game(tonumber(g))
    if at ~= "" then view = { state = "start", idle = 0, single = tonumber(at, 16) }
    elseif VIEW then view = { state = "start", idle = 0 } end
    proof = function() return story.done and (not view or not view.single or peek32(SCRIPT_PC) == view.single) end
  elseif SCENE == "credits" then  -- the staff roll (OV2 task 0x021C1C5C) after Athena's DoM1 ending: its last lines, then A
    story = { g = 0, script = "dom1Athena_ending1" }
    new_game(1)
    local function rolling() return peek32(MAIN_TASK) == 0x021C1C5C end
    view = { state = "start", idle = 0, single = -1, press_until = rolling }
    proof = rolling
  elseif MENUS[SCENE] then
    MENUS[SCENE]()
    proof = PROOF[SCENE] or proof
  else
    error("warp.lua: no scene " .. tostring(SCENE))
  end
end

local last
L.on_frame(function(n)
  if unlock then
    for i = 0, 2 do poke32(CLEAR_FLAGS + 4 * i, 0xFFFFFFFF) end
    if peek32(MAIN_TASK) == H_EXTRA then for i = 3, 11 do poke32(CLEAR_FLAGS + 4 * i, 0xFFFFFFFF) end end
  end
  run_steps()
  if story then story_frame() end
  if view and story and story.done then view_frame(n) end
  if SCENE_FLAG then
    local ok = si > #steps and peek(SCENE_FLAG) == SCENE_VAL and proof()
    if ok ~= last then
      L.log((ok and "SCENE_OK " or "SCENE_FAIL ") .. (SCENE or "-") .. " frame " .. n)
      last = ok
    end
  end
end)
