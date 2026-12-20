# Graphics-Text Survey

Surveyed **2026-12-20** via complete static rendering of all NitroFS graphic assets (`work/recon_gfx/`), `ocr_jp.py` backstop (226 rendered UI/HUD/album images, 73 flagged), code reference checks in ARM9 + OV0..OV3, and live emulator tours (`work/recon_tour*`, including boot, title, main menu, game select, name entry, live DoM1 dialogue + top-screen HUD).

Policy per `docs/decisions.md` **D5**: *Translate all (titles, menus, banners, cards); keep the original Japanese logo only if it has no official English version.* Note that the compilation and game logos already feature large English titles ("Days of Memories" / "Days of Memories 2") with Japanese subtitles underneath; all subtitles, buttons, tabs, headers, nameplates, location banners, map tags, and speech bubbles are **in scope** for English redraw in Phase 6–7.

## 1. Title Screens, Logos & Main Menu (OV1)

| Asset(s) | Format / Layer | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/main_title_bg_main_title{c,s}.bin` + `_p_main_title.bin` | BG 8bpp 32×32 (256×192), LZ10 | `Days of Memories` + katakana subtitle `デイズ オブ メモリーズ` | Logo (English title + JP katakana ruby; check in Phase 6 whether to remove katakana ruby or keep logo intact per D5) |
| `/title01_bg_title01{c,s}.bin` + `_p_title01.bin` | BG 8bpp, LZ10 | `Days of Memories ～僕と彼女の熱い夏～` | Translate subtitle (DoM1) |
| `/title02_bg_title02{c,s}.bin` + `_p_title02.bin` | BG 8bpp, LZ10 | `Days of Memories 2 ～僕の一番大切な君へ～` | Translate subtitle (DoM2) |
| `/title03_bg_title03{c,s}.bin` + `_p_title03.bin` | BG 8bpp, LZ10 | `Days of Memories 大江戸恋愛絵巻` | Translate subtitle (DoM3) |
| `/title04_bg_title0{c,s}.bin` + `_p_title04.bin` | BG 8bpp, LZ10 | `EXTRA エキストラ` | Remove/replace `エキストラ` subtitle |
| `/menu_b_bg_menu_bc.bin` + `_bs.bin` + `_b_ons.bin` + `_p_menu_b.bin` | BG 8bpp, LZ10 | 4 game buttons (normal + selected): DoM1/2/3 mini logos + `エキストラ` | Translate `エキストラ` -> `EXTRA`; mini-logo subtitles (4 px) erased per D8 |
| `/titleobj.nbfcn` + `.nbfpn` | OBJ 8bpp 1D sprite sheet, LZ10 | Speech bubble: `遊びたいタイトルを選んでね。` | Translate |

## 2. Name Entry Screen (OV1)

| Asset(s) | Format / Layer | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/name_screen_u_bg_name_screen_u01{c,s}.bin` + `_p_name_screen_u.bin` | BG 8bpp (top screen), LZ10 | `プレイヤー名入力`, `名字/名前を入力してください。最大3文字です。`, `名字`, `名前` | Translate (update max-char notice if Phase 5 widens name entry!) |
| `/name_screen_b_bg_name_screen_b01c.bin` + `_b01s.bin` + `_b02s.bin` + `_p_name_screen_b.bin` | BG 8bpp (bottom screen), LZ10 | `名字`, `名前`, `かな・漢字`, `英数字・記号` (and check `Input your name.`) | Translate tabs & labels (both tab states) |
| `/nameobj.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | `決定`, `デフォルト`, `消す`, `はい`, `いいえ` (normal + pressed) | Translate |

## 3. Config, Options, Save/Load & In-Game HUD (ARM9 & OV3)

| Asset(s) | Format / Layer | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/option_window_bg_option_window{c,s}.bin` + `_switchs.bin` + `_p_option_window.bin` | BG 8bpp, LZ10 | `コンフィグ`, `セーブ`, `ロード`, `メッセージ速度` (normal + selected) | Translate |
| `/speed_bg_speed{c,s}.bin` + `_p_speed.bin` | BG 8bpp, LZ10 | `メッセージ速度`, `普通`, `速い`, `ページ` (normal + selected) | Translate |
| `/confmenu_re.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | Config menu return/back button | Verify live in Phase 2/6; translate if Japanese |
| `/load_save_u_bg_load_u{c,s}.bin` + `_p_load_u.bin` | BG 8bpp (top screen), LZ10 | `ファイルセレクト`, `セーブ` (and check `ロード` tiles in `load_uc.bin`) | Translate |
| `/load_save_b_bg_page01c.bin` + `page0{1,2,3}s.bin` + `_p_load_b.bin` | BG 8bpp (bottom screen), LZ10 | `1ページ`, `2ページ`, `3ページ` | Translate (`Page 1/2/3`) |
| `/saveloadobj.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | `タイトルにもどる`, `はい`, `いいえ`, `1ページ`, `2ページ`, `3ページ` | Translate |
| `/talkobj.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | Dialogue HUD icons including `ログ` (verified live in `work/recon_tour12/final.png`) | Translate `ログ` -> `Log` |
| `/gauge_bg_gauge{c,s}.bin` + `_p_gauge.bin` | BG 8bpp, LZ10 | DoM3 stat gauges: `武`, `知`, `怒` | Translate (`STR`, `INT`, `ANG`) |
| `/infobarobj.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | DoM1/2 top-bar date/time sprites: weekdays `(日)`..`(土)` (verified live `(水)` in `recon_tour12/final.png`), digits | Translate weekday glyphs `(Sun)`..`(Sat)` |
| `/infobar3obj.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | DoM3 top-bar feudal time sprites: `辰の刻`, `午の刻`, `未の刻`, `申の刻`, `戌の刻` | Translate |
| `/infobar_after_obj.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | Top-bar epilogue/afterward label: `それから` | Translate |

## 4. Top-Screen Location Name Banners (`/infodom1`, `/infodom2`, `/infodom3` — 67 Japanese files)

All `eplace_*` banners are **10×3 tiles (80×24 px), 8bpp, LZ10**, using each folder's `map_ue_p_map_ue.bin` palette (verified live in `work/recon_tour12/final.png` and statically in `work/recon_gfx/detail/eplace_all_10x3.png`).

| Folder | Files | Japanese Banners | Already English / Blank |
|---|---:|---|---|
| `/infodom1/` | 33 (`00..31`, `99`) | **31:** `01` 通学路, `02` 清嶺学園, `03` 教室, `04` 廊下, `05` 柔剣部道場, `06` イリュージョン, `07` ネオジオランド, `08` 極限流道場, `10` 繁華街, `11` アパート, `12` 舞の部屋, `13` 河川敷, `14` 観光地, `15` 街, `16` 工場, `17` 病院, `18` 海水浴場, `19` コンテスト会場, `20` 雷門学園前, `21` 武道天覧会会場, `22` ライブ会場, `23` 肝試し会場, `24` 北の廃工場, `25` 工場裏, `26` 星空の見える丘, `27` 映画館, `28` ショッピングモール, `29` 夜の工場, `30` ダイアモンド家の屋敷, `31` 舞の実家, `99` 移動 | `00` (blank), `09` (`OROCHi`) |
| `/infodom2/` | 22 (`00..20`, `99`) | **20:** `01` 清嶺学園, `02` 清嶺大学, `03` イリュージョン, `04` 繁華街, `05` ネオジオワールド, `07` 神楽神社, `08` アパート, `09` 河川敷, `10` 洞窟, `11` 海水浴場, `12` 水着売り場, `13` ボーリング場, `14` 映画館, `15` 海, `16` コンサート会場, `17` キサラ宅前, `18` 公園, `19` 駅, `20` 街, `99` 移動 | `00` (blank), `06` (`NESTS`) |
| `/infodom3/` | 17 (`00..15`, `99`) | **16:** `01` 寺子屋橘, `02` むささび屋, `03` 蜜蜂屋, `04` 城下町, `05` ねおじ山, `06` 枯華院, `07` 剣術道場, `08` 河原, `09` まいほうむ, `10` 森, `11` 破れ屋, `12` 海, `13` 江坂歌舞伎座, `14` 町はずれの破れ屋, `15` 呉服屋, `99` 移動 | `00` (blank) |

## 5. Isometric Map Location Tags (OV3 — 6 sprite sheets, 4bpp)

| Asset(s) | Format / Layer | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/map1move_nameoff_obj.nbfcn` + `.nbfpn` & `/map1move_nameon_obj.nbfcn` + `.nbfpn` | OBJ 4bpp, LZ10 | DoM1 map location tags (unselected blue / selected red-yellow): 清嶺学園, 柔剣部道場, イリュージョン, ネオジオランド, 極限流道場, 繁華街, アパート, OROCHi, etc. | Translate both `off` and `on` sheets |
| `/map2move_nameoff_obj.nbfcn` + `.nbfpn` & `/map2move_nameon_obj.nbfcn` + `.nbfpn` | OBJ 4bpp, LZ10 | DoM2 map location tags (unselected / selected): 清嶺学園, 清嶺大学, イリュージョン, 繁華街, ネオジオワールド, 神楽神社, アパート, NESTS, etc. | Translate both `off` and `on` sheets |
| `/map3move_nameoff_obj.nbfcn` + `.nbfpn` & `/map3move_nameon_obj.nbfcn` + `.nbfpn` | OBJ 4bpp, LZ10 | DoM3 map location tags (unselected / selected): 寺子屋橘, むささび屋, 蜜蜂屋, 城下町, ねおじ山, 枯華院, 剣術道場, 河原, まいほうむ, etc. | Translate both `off` and `on` sheets |

## 6. Extra Mode: Album, Character Profiles, Endings & Sound Mode (OV3)

| Asset(s) | Format / Layer | Japanese Text | Scope / Notes |
|---|---|---|---|
| `/extra_u_bg_extra_u{c,s}.bin` + `_p_extra_u.bin` | BG 8bpp (top screen), LZ10 | `エキストラ` | Translate (`EXTRA`) |
| `/extra_topu_obj.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | Speech bubble: `見たいモードを選んでね。` | Translate |
| `/extra_menusub.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | `アルバム`, `エンディング`, `サウンド` (normal + selected) + game mini-logos (64×64 sprites at sheet y 768/864/960, 1088) | Translate; mini-logo subtitles erased per D8 |
| `/extra_b_icon.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | `切り替え`, `プロフィール` / bottom icons (normal + selected) | Translate |
| `/album_u_bg_album_u{c,s}.bin` + `_p_album_u.bin` | BG 8bpp, LZ10 | `アルバム`, `イベントCG閲覧率` | Translate (`ALBUM`, `Event CG Completion`) |
| `/extra_dom{1,2,3}_albumsub.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | Album heroine tabs (DoM1/2/3 heroine Japanese names + `その他`, normal + selected) | Translate all 3 sheets |
| `/extra_afdom{1,2,3}_onsub.nbfcn` + `.nbfpn` | OBJ 8bpp, LZ10 | Profile/after-story heroine tabs (DoM1/2/3 heroine Japanese names + `その他`, normal + selected) | Translate all 3 sheets |
| **23 Heroine Nameplates (`/*_bg_namec.bin`)** sharing `/athena_bg_names.bin` (13×3 tiles = 104×24 px) + `/athena_p_name.bin` | BG 8bpp, LZ10 | `athena` (麻宮 アテナ), `chizuru` (神楽 ちづる), `fio` (フィオリーナ・ジェルミ), `hotaru` (双葉 ほたる), `iroha` (いろは), `jenny` (B・ジェニー), `kasumi` (藤堂 香澄), `king` (キング), `kisarah` (キサラ・ウェストフィールド), `kula` (クーラ・ダイアモンド), `leona` (レオナ・ハイデルン), `mai` (不知火 舞), `mary` (ブルー・マリー), `mature` (マチュア), `mikoto` (命), `mina` (真鏡名 ミナ), `nakoruru` (ナコルル), `rinka` (吉野 凛花), `saya` (サヤ), `shiki` (色), `shino` (詩乃), `shizuku` (巳沢 雫), `yuri` (ユリ・サカザキ) | Translate all 23 using official SNK spellings from `opening_name_bg_opname` (verified!) |
| `/ending_u0{1,2,3}_bg_ending_u0{1,2,3}{c,s}.bin` + `_p_ending_u0{1,2,3}.bin` | BG 8bpp, LZ10 | `エンディング` + DoM1/2/3 title logo | Translate header + subtitles |
| `/ending_b_bg_ending_b01c.bin` + `_b0{1..5}s.bin` + `_p_ending_b.bin` | BG 8bpp, LZ10 | `ページ切り替え` | Translate (`Switch Page`) |
| `/soundmode_u0{1,2,3}_bg_soundmode_u01{c,s}.bin` + `_p_soundmode_u.bin` | BG 8bpp, LZ10 | `サウンドモード` + DoM1/2/3 title logo | Translate header + subtitles |
| `/soundmode_b_bg_soundmode_b01c.bin` + `_b0{1,2}s.bin` + `_p_soundmode_b.bin` | BG 8bpp, LZ10 | `1ページ`, `2ページ`, `ページ切り替え` | Translate (`Page 1`, `Page 2`, `Switch Page`) |

## 7. Verified Non-Text / Already English / Unused Assets (Out of Scope)

- **Already English:** `/SNK_LOGO_*`, `/touchi_bg_touchi*` (`Touch the screen.`), `/newgame_bg_newgame*` (`New Game / Continue / Load Game`), `/opening_name_bg_opname*` (all 24 official English heroine names), `/album_b_*` (`TOTAL`), `/extra_objkiso*` (`L`/`R`), `/extra_par*` & `/extra_T_par*` (digits + `%`).
- **Art / frames / maps only (no UI Japanese):** `/openingbg_*`, `/album2_b_*`, `/extra_b_bg_*`, `/mainbg_b_*`, `/menu_u_*`, `/message_window_*`, `/window_*`, `/movemap*`, `/map{1,2,3}moveobj*`, `/map{1,2,3}move_n_obj*`, `/map{1,2,3}move_waku_obj*`, `/map3move_pl_obj*`, `/extra_*_waku*`, `/faceobj*`, `/talkobjmenu*`, `/hoshi*`, `/dom{1,2,3}/album_pic_*` (27 CG thumbnails), `/Chr/*` (character portraits), `/TalkBG/*` (47 dialogue BGs), `/event/*` (149 event CGs).
- **Unreferenced leftovers (0 code references in ARM9/OV0..OV3):** `/_CAP_B_00.*` (Ryu card from *SNK vs. Capcom: Card Fighters DS*), `/00_ATHENA_0.*`.
