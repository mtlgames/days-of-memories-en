# Glossary - Days of Memories (NDS)

Binding for every translator and reviewer. Agents propose additions in reports; only the controller edits this file.

## Rulings (options and reasons in `docs/decisions.md`)
- Honorifics: kept, hyphenated (`-san`, `-kun`, `-chan`, `-sama`, `-senpai`). Name order: Western (given name first) (D1).
- Romanisation source: official English names where they exist (verified from the ROM's own `opening_name_bg_opname` and SNK canon), else Hepburn without macrons (D2).
- Credits: English (D3).
- Abbreviations: full names and terms everywhere; prefer engine work over shortening (D4).
- Graphics text: translate all titles, menus, banners, nameplates, map tags, and cards; keep the original Japanese logo only if it has no official English version (D5).

## Style rules
- Punctuation map: 「」 -> `"..."`, 『』 -> `'...'`, …… -> `...`, ！？ -> `!?`, ー -> em-dash or lengthened vowel as natural.
- Preserve speaker voice across DoM1 (modern high school), DoM2 (modern university/town + Orochi arc), and DoM3 (feudal Oedo).

## Characters
Official English heroine spellings verified from in-ROM graphic `/opening_name_bg_opname_bg_opnamec.bin` (`work/recon_gfx/sheet_root_bg_3.png`); default protagonist names from `/playername.mes`:

| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 麻宮 アテナ | Athena Asamiya | | Official ROM spelling (`ATHENA ASAMIYA`) | |
| 藤堂 香澄 | Kasumi Todoh | | Official ROM spelling (`KASUMI TODOH`) | Kasumi Todo |
| B・ジェニー | B. Jenet | | Official ROM spelling (`B.JENET`) | B. Jenny, Bonne Jenet (for short label) |
| キング | King | | Official ROM spelling (`KING`) | |
| 不知火 舞 | Mai Shiranui | | Official ROM spelling (`MAI SHIRANUI`) | |
| ユリ・サカザキ | Yuri Sakazaki | | Official ROM spelling (`YURI SAKAZAKI`) | |
| レオナ・ハイデルン | Leona Heidern | | Official ROM spelling (`LEONA HEIDERN`) | |
| クーラ・ダイアモンド | Kula Diamond | | Official ROM spelling (`KULA DIAMOND`) | |
| 巳沢 雫 | Shizuku Misawa | | Official ROM spelling (`SHIZUKU MISAWA`) | |
| 双葉 ほたる | Hotaru Futaba | | Official ROM spelling (`HOTARU FUTABA`) | |
| キサラ・ウェストフィールド | Kisarah Westfield | | Official ROM spelling (`KISARAH WESTFIELD`) | Kisara |
| フィオリーナ・ジェルミ | Fiolina Germi | | Official ROM spelling (`FIOLINA GERMI`; short: Fio) | |
| 神楽 ちづる | Chizuru Kagura | | Official ROM spelling (`CHIZURU KAGURA`) | |
| マチュア | Mature | | Official ROM spelling (`MATURE`) | |
| ブルー・マリー | Blue Mary | | Official ROM spelling (`BLUE MARY`) | |
| ナコルル | Nakoruru | | Official ROM spelling (`NAKORURU`) | |
| 詩乃 | Shino | | Official ROM spelling (`SHINO`) | |
| 千夜 | Chiyo | | Official ROM spelling (`CHIYO`) | |
| 真鏡名 ミナ | Mina Majikina | | Note: ROM `opening_name` prints `MINA MAZIKINA`; standard SNK English is Mina Majikina (confirm in Phase 6) | |
| 吉野 凛花 | Rinka Yoshino | | Official ROM spelling (`RINKA YOSHINO`) | |
| サヤ | Saya | | Official ROM spelling (`SAYA`) | |
| 命 | Mikoto | | Official ROM spelling (`MIKOTO`) | |
| 色 | Shiki | | Official ROM spelling (`SHIKI`) | |
| いろは | Iroha | | Official ROM spelling (`IROHA`) | |
| 村上 大地 | Daichi Murakami | | DoM1 default protagonist (`/playername.mes` #0/#1) | |
| 天樹 優 | Yu Amagi | | DoM2 default protagonist (`/playername.mes` #2/#3) | |
| 村上 大之介 | Dainosuke Murakami | | DoM3 default protagonist (`/playername.mes` #4/#5) | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|

## Decisions from earlier batches
- (none yet)
