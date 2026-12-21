-- Phase-8 extended graphics, root-text coverage, and stress-save tour script for Days of Memories (NDS).
-- Driven by tools/qa_extras.py. Variables:
--   MODE = 'banners' | 'heroines' | 'endings' | 'sounds' | 'credits' | 'name_tabs' | 'mapmove_states'
--        | 'afterward_hud' | 'stress'
--   GAME = 1 | 2 | 3 (default 1)
--   LOG_ROOT = 1 (with --debugger: hook ARM9 GetMesString 0x0201DF30 to log TEXT <hex> for root .mes coverage)
--   SIGS_LUA = path to generated root .mes signature table (optional when LOG_ROOT=1)
-- Lua 5.1 (DeSmuME): no //, no goto.

local function peek(a) return memory.readbyte(a) end
local function peek16(a) return memory.readword(a) end
local function peek32(a) return memory.readdword(a) end
local function poke(a, v) memory.writebyte(a, v) end
local function poke16(a, v) memory.writeword(a, v) end
local function poke32(a, v) memory.writedword(a, v) end

local MAIN_TASK = 0x020284C8
local H_OV1, H_FIELD, H_EXTRA, H_CREDITS = 0x021C1D84, 0x021CA0B0, 0x021C69F0, 0x021C1C5C
local OV1_STATE = 0x020284E5
local FIELD_STATE = 0x020284F0
local EXTRA_CAT, EXTRA_MODE = 0x020284E0, 0x020284E1
local SCRIPT_TASK = 0x02028548
local H_SCRIPT = 0x021D5554
local SCRIPT_PC, SCRIPT_ID = SCRIPT_TASK + 0x24, SCRIPT_TASK + 0x2C
local BRIGHT = 0x020289C8
local NAME_TABLE = 0x021E2288
local CLEAR_FLAGS = 0x02028D40
local GAME_BTN = { "t64,54", "t190,54", "t64,136" }
local EXTRA_GAME = { "t214,38", "t140,86", "t66,146" }
local EXTRA_CAT_BTN = { [0] = "t186,26", [1] = "t130,92", [2] = "t90,152" }

local G = GAME or 1
local unlock_all = false
local unlock_min = false

local function find_task(h)
  for a = 0x02028388, 0x02028A34, 0x40 do if peek32(a) == h then return a end end
  return nil
end
local function has_task(h) return find_task(h) ~= nil end
local function text_waiting()
  local a = find_task(0x021D3928)
  return a ~= nil and peek(a + 0x24) == 1
end
local function script_idle()
  return peek32(MAIN_TASK) == H_FIELD and peek32(SCRIPT_TASK) == H_SCRIPT and peek(FIELD_STATE) == 2 and text_waiting()
end

-- Optional GetMesString (0x0201DF30) + DrawText (0x0201DFD8) hooks for real runtime root .mes coverage
if LOG_ROOT == 1 and SIGS_LUA then
  local sigs = dofile(SIGS_LUA)
  local logged = {}
  local function match_and_log(buf, idx)
    if buf < 0x02000000 or buf >= 0x02400000 or idx >= 512 then return end
    local w0, w24 = peek32(buf), peek32(buf + 24)
    for _, s in ipairs(sigs) do
      if s.w0 == w0 and (s.w24 == nil or s.w24 == w24) then
        if s.w52 == nil or peek32(buf + 52) == s.w52 then
          local code = s.tag * 0x1000000 + idx
          if not logged[code] then
            logged[code] = true
            L.log(string.format("TEXT %08X %s@%03d", code, s.name, idx))
          end
          return
        end
      end
    end
  end
  L.on_exec(0x0201DF30, function()
    match_and_log(memory.getregister("arm9.r0"), memory.getregister("arm9.r1"))
  end)
  -- Single-entry / index-0 root strings (nameinput@000, extraopen@000, strindex@000, saveload@000) are often passed
  -- straight to DrawText(buf, ...) without calling GetMesString(buf, 0).
  L.on_exec(0x0201DFD8, function()
    match_and_log(memory.getregister("arm9.r0"), 0)
  end)
end

-- Step sequencer
local steps, si, held = {}, 1, 0
local function step(cond, action, settle)
  steps[#steps + 1] = { cond = cond, action = action, settle = settle or 20 }
end
local function ov1(v) return function() return peek32(MAIN_TASK) == H_OV1 and peek(OV1_STATE) == v end end
local function tap(spec, after) return { { spec, 6 }, { "-", after or 30 } } end
local function always() return true end
local function shot(name, wait)
  step(always, function() L.shot(name); return { { "-", wait or 4 } } end, 2)
end
local function press_then_shot(spec, name, wait)
  step(always, tap(spec, wait or 40), 2)
  shot(name)
end

local function to_title()
  step(ov1(3), tap("t128,150"), 120)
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
  step(function() return ov1(9)() or ov1(0x0C)() end, function() return ov1(9)() and tap("A") or {} end, 20)
  step(ov1(0x0C), {}, 30)
end
local function to_name_entry(g)
  to_newgame_menu(g)
  step(ov1(0x0C), tap("A"), 1)
  step(ov1(0x10), {}, 40)
end
local function new_game(g)
  to_name_entry(g)
  step(ov1(0x10), { { "t28,184", 6 }, { "-", 60 }, { "t28,184", 6 }, { "-", 60 }, { "LEFT", 6 }, { "-", 15 }, { "A", 6 }, { "-", 30 } }, 1)
end
local function to_field(g)
  new_game(g)
  step(script_idle, {}, 60)
end
local function to_extra()
  unlock_all = true
  to_select()
  step(ov1(9), tap("t190,136", 60), 1)
  step(function() return ov1(9)() or peek32(MAIN_TASK) == H_EXTRA end,
       function() return ov1(9)() and tap("A") or {} end, 20)
  step(function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_CAT) == 0x64 end, {}, 30)
end
local function extra_cat(cat)
  to_extra()
  step(function() return peek(EXTRA_CAT) == 0x64 end, tap(EXTRA_CAT_BTN[cat]), 1)
  step(function() return peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == cat end, {}, 30)
end

-- Story warp helper (for credits and afterward_hud)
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
    if text_waiting() then
      if peek(BRIGHT) == 0xF0 and peek(BRIGHT + 1) == 0xF0 then poke(BRIGHT, 0); poke(BRIGHT + 1, 0) end
      story.lit = true
    end
    return
  end
  local base = NAME_TABLE + story.g * 0x554
  if not story.armed then
    if peek32(0x021BF120) ~= 0xE92D4070 then return end
    local t = script_names(story.g)
    for i = 0, 340 do if t[i].name == story.script .. ".mes" then story.id, story.ptr = i, t[i].p end end
    if not story.id then return end
    story.saved = t
    for i = 1, 340 do poke32(base + i * 4, story.ptr) end
    story.armed = true
  elseif not story.loaded and peek32(SCRIPT_TASK) == H_SCRIPT and peek16(SCRIPT_ID) ~= 0 and peek16(SCRIPT_ID) ~= 0xFFFF then
    for i = 1, 340 do poke32(base + i * 4, story.saved[i].p) end
    poke16(SCRIPT_ID, story.id)
    story.loaded = true
  elseif story.loaded then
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
      if op == 0x29 and off + op29_rel(b, off) > last then poke16(b + off + 2, 12) end
      if op == 0x20 and (prev == 2 or prev == 3) then poke16(b + off, 0x29); poke16(b + off + 2, 12) end
      prev = op
      off = off + 12
    end
    story.done = true
  end
end

-- Mode definitions
local BANNER_IDS = {
  [1] = { 1,2,3,4,5,6,7,8, 10,11,12,13,14,15,16,17,18,19,20,21,22,23,24,25,26,27,28,29,30,31, 99 },
  [2] = { 1,2,3,4,5, 7,8,9,10,11,12,13,14,15,16,17,18,19,20, 99 },
  [3] = { 1,2,3,4,5,6,7,8,9,10,11,12,13,14,15, 99 },
}

local credits_mode = false
local credits_state = nil

if MODE == "banners" then
  to_field(G)
  for _, bid in ipairs(BANNER_IDS[G]) do
    step(always, function()
      local hud = find_task(0x021C2C34)
      if hud then poke16(0x02028DD4, bid); poke(hud + 0x1D, bid); poke(hud + 0x1C, 1) end
      return { { "-", 22 } }
    end, 1)
    shot(string.format("b_%02d.png", bid), 2)
  end
  step(always, function() L.log("EXTRA_DONE banners"); L.stop(); return {} end, 2)

elseif MODE == "heroines" then
  extra_cat(0)
  step(function() return peek(EXTRA_MODE) == 3 end, tap(EXTRA_GAME[G], 90), 1)
  step(function() return has_task(0x021BFE8C) end, {}, 70)
  shot("h_0.png")
  -- 3x3 grid: 8 heroines (slots 0..7); visit 0 -> 1 -> 2 -> 5 -> 4 -> 3 -> 6 -> 7
  local moves = { {"RIGHT", 1}, {"RIGHT", 2}, {"DOWN", 5}, {"LEFT", 4}, {"LEFT", 3}, {"DOWN", 6}, {"RIGHT", 7} }
  for _, m in ipairs(moves) do
    press_then_shot(m[1], string.format("h_%d.png", m[2]), 35)
  end
  step(always, function() L.log("EXTRA_DONE heroines"); L.stop(); return {} end, 2)

elseif MODE == "endings" then
  extra_cat(1)
  step(function() return peek(EXTRA_MODE) == 3 end, tap(EXTRA_GAME[G], 120), 1)
  step(function() return has_task(0x021C415C) end, {}, 70)
  local pages = (G == 1) and 5 or 4
  shot("p_1.png")
  for p = 2, pages do
    press_then_shot("R", string.format("p_%d.png", p), 45)
  end
  step(always, function() L.log("EXTRA_DONE endings"); L.stop(); return {} end, 2)

elseif MODE == "sounds" then
  extra_cat(2)
  step(function() return peek(EXTRA_MODE) == 3 end, tap(EXTRA_GAME[G], 120), 1)
  step(function() return has_task(0x021C5790) end, {}, 70)
  shot("p_1.png")
  press_then_shot("R", "p_2.png", 45)
  step(always, function() L.log("EXTRA_DONE sounds"); L.stop(); return {} end, 2)

elseif MODE == "name_tabs" then
  to_name_entry(G)
  shot("s_0_az.png")
  press_then_shot("t66,32", "s_1_kana.png", 45)
  step(always, tap("t192,32", 30), 2)
  press_then_shot("t28,184", "s_2_given.png", 60)
  press_then_shot("t28,184", "s_3_confirm.png", 60)
  step(always, function() L.log("EXTRA_DONE name_tabs"); L.stop(); return {} end, 2)

elseif MODE == "mapmove_states" then
  to_field(G)
  step(always, function() poke(FIELD_STATE, 8); return { { "-", 60 } } end, 1)
  step(function() return has_task(0x021D7B8C) end, {}, 30)
  shot("m_0.png")
  press_then_shot("DOWN", "m_1.png", 30)
  press_then_shot("RIGHT", "m_2.png", 30)
  step(always, function() L.log("EXTRA_DONE mapmove_states"); L.stop(); return {} end, 2)

elseif MODE == "afterward_hud" then
  story = { g = 0, script = "dom1Athena_ending1" }
  new_game(1)
  step(function() return story.lit and text_waiting() end, {}, 40)
  shot("s_0_afterward.png")
  step(always, function() L.log("EXTRA_DONE afterward_hud"); L.stop(); return {} end, 2)

elseif MODE == "credits_bad" then
  story = { g = 0, script = "dom1Athena_ending2" }
  new_game(1)
  credits_mode = true
  credits_state = { phase = "wait", n = 0, last_shot = 0 }

elseif MODE == "credits" then
  local scripts = { [1] = "dom1Athena_ending1", [2] = "dom2Athena_ending1", [3] = "dom3Iroha_ending1" }
  story = { g = G - 1, script = scripts[G] }
  new_game(G)
  credits_mode = true
  credits_state = { phase = "wait", n = 0, last_shot = 0 }

elseif MODE == "credits_orochi" then
  -- dom2Orochi_X02 triggers op 0x24 (orochiendroll@030..@040) across the script, then op 0x23 -> extraopen@000
  story = { g = 1, script = "dom2Orochi_X02" }
  new_game(2)
  credits_mode = "orochi"
  credits_state = { phase = "play_orochi", n = 0, last_shot = 0 }

elseif MODE == "locked_sounds" then
  unlock_min = true
  to_select()
  step(ov1(9), tap("t190,136", 60), 1)
  step(function() return ov1(9)() or peek32(MAIN_TASK) == H_EXTRA end,
       function() return ov1(9)() and tap("A") or {} end, 20)
  step(function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_CAT) == 0x64 end, tap(EXTRA_CAT_BTN[2]), 20)
  step(function() return peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == 2 end, tap(EXTRA_GAME[G], 120), 20)
  step(function() return has_task(0x021C5790) end, {}, 60)
  shot("lk_1_sounds.png")
  step(always, function() L.log("EXTRA_DONE locked_sounds"); L.stop(); return {} end, 2)

elseif MODE == "locked_extra" then
  -- Unlock only game bit 0 (1 ending) and leave sound flags = 0 so "???????" placeholders render in Ending & Sound lists
  unlock_min = true
  to_select()
  step(ov1(9), tap("t190,136", 60), 1)
  step(function() return ov1(9)() or peek32(MAIN_TASK) == H_EXTRA end,
       function() return ov1(9)() and tap("A") or {} end, 20)
  step(function() return peek32(MAIN_TASK) == H_EXTRA and peek(EXTRA_CAT) == 0x64 end, tap(EXTRA_CAT_BTN[1]), 20)
  step(function() return peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == 1 end, tap(EXTRA_GAME[G], 120), 20)
  step(function() return has_task(0x021C415C) end, {}, 60)
  shot("lk_0_endings.png")
  step(always, tap("B", 45), 2)
  step(always, tap("B", 45), 2)
  step(function() return peek(EXTRA_CAT) == 0x64 end, tap(EXTRA_CAT_BTN[2]), 20)
  step(function() return peek(EXTRA_MODE) == 3 and peek(EXTRA_CAT) == 2 end, tap(EXTRA_GAME[G], 120), 20)
  step(function() return has_task(0x021C5790) end, {}, 60)
  shot("lk_1_sounds.png")
  step(always, function() L.log("EXTRA_DONE locked_extra"); L.stop(); return {} end, 2)

elseif MODE == "stress" then
  -- Cold boot with --sav (no warp): select game G -> Continue (t128,92) -> field -> dialogue + menus
  to_newgame_menu(G)
  step(ov1(0x0C), tap("t128,92", 90), 1)
  step(script_idle, {}, 45)
  shot("st_00_dlg0.png")
  -- Advance 8 dialogue lines so player name ({P11}/{P22}) appears in dialogue/nameplate
  for k = 1, 8 do
    step(text_waiting, tap("A", 15), 5)
    step(text_waiting, {}, 5)
    shot(string.format("st_%02d_dlg%d.png", k, k))
  end
  -- Backlog
  step(script_idle, tap("t14,180", 60), 10)
  shot("st_10_backlog.png")
  step(always, tap("B", 45), 5)
  -- Config
  step(script_idle, tap("START", 60), 10)
  step(function() return has_task(0x0201C3F4) end, {}, 20)
  shot("st_11_config.png")
  -- Save Page 1 / 2 / 3 + Overwrite prompt + Return to Title prompt (80-frame waits so slot dates finish blitting)
  step(always, tap("t130,48", 60), 5)
  step(function() return has_task(0x02020DD0) end, {}, 80)
  shot("st_12_save_p1.png")
  press_then_shot("t124,14", "st_13_save_p2.png", 80)
  press_then_shot("t204,14", "st_14_save_p3.png", 80)
  press_then_shot("t44,14", "st_14b_save_p1.png", 80)
  press_then_shot("t128,48", "st_15_overwrite.png", 60)
  step(always, tap("B", 45), 5)
  press_then_shot("t112,174", "st_16_rettitle.png", 60)
  step(always, tap("B", 45), 5)
  -- Back to Config -> Load Page 1
  step(always, tap("B", 60), 5)
  step(function() return has_task(0x0201C3F4) end, {}, 20)
  step(always, tap("t130,82", 60), 5)
  step(function() return has_task(0x02020FD4) end, {}, 80)
  shot("st_17_load_p1.png")
  -- Back to Config -> MsgSpeed
  step(always, tap("B", 60), 5)
  step(function() return has_task(0x0201C3F4) end, {}, 20)
  step(always, tap("t130,118", 60), 5)
  step(function() return has_task(0x0201D138) end, {}, 25)
  shot("st_18_msgspeed.png")
  step(always, function() L.log("EXTRA_DONE stress"); L.stop(); return {} end, 2)
else
  error("qa_extras.lua: unknown MODE " .. tostring(MODE))
end

local function run_steps()
  local s = steps[si]
  if not s or not L.route_done() then return end
  if s.cond() then held = held + 1 else held = 0 end
  if held >= s.settle then
    local ps = type(s.action) == "function" and s.action() or s.action
    for _, p in ipairs(ps) do L.press(p[1], p[2]) end
    si, held = si + 1, 0
  end
end

L.on_frame(function(n)
  if unlock_all then
    for i = 0, 2 do poke32(CLEAR_FLAGS + 4 * i, 0xFFFFFFFF) end
    if peek32(MAIN_TASK) == H_EXTRA then for i = 3, 11 do poke32(CLEAR_FLAGS + 4 * i, 0xFFFFFFFF) end end
  end
  if unlock_min then
    for i = 0, 2 do poke32(CLEAR_FLAGS + 4 * i, 1) end
    for i = 3, 11 do poke32(CLEAR_FLAGS + 4 * i, 0) end
  end
  run_steps()
  if story then story_frame() end
  if credits_mode and story and story.done then
    local cs = credits_state
    if cs.phase == "wait" and text_waiting() and L.route_done() then
      local recs = records()
      local b = buf()
      local tgt = recs[#recs].off
      local want_op = (credits_mode == "orochi") and 0x23 or 0x28
      for i = 1, #recs do
        local sz = peek16(b + recs[i].off + 2)
        if peek16(b + recs[i].off + sz) == want_op then tgt = recs[i].off; break end
      end
      local pc = peek32(SCRIPT_PC)
      poke16(ip() + 2, (tgt - pc) % 0x10000)
      L.press("A", 6)
      cs.phase = "enter"
      cs.t0 = n
    elseif cs.phase == "enter" then
      if credits_mode == "orochi" then
        if n - cs.t0 >= 120 then
          cs.phase = "roll_orochi"
          cs.last_shot = n - 180
          L.log("OROCHI_CREDITS_START frame " .. n)
        elseif L.route_done() and (n - cs.t0) % 40 == 0 then
          L.press("A", 6)
        end
      elseif peek32(MAIN_TASK) == H_CREDITS then
        cs.phase = "roll"
        cs.last_shot = n - 120
        L.log("CREDITS_START frame " .. n)
      elseif L.route_done() and (n - cs.t0) % 40 == 0 then
        L.press("A", 6)
      end
    elseif cs.phase == "play_orochi" then
      if ov1(3)() or ov1(5)() or cs.n >= 36 then
        cs.phase = "post"
        cs.t0 = n
        L.log("CREDITS_END frame " .. n)
      else
        if (n - cs.last_shot >= 240 and text_waiting()) or n - cs.last_shot >= 285 then
          cs.n = cs.n + 1
          L.shot(string.format("cr_%02d.png", cs.n))
          cs.last_shot = n
        end
        if (text_waiting() or n % 40 == 0) and L.route_done() then
          L.press("A", 6)
          L.press("-", 12)
        end
      end
    elseif cs.phase == "roll" then
      if peek32(MAIN_TASK) ~= H_CREDITS then
        cs.phase = "post"
        cs.t0 = n
        L.log("CREDITS_END frame " .. n)
      elseif n - cs.last_shot >= 180 then
        cs.n = cs.n + 1
        L.shot(string.format("cr_%02d.png", cs.n))
        cs.last_shot = n
      end
    elseif cs.phase == "post" then
      if n - cs.t0 == 240 then L.shot("cr_post.png") end
      if n - cs.t0 >= 320 then L.log("EXTRA_DONE credits"); L.stop() end
    end
  end
end)
