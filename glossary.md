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
| 麻宮 アテナ / アテナ / 麻宮 | Athena Asamiya / Athena / Asamiya | | Official ROM spelling (`ATHENA ASAMIYA`) | |
| 藤堂 香澄 / 藤堂香澄 / 香澄 / 藤堂 | Kasumi Todoh / Kasumi / Todoh | | Official ROM spelling (`KASUMI TODOH`); bare 藤堂 can also mean her father Ryuhaku | Kasumi Todo |
| B・ジェニー / ジェニー | B. Jenet / Jenet | | Official ROM spelling (`B.JENET`) | B. Jenny, Bonne Jenet (for short label) |
| キング | King | | Official ROM spelling (`KING`) | |
| 不知火 舞 / 不知火舞 / 舞さん / 不知火 | Mai Shiranui / Mai-san / Shiranui | | Official ROM spelling (`MAI SHIRANUI`). Bare 舞 left out: also the verb 舞う ("dance", ~9 lines); still write Mai for it | |
| ユリ・サカザキ / ユリ | Yuri Sakazaki / Yuri | | Official ROM spelling (`YURI SAKAZAKI`) | |
| レオナ・ハイデルン / レオナ | Leona Heidern / Leona | | Official ROM spelling (`LEONA HEIDERN`) | |
| クーラ・ダイアモンド / クーラ | Kula Diamond / Kula | | Official ROM spelling (`KULA DIAMOND`) | |
| 巳沢 雫 / 巳沢雫 / 雫 / 巳沢 | Shizuku Misawa / Shizuku / Misawa | | Official ROM spelling (`SHIZUKU MISAWA`) | |
| 双葉 ほたる / ほたる / 双葉 | Hotaru Futaba / Hotaru / Futaba | | Official ROM spelling (`HOTARU FUTABA`) | |
| キサラ・ウェストフィールド / キサラ / ウェストフィールド | Kisarah Westfield / Kisarah / Westfield | | Official ROM spelling (`KISARAH WESTFIELD`) | Kisara |
| フィオリーナ・ジェルミ / フィオリーナ / フィオ / ジェルミ | Fiolina Germi / Fiolina / Fio / Germi | | Official ROM spelling (`FIOLINA GERMI`; short: Fio) | |
| 神楽 ちづる / ちづる / 神楽 | Chizuru Kagura / Chizuru / Kagura | | Official ROM spelling (`CHIZURU KAGURA`); bare 神楽 can also be her sister Maki | |
| マチュア | Mature | | Official ROM spelling (`MATURE`) | |
| ブルー・マリー / マリー | Blue Mary / Mary | | Official ROM spelling (`BLUE MARY`) | |
| ナコルル | Nakoruru | | Official ROM spelling (`NAKORURU`) | |
| 詩乃 | Shino | | Official ROM spelling (`SHINO`) | |
| 千夜 | Chiyo | | Official ROM spelling (`CHIYO`) | |
| 真鏡名 ミナ / ミナ / 真鏡名 | Mina Majikina / Mina / Majikina | | Note: ROM `opening_name` prints `MINA MAZIKINA`; standard SNK English is Mina Majikina | |
| 吉野 凛花 / 吉野凛花 / 凛花 / 吉野 | Rinka Yoshino / Rinka / Yoshino | | Official ROM spelling (`RINKA YOSHINO`) | |
| サヤ | Saya | | Official ROM spelling (`SAYA`) | |
| 命さん | Mikoto-san | | Official ROM spelling (`MIKOTO`). Bare 命 left out: it is the common word "life" (命がけ, 命を落とす); write Mikoto where it is her name | |
| 色さん / 色様 | Shiki-san / Shiki-sama | | Official ROM spelling (`SHIKI`). Bare 色 left out: it is the common word "colour" (色っぽい, 色んな); write Shiki where it is her name | |
| いろは | Iroha | | Official ROM spelling (`IROHA`) | |
| 村上 大地 | Daichi Murakami | | DoM1 default protagonist (`/playername.mes` #0/#1) | |
| 天樹 優 | Yu Amagi | | DoM2 default protagonist (`/playername.mes` #2/#3) | |
| 村上 大之介 | Dainosuke Murakami | | DoM3 default protagonist (`/playername.mes` #4/#5) | |

### Side characters and NPCs
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 海堂狂也 / 海堂 / 狂也 | Kyoya Kaido / Kaido / Kyoya | | DoM1 rival, Raimon Academy; original, Hepburn | Kaidou |
| 藤堂竜白 / 竜白 | Ryuhaku Todoh / Ryuhaku | | Kasumi's father; SNK spelling | Ryuhaku Todo |
| Mr.ビッグ / ビッグ | Mr. Big / Big | | SNK (Art of Fighting) | |
| ハイデルン | Heidern | | Leona's adoptive father; SNK | |
| アンディ | Andy | | Andy Bogard; SNK | |
| タクマ・サカザキ / タクマ | Takuma Sakazaki / Takuma | | Yuri's father; SNK | |
| 不知火半蔵 / 半蔵 | Hanzo Shiranui / Hanzo | | Mai's grandfather; SNK | |
| ジャン | Jan | | King's little brother; SNK | |
| (アラン) | Alan | | Not matched: Jenet's アラン is the exclamation あら～ん "Oh my~" (all 9 uses); write Alan only where it is a name | |
| 瑞穂 | Mizuho | | DoM1 senpai; original, Hepburn | |
| 草薙京 / 京 / 草薙 | Kyo Kusanagi / Kyo / Kusanagi | | SNK. 草薙 alone is also the clan/sword: Kusanagi | |
| 八神庵 / 庵 / 八神 | Iori Yagami / Iori / Yagami | | SNK | |
| 真吾 | Shingo | | Shingo Yabuki; SNK | |
| 神楽マキ / マキ | Maki Kagura / Maki | | Chizuru's twin sister; SNK | |
| バイス | Vice | | SNK | |
| 社 (speaker only) | Yashiro | | Yashiro Nanakase; SNK. Bare 社 not matched: it is also the word "shrine" (dom2Chizuru_L01@000580); write Yashiro where it is his name | |
| シェルミー | Shermie | | SNK | |
| クリス | Chris | | SNK | |
| ゲーニッツ | Goenitz | | SNK | Gaenitz, Genitz |
| ルガール | Rugal | | SNK | |
| ユガ | Yuga | | DoM2 villain | |
| イトカツ | Itokatsu | | Hotaru's ferret; SNK | |
| アントン | Anton | | Blue Mary's dog; SNK | |
| 霧島翔 / 翔 | Sho Kirishima / Sho | | DoM2; Hepburn | |
| 条 | Jo | | DoM2 Kisarah route, "the Red Panther of Esaka"; Hepburn | |
| 狂エ門 | Kyoemon | | DoM3 rival (not Kyoshiro); Hepburn | Kyoshiro |
| 覇王丸 | Haohmaru | | SNK | Haomaru |
| 橘右京 / 右京 | Ukyo Tachibana / Ukyo | | SNK | Ukyou |
| 牙神幻十郎 / 幻十郎 | Genjuro Kibagami / Genjuro | | SNK | Genjurou |
| 骸羅 | Gaira | | Gaira Caffeine; SNK | |
| 和狆 | Wachin | | DoM3 old monk at Koka-in; Hepburn, reading unconfirmed | |
| 榊銃士浪 / 銃士浪 | Jushiro Sakaki / Jushiro | | DoM3; Hepburn | |
| 夜血 | Yachi | | DoM3 Saya route thug; Hepburn, reading unconfirmed | |
| 儚 (speaker only) | Hakana | | DoM3 Nakoruru route; the script reads her name は、かな. Bare 儚 not matched: it is the adjective 儚い "fleeting" | |
| リムルル | Rimururu | | Nakoruru's sister; SNK | |
| ガルフォード | Galford | | SNK | |
| パピィ | Poppy | | Galford's dog; SNK | Puppy |
| ママハハ | Mamahaha | | Nakoruru's hawk; SNK | |
| チャンプル | Chample | | Mina's shisa; SNK English spelling | Champuru |
| 鉄之介 | Tetsunosuke | | Rinka's companion; Hepburn | |
| つぅちゃん | Tsuu-chan | | Iroha's crane | |

## Places
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 清嶺学園 | Seirei Academy | | DoM1 school; Hepburn | |
| 清嶺大学 | Seirei University | | DoM2 university; Hepburn | |
| 雷門学園 | Raimon Academy | | Kaido's school | |
| 神楽神社 | Kagura Shrine | | DoM2 | |
| イリュージョン | Illusion | | King's bar | |
| ネオジオランド | NeoGeo Land | | DoM1 amusement park | |
| ネオジオワールド | NeoGeo World | | DoM2 amusement park | |
| サウスタウン | South Town | | SNK | Southtown |
| 江坂 | Esaka | | | |
| カムイコタン | Kamui Kotan | | Nakoruru's village; SNK | |
| 蜜蜂屋 | Mitsubachiya | | DoM3 Oedo establishment | |
| 工作部 | Crafts Club | | DoM1 school club; under Places so it takes no honorific (工作部先輩 -> Crafts Club Senior) | |
| 枯華院 | Koka-in | | DoM3 temple (Mikoto, Gaira, Wachin); Hepburn | Kokain |

## Items / skills / terms
| JP | EN | max | notes | Avoid |
|---|---|---|---|---|
| 極限流 / 極限流道場 | Kyokugen | | Kyokugen-ryu karate / Kyokugen Dojo; SNK | |
| 不知火流 | Shiranui | | Shiranui-ryu (Mai's ninjutsu) | |
| 藤堂流 | Todoh | | Todoh-ryu (Kasumi's style) | |
| 夢想夕雲流 | Muso Sekiun | | Muso Sekiun-ryu (Rinka's sword style); reading unconfirmed | |
| 武道天覧会 | Imperial Martial Arts Tournament / Imperial Tournament | | DoM1 | |
| 柔剣部 | Judo-Kendo Club | | DoM1 school club | |
| カクテル大会 | Cocktail Contest | | DoM1 King route | |
| リーリンナイツ | Lilin Knights | | Shermie's band | |
| NESTS | NESTS | | SNK organisation | Nests |
| オロチ | Orochi | | SNK | |
| 三種の神器 | Three Sacred Treasures | | | |
| 八咫 | Yata | | Yata clan / Mirror | |
| 八尺瓊 | Yasakani | | Yasakani clan / Jewel | |
| 寺子屋 | temple school / school | | DoM3 | |
| エンディングコンプリート | Ending Complete | | System message | |
| 重ね当て / 超重ね当て | Kasane Ate / Super Kasane Ate | | Kasumi's moves | |
| 心眼・葛落とし | Shingan Kuzuotoshi | | Kasumi's ultimate move | |
| 盟王武雷陣 | Meiou Buraijin | | | |
| イリュージョン・ダンス | Illusion Dance | | King's move | |
| ファントムストライク | Phantom Strike | | | |
| ミニッツスパイク | Minute Spike | | Kula's move | |
| ヒートドライブ | Heat Drive | | | |
| アイントリガー | Ein Trigger | | Kula's brother's move | |
| クロウバイツ | Crow Bites | | Kula's brother's move | |
| カリフォルニアロマンス | California Romance | | | |
| キャンディー | Candy | | Kula's doll | |
| バーン家 | the Byrne family | | Jenet's family conglomerate | |
| ユリ師範 | Master Yuri | | Kaido's name for Yuri | |
| ローリングサンダー / クレイジーイワン / メニメニトーピードゥ / アンニュイ・マドモアゼル | 'Rolling Thunder' / 'Crazy Ivan' / 'Many Many Torpedo' / 'Ennui Mademoiselle' | | Jenet's songs | |
| 竜巻槍打 / 白山桃 | Tatsumaki Soda / Hakusanto | | Kasumi's moves | |
| 虎煌拳 | Ko-Ou Ken | | Kyokugen move | |
| 闘気 | battle aura | | | |
| サイコ・ソルジャー / サイコソルジャー | Psycho Soldier | | Athena's song / band | |
| 傷だらけのトゥルー・ハート | Battle-Scarred True Heart | | Athena's song | |
| 通学路 | School Route | | map place | |
| 観光地 | Tourist Spot | | map place | |
| 肝試し会場 | Test of Courage | | map place | |
| 星空の見える丘 | Stargazing Hill | | map place | |
| ダイアモンド家の屋敷 | Diamond Mansion | | map place | |
| 舞の実家 | Mai's Family Home | | map place | |
| 水着売り場 | Swimwear Shop | | map place | |
| 寺子屋橘 | Tachibana School | | DoM3 map place (Ukyo's temple school; 橘, not 橋) | |
| むささび屋 | Musasabiya | | DoM3 | Musasabi-ya |
| ねおじ山 | Mt. Neoji | | DoM3 | |
| 剣術道場 | Sword Dojo | | DoM3 | |
| 江坂歌舞伎座 | Esaka Kabukiza | | DoM3 | |
| 呉服屋 | Kimono Shop | | DoM3 | |

## Decisions from earlier batches
- Kaido's all-endings tag 全エンディングコンプリートしやがったな！{H}さすがはオレ様のライバルだな is identical everywhere: `Dammit, you went and got Ending{n}Complete on every route!{H}That's my rival for ya!` (line break may move to fit).
- {P22}兄ちゃん (Jan) -> `{P22}-niichan`; お姉ちゃん (Jan to King) -> Sis; 父さま (Kasumi) -> Father.
- Button inputs 下/左下/左/右/右下/Ａ/Ｂ -> Down / Down-Left / Left / Right / Down-Right / A / B, steps joined with ", ".
- Kula: 兄 -> "big bro"/"big brother" in her lines, "her/your brother" from others; ママ -> "Mama" (Kula), "her/your mom" (others).
- `{P}` is the player's surname (same as `{P11}`).
- Money: 円 -> yen ("100 yen").
- ジェニー先生 -> Jenet-sensei (honorifics kept, D1; never "Ms. Jenet"). 先生 alone as address -> Sensei. Same for every 〜先生: {P11}先生 -> {P11}-sensei, 八神先生 -> Yagami-sensei, ゲーニッツ先生 -> Goenitz-sensei (never Mr./Ms./Professor).
- サリー / エリザベス -> Sally / Elizabeth (Illusion twins); グリフォンマスク -> Griffon Mask; 鳳凰脚 -> Phoenix Flattener; 日本一の赤豹 -> Japan's Number One Red Panther; マリー・ライアン -> Mary Ryan; 磯子 -> Isoko; チーちゃん -> Chi-chan.
- Kaido's オレ様 -> "the great me" / "yours truly" (kept as his boast). Kasumi's はい -> "Yes." (formal register, not "Okay."). 砕波 -> Saiha; 丹田 -> tanden; 気 -> ki.
- 委員長 -> Class President (no abbreviation, D4). 学長 -> the President (university). 秘書ズ -> the Secretary Duo. イトカツ is a ferret (glossary), even where the JP says テン.
- オロチの遺産 -> Orochi's Legacy; 封印の間 -> the Sealed Chamber; 御三家 -> the Three Clans. 払う者 / 封ずる者 / 護る者 -> the Banisher / the Sealer / the Guardian (never "Purifier"). 草薙の鍵 / 八咫のカギ -> the Kusanagi key / the Yata key.
- dom2Orochi_X01 riddle: treasures as "Kusanagi Blade, Yasakani Gem, Yata Mirror" in both the prophecy and the choices (choice width). Possessed/Orochi katakana voices -> ALL CAPS.
- "Mooo" is Hotaru's alone (style reference); other girls' もう/モー -> "Geez" / "Ugh". 学長 is male ("Mr. President" when addressed).
- 用心棒 -> bouncer; 芸妓 -> geisha; 両 -> ryo; お見合い -> marriage meeting; 姉様 (Rimururu) -> Big Sister.
- DoM3 end tags (identical in every ending): Chiyo `Good work!{n}Hope you had a little fun?` / `...Ah!{n}Oops!`; ドロンッ `*Poof!*`; Shino こんぷりーと `Con-gra-tu-la-tions on the full{n}com-plete!...`; せーのっ `Ready, set...`; みんな `Thank you for finding us!`.
- 兄様 (Rimururu) -> `{P22}-niisama` / Niisama; {P22}殿 -> `{P22}-dono`; おじ様 (Mikoto) -> Uncle (Uncle Haohmaru, Uncle Gaira); おじい様 -> Grandfather; 覇王丸の兄貴 (Gaira) -> Big Bro Haohmaru.
- Mai's treasure-hunt riddles are ALL CAPS and fixed (see b064/b065 in script/story dom1Mai/dom1MEZ): serpent riddle `A HOUSE OF FRENZY BEARING THE SERPENT'S NAME`.
- 住職 -> Head Priest; 妖滅師 -> demon exorcist; 武士道とは死ぬことと見つけたり -> "The Way of the Samurai is found in death!".
- DoM3 spirits: あやかし -> demon; もののけ -> spirit; 妖気 -> demonic aura; みそぎ -> purification; お祓い -> purification rite. まいほうむ -> My Home (map tag). ユガ様 -> Yuga-sama.
- Debug menu: 背景テスト -> Background Test (never "BG"), (暗転) -> (Fade), サウンドテスト終了 -> End Sound Test, 個人シナリオ -> Character Scenarios. 異界の門 -> the gate to the other world; チチウシ -> Chichiushi.
- 師匠 -> Master (capital, no article); 師範 alone -> the head instructor. 飛燕鳳凰脚 / 飛燕鳳来脚 / 飛燕鳳翼脚 -> Hien Ho-Oh Kyaku / Hien Ho-Rai Kyaku / Hien Ho-Yoku Kyaku. Title + さん keeps the honorific (マネージャーさん -> Manager-san).
- Mature's フフ -> "Heh" (Ufufu is Shermie's). 姉様 (Kagura sisters, Rimururu) -> Big Sister / Sister (either; Chizuru's 御姉様 -> Sister).
- 闇路蓆徹 -> the Yamiji Kotetsu; 龍巳十四郎 -> Jushiro Tatsumi; 御庭番衆 -> Oniwaban; 半 / 丁 -> Odd / Even.
- エゲレス (Edo mangling of England) -> Ingland / Inglish (エゲレス人 -> Inglander, エゲレス語 -> Inglish); proper イギリス -> England. サーシャ -> Sasha; 圭殿 -> Kei-dono.
- Places take no honorific in English even if the JP adds さん (Fio's "NeoGeo World-san" -> "NeoGeo World"). Kダッシュ -> K'; ケンスウ -> Kensou; 押忍 -> Osu!; 師匠 -> Master.
- でヤンス tic (Classmate 2 / Fan 2) -> ", yessiree!".
- Debug sprite labels: `Name_Outfit_Expression` (普通 Normal, 笑い Smile, 怒り Angry, 悲しみ Sad, 照れ Blush, 制服 Uniform, 私服 Casual, 道着 Gi).
- Chimes: ♪キーンコーンカーンコーン -> `*Ding-dong-dang-dong*`; sound effects in `*...*`.
- DoM2 end tags: Shizuku's 全シナリオ読破 line -> `Wow, you read every scenario{n}in the game!`; 全員 tag -> `Congratulations!` / `Thank you for finding us!`.
- {P22}お兄ちゃん (Hotaru) -> `{P22}-oniichan`; bare お兄ちゃん -> Onii-chan. ペッピーノ -> Peppino; ユキ -> Yuki (Kyo's girlfriend).
- マスター as a bar owner -> bartender; お土産 -> souvenir.
- A glossary name in the JP does not force the name into English when a pronoun or "you" reads naturally: the check only needs the name somewhere in the line; prefer rephrasing over adding a stiff form of address.
- Laughs: Mature フフ/ウフフ/フフフ -> `Heh` / `Heh heh` / `Heh heh heh`; Saya ウフッ/フフッ -> `Hehe`; Chizuru ふふ -> `Hee-hee`; Ufufu stays Shermie's only.
- Hotaru refers to herself as "Hotaru" (third person), even on her rare 私 lines (style-reference), never "I" (object "me/my" is fine). Itokatsu is "he". Phone: プルルル -> `*Brrring*`, ピッ -> `*Beep*`. A `♪`-only line keeps empty English (the JP passes through). Fio calls herself "Fio-san" where the JP has フィオさん.
- Dropped g's (rampagin') are Chiyo's alone in DoM3; Shino speaks plainly. Yuga's register is archaic (thou/thee/hath). Mina uses no contractions.
- Dropped g's: Chiyo only; Haohmaru, Kyoemon, thugs and everyone else write full -ing. チュッ -> `*Smooch*`. 蜜蜂の舞 -> Mitsubachi Dance. Saya フフ -> `Hehe`, フフフッ -> `Hehehe~`. Shiki uses natural contractions, stiff only when Yuga controls her or for emphasis. A wrong speaker tag in the original JP (dom1King_L06@000560) stays as the game has it.
- いってらっしゃい/いってきます (send-off) -> "Have a good day." / "See you later." An unrelated old man's おじいさん -> Gramps. Mina's プイッ -> `*Turns away*`.
- Rinka's 父さん/母さん -> Father/Mother. センセー -> Sensei. Mary's フゥ -> `*Sigh*`. 暗証番号 -> password.
- Mamahaha's ピー -> `*Screech*`. Chample is "he" (strangers and foes may say "it"). Phone ring always `*Brrring*`.
- Shiki: 人形 -> doll, 操り人形 -> puppet, 交わる -> consort with. Nakoruru おしおき -> `be punished`. Mamahaha is "she".
- 旦那様 (Iroha) -> Master. Bare 武士道 -> the way of the warrior; the Hagakure chant -> Way of the Samurai. Kyoemon's オレ様 -> the great Kyoemon.
- トホホ -> `Boo-hoo`; ガーン -> `*Shock!*`; タッ -> `*Tap*` (footstep) or `*Dash*` (running off); 高飛車 -> high-and-mighty.
- Lone sound-effect pieces that show in one box with the previous piece start with a space (` *Wham!!*{H}`).
