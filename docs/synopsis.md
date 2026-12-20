# Synopsis - Days of Memories (NDS)

For translators who see one batch at a time. Each `## ` heading below is one story-pass chapter for
`tools/batches.py chapters`; its `scripts:` line lists the globs (relative to `script/`) in story order. Do not add
other `## ` headings to this file. Names follow `glossary.md` (given name first); names marked "(suggested)" are not
in the glossary yet.

How the scripts are built (all three games):
- Each game runs one summer month, July 1-31, in Morning / Afternoon / Night slots. The prologue (`OP_0701*`,
  `OP_0702*`) introduces the cast; free play starts July 3.
- Per heroine: `S` = short chance meetings, `M` = scripted mid-route events, `L` = numbered love events (L01..L10+,
  the main thread; `_2` files are alternate branches), `X` (DoM2/DoM3) = route climax, `O<MMDD>` (DoM1) = the last
  week, July 27-31 (O0727 = July 27). `ending1` = good ending (they get together), `ending2` = the other ending
  (break-up, rival wins, she leaves). DoM3 has only `ending1`.
- Each ending closes with a fixed completion tag (DoM1 Kaido; DoM2 Shizuku + "All"; DoM3 Chiyo, Shino + "All"):
  keep it word-for-word identical everywhere. Failed endings often close on the hero drinking his sorrows away.
- Speaker `？` = not yet introduced; `女`/`男`/`女の子` = "Woman"/"Man"/"Girl" until the name is revealed. Never put
  the real name in before the script does.

## Root tables
scripts: root/*.json

Menus, name entry, save/load, sound-test titles, map moves, profile cards (`dom*chara`; DoM3 weight 語らず "won't
say", 知らず "doesn't know"), end titles, Orochi-arc staff roll.

# DoM1 - modern summer, Seirei Academy

**Premise.** Daichi Murakami ({P22}; surname {P11}), 3rd-year (senior) in class 3-A at Seirei Academy (清嶺学園).
Parents in Australia; lives alone in a shabby apartment (room 201). Lazy, always late, hates effort; yet he beat
Kaido in the Budo Tenrankai (武道天覧会, martial-arts tournament) final as a 1st-year, then never entered again.
Voice: rough-casual teen boy (俺, じゃねーか, めんどくせぇ, つーか).

**Calendar.** July 7 Tanabata; last week O0727-O0731: Athena's concert, "Band Of Fighters" band contest, King's
cocktail contest and the Budo Tenrankai (July 31).

**Places.** Seirei Academy; Raimon Academy (雷門学園, rival school with a middle school); OROCHi (live house);
Illusion (King's cafe by day, bar by night); Neogeo Land (amusement park); Kyokugen-ryu dojo; the apartment.

**Recurring side characters.**
- Kaido (海堂) - male, Raimon Academy, Daichi's rival (オレ様, テメエ, ぜ, あぁ～？); loud punk, decent heart.
- Classmate 1 / Classmate 2 (クラスメイト１/２) - Athena fanboys. 1 is male (俺). 2 says アッシ and ends every line
  with でヤンス (lackey tic), almost certainly male. Comic relief.
- Homeroom teacher (担任) - 私, "evil will not be tolerated", "justice and peace"; sex not stated in the script.
- Athena's manager (マネージャー) - male (ワイ, calls himself her "knight"); heavy Kansai dialect (や, へん, さかい).
- Takuma Sakazaki (タクマ) - Yuri's father, male, 儂; also the tengu-masked "mysterious man" (謎の男) at the dojo.
- Ryuhaku Todoh (竜白) - Kasumi's father, male, わし/じゃ, booming; obsessed with defeating Kyokugen.
- Heidern (ハイデルン) - Leona's adoptive father, male, military formal.
- Andy (アンディ) - Mai's fiance, male, gentle 僕.
- Jan (ジャン) - King's little brother, male child, in hospital; calls Daichi "{P22} nii-chan".
- Mr. Big (ビッグ) - male gangster; kidnaps Yuri.
- Kula's brother (兄) - male biker who ran away from home; tough but fair.
- Mizuho (瑞穂, MEZ01) - female (私, 〜わよ), graduated club senior, answers at Kasumi's house (one line).

## DoM1 prologue
scripts: story/dom1OP_*.json

July 1: Athena wakes him; Jenet arrives as student teacher; Kasumi chases him to club; a sunglasses girl at
OROCHi; Yuri's brakeless bike hits him (twice); Mai moves in next door. July 2: Mai's gift fan (a crest he can't
place); Leona transfers in, denies being the sunglasses girl; Kaido picks a fight, Kula in tow; King: "this summer
will change you". The files open with a debug menu (background/character/sound tests).

## DoM1 Athena
scripts: story/dom1Athena_S*.json story/dom1Athena_M*.json story/dom1Athena_L*.json story/dom1Athena_O*.json story/dom1Athena_ending*.json

Athena Asamiya, 17: childhood friend (former next-door neighbour), rising idol and school madonna, psychic (reads
minds). わたし, もぅ, 〜だよ/〜でしょ, scolds him like a mother. She wants to graduate with her friends, but her
manager wants her to move to Tokyo in September to focus on idol work (reveal in L10). The last week builds to her
concert. ending1: together; she reads his mind ("you wanted to hold hands") and jokes she'll teleport back from
Tokyo. ending2: the manager bans dating; she goes to Tokyo, he promises to wait.

## DoM1 Mai
scripts: story/dom1Mai_S*.json story/dom1Mai_M*.json story/dom1Mai_L*.json story/dom1Mai_O*.json story/dom1Mai_ending*.json

Mai Shiranui, 21: the glamorous new neighbour in room 202, clearly rich, evasive about why she lives in a cheap
flat. 私, 〜わよ/〜のね/〜かしら, big-sister teasing. Reveal: heir to the Shiranui school; ran from home and a set
marriage with Andy. Andy comes to take her back; her grandfather falls ill and she leaves a letter (L11). ending1:
she comes back as "the neighbour" for good (New Year, osechi). ending2: Andy wins the duel; Mai refuses to let
others decide her life and leaves on a journey to find a better man; Daichi and Andy drink (juice) together.

## DoM1 Yuri
scripts: story/dom1Yuri_S*.json story/dom1Yuri_M*.json story/dom1Yuri_L*.json story/dom1Yuri_O*.json story/dom1Yuri_ending*.json

Yuri Sakazaki: instructor at the Kyokugen-ryu karate dojo; cheerful, reckless, rides a bike with broken brakes.
あたし, ends lines with ッチ ("chi"), おねぇさん. Daichi starts training at the dojo; their date (L10) shows her
shy in a dress. Mr. Big kidnaps her in the last week. ending1: lovers on the bike (it crashes again). ending2:
Takuma (the tengu mask) returns; Daichi and Kaido become Kyokugen disciples.

## DoM1 King
scripts: story/dom1King_S*.json story/dom1King_M*.json story/dom1King_L*.json story/dom1King_O*.json story/dom1King_ending*.json

King, 24, French: owner-bartender of Illusion, the students' "mom" (she hates that). Speaks like a cool older brother:
私, 君, 〜だぞ, 〜なさい, 〜だい. Daichi helps behind the counter; her little brother Jan is in hospital; his
condition worsens (L09); Daichi must win the cocktail contest on the 31st for her, perfecting her "Illusion Dance"
cocktail. ending1: his "Phantom Strike" wins; she calls him her partner and lets him "apply" to be Jan's big
brother. ending2: she cheers him up and offers him a (badly paid) part-time job to make a man of him.

## DoM1 Kasumi
scripts: story/dom1Kasumi_S*.json story/dom1Kasumi_M*.json story/dom1Kasumi_L*.json story/dom1Kasumi_O*.json story/dom1Kasumi_ending*.json

Kasumi Todoh, 15: 1st-year in Daichi's 柔剣部 (judo-kendo club), determined to make him attend practice for the
Budo Tenrankai. わたし, 先輩, stiff polite speech (〜ではないですか, 〜ませんよ!), samurai-style earnestness, attacks
first. Her wish strip: "defeat Kyokugen, find Father". Reveal (L10): her father Ryuhaku reappears, has trained Kaido
in secret and promised him Kasumi's hand if Kaido wins. They train for a new secret technique. ending1: Ryuhaku
allows them to date until he finds someone who can beat Daichi. ending2: Kasumi leaves with her father; Daichi and
Kaido are left behind ("guys together"), get scolded by King for trying to drink.

## DoM1 Jenet
scripts: story/dom1Jenny_S*.json story/dom1Jenny_M*.json story/dom1Jenny_L*.json story/dom1Jenny_O*.json story/dom1Jenny_ending*.json

B. Jenet (files: Jenny), 20, "born in England": the student teacher. Hobby "invading territorial waters" (pirate
in-joke). アタシ, katakana-heavy sing-song speech (〜よん, 〜わん, ねーん☆, ヤフー!, ヨ・ロ・シ・ク), calls him
{P22} without honorific. Off-campus she fronts the band "Lilien Knights" (リーリンナイツ) and hands Daichi a bass
(L10) for the contest "Band Of Fighters". ending1: disqualified for "disrupting" (KYO-YA's band wins); she drills
him for next year, "darling". ending2: she leaves mid-contest for a band offer in England; he vows to follow later.

## DoM1 Kula
scripts: story/dom1Kula_S*.json story/dom1Kula_L*.json story/dom1Kula_O*.json story/dom1Kula_ending*.json

Kula Diamond, 14: Raimon middle-schooler who follows Kaido around, licks candy, plays games at Neogeo Land.
Refers to herself as "Kula" (クーラ), childish and blunt (べつに, つまんない, 〜もん, スキ/キライ in katakana).
Reveal (L10): her runaway older brother turns up on a motorbike and she leaves home to join him; Daichi must fight
the brother's crowd at the north factory. ending1: she likes Daichi "more than big brother". ending2: she stays
with her injured brother; even the brother pities Daichi.

## DoM1 Leona
scripts: story/dom1Leona_S*.json story/dom1Leona_M*.json story/dom1Leona_L*.json story/dom1Leona_O*.json story/dom1Leona_ending*.json

Leona Heidern: the silent transfer student (July 2) who wanders town in sunglasses. ワタシ, very few words, many
"……", flat statements. Reveal (L08): Heidern is her adoptive father; she is searching for her birth parents to ask
them one question. Heidern likes Daichi; the finale is a test before her father. ending1: he passes; Heidern tries
to recruit him ("Leona comes free with the uniform!"); he runs off with Leona. ending2: he fails; she leaves with
her father and leaves her sunglasses behind.

## DoM1 generic scenes
scripts: story/dom1DefScn_*.json story/dom1Kaido_*.json story/dom1MEZ*.json

`DefScn_<place/time>`: default scenes when no event fires. `Kaido_O0727_0`: no-heroine end (Daichi has a fever,
Kaido looks after him). `MEZ01/02`: multi-heroine events.

# DoM2 - modern summer, Seirei University town, and the Orochi arc

**Premise.** Yu Amagi ({P22}; surname {P11}), 3rd-year (junior) folklore student at Seirei University (清嶺大学),
finishing student teaching at his old school, Seirei Academy, with his university seniors Kyo Kusanagi and Iori
Yagami. Lives with Hotaru. Kind, can't refuse anyone. A D in folklore: his report is due by end of July or he
repeats the year; Professor Goenitz keeps cancelling the seminar. Recurring dream: a crying girl whose hand he let
go as a child. Voice: soft polite 僕, 〜だよ/〜かな, ハァ; ったく only when exasperated.

**Calendar.** July 1-2 prologue (last two days of student teaching); Kagura Shrine summer festival July 17
(`dom2Festival`); full-moon nights at NESTS; Yu turns 21 during the month (Kisarah L10).

**Places.** Seirei University (huge: has a circuit); Seirei Academy; Kagura Shrine (神楽神社); NESTS (new club);
Illusion (King's bar, Shizuku works there); Neogeo World (amusement park); the apartment.

**Recurring side characters.**
- Kyo Kusanagi (京) - male, Yu's university senior, student teacher; 俺, ぜ, steals Yu's food, rough big-brother;
  girlfriend Yuki. Fights Iori on sight.
- Iori Yagami (庵) - male, senior, student teacher and rock star ("the red-haired man"); 俺, 貴様, くだらん, stiff
  and menacing, secretly kind.
- Shingo (真吾) - male, Kyo's junior; 〜っす.
- Goenitz (ゲーニッツ) - male professor (Yu's seminar), polite 私/〜ですね, "God, guide me"; Orochi arc villain.
- Vice (バイス) - female secretary to the president; masculine-cool 私, 〜だ/〜ぞ, お前.
- University president (学長) - 私/君/〜たまえ, haughty; arranges Shizuku's marriage. Unnamed in sampled lines; sex
  not stated (Rugal is in the DoM2 sprite list, so probably male).
- Yashiro (社) - male, rough 俺; Shermie (シェルミー) - female, 私, 〜わ, sweet-teasing; Chris (クリス) - male
  ("I'm a guy, you know"), polite 僕. The three appear as a band/mystery trio; Orochi arc.
- King (キング) - owner of Illusion, away in England at the start; consoles Yu after bad endings.
- Maki (マキ) - Chizuru's twin sister, female, cool and strict.
- Sho Kirishima (霧島翔) - male, boss of the local biker gangs, Chizuru's rival.
- Jo (条) - male brawler "Esaka's Red Panther" (江坂の赤豹), left town 3 years ago; Kisarah's old promise.
- Shizuku's fiance (婚約者) - male, effete rich boy, ボク, ♪, "au revoir".
- Athena's manager - same Kansai-speaking man as DoM1.
- Animals: Itokatsu (イトカツ, Hotaru's pet marten, "Kyuu!", bites Yu); Anton/Antonio (アントン, Mary's trained dog
  and "partner"); Chi-chan (チーちゃん, Chizuru's little bird).

## DoM2 prologue
scripts: story/dom2OP_*.json

July 1: Hotaru and Itokatsu wake Yu; Kyo steals his breakfast; Iori tells Hotaru blood ties don't matter; Mary and
Anton; Shizuku's forgotten call; Chizuru lends him shrine records. July 2: Mature's paper storm and the D grade;
Fio falls over; Chizuru gets lost; Kyo and Iori wreck Iori's NESTS gig; Kisarah hints at "that promise"; Mary:
"three meetings is fate"; Shizuku says she was a foundling.

## DoM2 Shizuku
scripts: story/dom2Shizuku_S*.json story/dom2Shizuku_M*.json story/dom2Shizuku_L*.json story/dom2Shizuku_X*.json story/dom2Shizuku_ending*.json

Shizuku Misawa, 21: seminar classmate since 1st year, works as a cram-school teacher and new bartender at
Illusion; abandoned as a baby, longs for family; teases Yu (クスクス, いじわる). 私, {P11}くん, 〜よね/〜でしょ.
`X01` replays the prologue dream from her side. Reveal: she is the girl from Yu's dream; the university president
has arranged her marriage. ending1: he stops the church wedding, they hold hands again ("don't hold anyone else's
hand"). ending2: she chooses to marry; the fiance says "au revoir"; King serves Yu a sweet cocktail.

## DoM2 Hotaru
scripts: story/dom2Hotaru_S*.json story/dom2Hotaru_M*.json story/dom2Hotaru_L*.json story/dom2Hotaru_X*.json story/dom2Hotaru_ending*.json

Hotaru Futaba, 16, class 1-A: a distant relative Yu's family took in after her parents died in an accident six
years ago; her only brother went missing. Calls Yu お兄ちゃん, refers to herself as "Hotaru" (ほたる), もぉ!, hates
being treated like a child, jealous of other women. Reveal: her real brother is found. ending1: she stays with Yu
(he becomes a teacher; she holds his hand in class). ending2: she decides she must grow up and leaves ("goodbye,
Onii-chan"); Kisarah cheers her on.

## DoM2 Kisarah
scripts: story/dom2Kisarah_S*.json story/dom2Kisarah_M*.json story/dom2Kisarah_L*.json story/dom2Kisarah_X*.json story/dom2Kisarah_ending*.json

Kisarah Westfield, 17, British-born: Yu's childhood friend and a student at the practice school; polite at school,
tomboyish teaser in private. ボク, {P22}クン, katakana-sprinkled endings (〜ネ, 〜ヨ, ヤ・ク・ソ・ク), lots of ～.
Very touchy about promises; strict mother who breaks her own. Reveal (X02): Jo, the brawler who left three years
ago without keeping his promise, is why she fears Yu will leave too. ending1: girlfriend, clinging to him on the way
to school. ending2: Jo returns and demands a fist duel for her; she storms off calling them both idiots.

## DoM2 Fio
scripts: story/dom2Fio_S*.json story/dom2Fio_M*.json story/dom2Fio_L*.json story/dom2Fio_X*.json story/dom2Fio_ending*.json

Fiolina "Fio" Germi, 20, Italian exchange student (chiropractic major) in Yu's seminar for love of Japanese
culture; inventor in the engineering club who blows up the lab; clumsy, always falls. Odd over-polite Japanese:
わたし / "Fio-san" in third person, 〜です!, はわわ, "平気です、大丈夫です!" (catchphrase), 〜ですぅ. Family rule: the
head must be a soldier; she will join the army ("for world peace"). Builds "Elephant Slug" for Neogeo World (L10).
In the Orochi arc her report finds what Goenitz wanted and she is kidnapped. ending1: "Mission complete!" (kiss).
ending2: she goes home without a word, leaving a letter and her plush Peppino.

## DoM2 Chizuru
scripts: story/dom2Chizuru_S*.json story/dom2Chizuru_M*.json story/dom2Chizuru_L*.json story/dom2Chizuru_X*.json story/dom2Chizuru_ending*.json

Chizuru Kagura, 25: graduate student and priestess of Kagura Shrine, rides a big motorbike, hopeless sense of
direction, "weak to maternal instinct". 私, 〜かしら/〜わ/〜ちょうだい, ladylike, flustered when caught off guard.
Guardian of the Yata Mirror (Orochi arc). Rival: biker boss Sho Kirishima. ending1: she has only ever protected
others; now she wants him to protect her (kiss). ending2: her twin Maki's "quiz" fails him; Chizuru says goodbye.

## DoM2 Mary
scripts: story/dom2Mary_S*.json story/dom2Mary_M*.json story/dom2Mary_L*.json story/dom2Mary_X*.json story/dom2Mary_ending*.json

Blue Mary, 25, American: a top agent in town "for work", with her dog Anton; old friend of King. Cool, curt, drops
English (Hi, boy / Are you ready? / Good night), 私, 〜わ/〜よ, calls Yu "boy". The job: a protected disk and a
client she finally meets (L10); the president is involved. ending1: the job is saved and she keeps her real name,
Mary Ryan, for Yu alone. ending2: the disk's data is lost on the last password try; she leaves ("Bye").

## DoM2 Mature
scripts: story/dom2Mature_S*.json story/dom2Mature_M*.json story/dom2Mature_L*.json story/dom2Mature_X*.json story/dom2Mature_ending*.json

Mature: secretary to the university president, with Vice; holds Yu's failing grade over him, dances all night at
NESTS on Fridays, plays pranks. Haughty-sultry お姉さん: 私, 〜かしら, よくってよ, ホホホ, "I'll teach you hands-on".
Vice says the university faces a change and Mature is torn between pushing it and protecting the school (L10).
ending1: after one last prank she gives him "a grown-up kiss". ending2: Mature and Vice shut him out of the truth
("see you at NESTS on a full-moon night").

## DoM2 Athena
scripts: story/dom2Athena_M*.json story/dom2Athena_L*.json story/dom2Athena_X*.json story/dom2Athena_ending*.json

Athena Asamiya, 20, now a world top idol, back in town for a concert. Yu was her classmate in 3rd year at Seirei
Academy.
Here she calls him {P11}くん and he calls her by surname: Asamiya (麻宮). Reveal (L10): she dated Daichi (大地,
plain text here, the DoM1 hero) but he broke up with her a year ago; she mistook Yu for him. ending1: dating amid
paparazzi, "2 hours, 11 minutes and 29 seconds" of free time. ending2: the manager calls Yu spineless; she chooses
to stand alone first.

## DoM2 Orochi arc
scripts: story/dom2Orochi_S*.json story/dom2Orochi_M*.json story/dom2Orochi_L*.json story/dom2Orochi_X*.json

The serious side plot (the "Orochi chapter"). Mary hunts Yashiro, Shermie and Chris (Orochi agents); Goenitz, who
failed "three years ago", uses Fio's research to gather the clan, kidnaps Fio, and awakens Orochi in Shizuku (her
possessed lines are in katakana: render as a distinct, cold voice). Chizuru (Yata Mirror), Kyo and Iori fight
alongside; Mature and Vice have their own stake. Yu reaches Shizuku alone: the girl from his dream, whose hand he
"didn't fail to grasp - he ran away". `X02` epilogue: everyone back to normal summer, credits tag.

## DoM2 generic scenes
scripts: story/dom2ENC_*.json story/dom2HZR_*.json story/dom2MEZ*.json story/dom2Festival.json story/dom2Ed_*.json

`ENC_T<n>_<time>`: random encounters. `HZR_<place>`: "nobody here" visits. `MEZ01-03`: Kyo/Iori events (class rep
委員長, female, 〜ですわぁ). `Festival`: July 17, every heroine. `Ed_*`: no-heroine endings with Iori, Kyo, Shermie,
Vice.

# DoM3 - Edo period, Oedo

**Premise.** Dainosuke Murakami ({P22}; surname {P11}), a ronin who ran from his samurai family in Kyoto a year
ago; sleeps outdoors, can't hold his drink, wears a sword "for show" and won't fight, yet disarms a swordgirl in a
blink. Voice: plain young samurai, 俺, stiff period touches (うむ, むぅ, 御免こうむる); light archaic flavour.

**Calendar.** July 1-2 prologue; town festival (`dom3Festival`); a birthday party (`dom3Birthday`); training days.

**Places.** Mt. Neoji (ねおじ山); Musasabi-ya (むささび屋) tea house, which by evening becomes the Mitsubachi-ya
(蜜蜂屋) geisha house upstairs; Haohmaru's run-down temple, Kokain-in (枯華院), where Mikoto lies sick; the terakoya
(Saya: English, Ukyo: senryu); Mina's riverbank; Iroha's house; Kamui Kotan (Nakoruru's village).

**Recurring side characters.**
- Haohmaru (覇王丸) - male, lives at the temple, sword-busker; べらんめぇ: 俺, おめぇさん, 〜ねぇ, 〜だぜ, hearty.
- Kyoemon (狂エ門) - male thug, hot-tempered (オレ様, テメェ, 〜じゃねーぞ), not bad underneath; becomes a rival-pal.
- Ukyo Tachibana (橘右京) - male, consumptive, coughs blood; teaches senryu, all-female students and groupies;
  拙者, speaks in broken fragments (……故……御免).
- Genjuro (幻十郎) - male, scarred back, slashes people when in a mood; terse 俺, 〜ぬ, contemptuous.
- Rimururu (リムルル) - female, Nakoruru's little sister; 姉様, calls him おぽんち ("airhead"), childish.
- Galford (ガルフォード) - male, American ninja, キミ, "NOOO!", rival for Nakoruru.
- Yuga (ユガ) - male villain, 我/おぬし/〜べし, archaic and hollow; behind the Iroha, Shiki and Shino climaxes.
- Gaira (骸羅) - male monk, Haohmaru's friend, rough. Mikoto's grandfather (和狆, suggested "Wachin", reading
  unverified) - male, old man's じゃ/のう.
- Shino's grandfather (祖父) - male, わし/じゃ, head of a ninja clan.
- Kuroko (黒子) - referee of duels.
- Animals: Mamahaha (ママハハ, Nakoruru's hawk), Chample (チャンプル, Mina's creature, cries "Minaa"), Tetsunosuke
  (鉄之介, Rinka's blue critter, "Jiji!"), Poppy (パピィ, Galford's dog).

## DoM3 prologue
scripts: story/dom3OP_*.json

July 1: crane, Nakoruru, Shino's five-mon "free" dumplings, Haohmaru, Rinka vs Kyoemon, the sick Mikoto, the
geisha Chiyo. July 2: Mina and Chample; Saya and Ukyo at the terakoya; Genjuro slashes him; Shiki finds him, Chiyo
dresses the wound; Iroha asks to live with him. He stays.

## DoM3 Nakoruru
scripts: story/dom3Nakoruru_S*.json story/dom3Nakoruru_M*.json story/dom3Nakoruru_L*.json story/dom3Nakoruru_X*.json story/dom3Nakoruru_ending*.json

Nakoruru, 18, Ainu shrine maiden of Kamui Kotan, lives on Mt. Neoji with Rimururu and Mamahaha; hears the voice of
nature. わたし, gentle polite (〜ですよ, 〜ですね), playful scolding (おしおき). Torn between duty and love (her
"wind" voice taunts her, X04). Climax: a monster (腐れ外道) eating people is the father of a girl, Hakana (儚); he
cuts it down. ending: he walks with her to Kamui Kotan, planning to take her home to his parents someday.

## DoM3 Shino
scripts: story/dom3Shino_S*.json story/dom3Shino_M*.json story/dom3Shino_L*.json story/dom3Shino_X*.json story/dom3Shino_ending*.json

Shino, the Musasabi-ya's "poster girl": cheeky, money-minded, bad cook. あたい, 〜さ/〜よ, "the lovely Shino-chan".
Big reveal (L10): she and the geisha Chiyo (あちき, 旦那, 〜ですかい/〜でさぁ, sly) are the same woman - and a
ninja. Before L10, keep them two people. Her grandfather heads the clan; Yuga opens a black gate; clan law says
an outsider who learns the secret must have his memory erased. ending: he becomes a ninja-in-training, works in
both shops, firmly under her thumb.

## DoM3 Mina
scripts: story/dom3Mina_S*.json story/dom3Mina_M*.json story/dom3Mina_L*.json story/dom3Mina_X*.json story/dom3Mina_ending*.json

Mina Majikina, 21, from the Ryukyu Kingdom: lives by the river with Chample, shunned by townsfolk as a foreigner.
わたし, short broken sentences with many "……", "go away", "I hate everyone". Her parents left her; she is a demon
exorcist (妖滅師). Climax: Chample goes missing and turns into a monster she must destroy; Dainosuke refuses to let
her. ending: Chample is back; "Mina, Chample and me" as a family of three.

## DoM3 Rinka
scripts: story/dom3Rinka_S*.json story/dom3Rinka_M*.json story/dom3Rinka_L*.json story/dom3Rinka_X*.json story/dom3Rinka_ending*.json

Rinka Yoshino, 17: tomboy swordgirl with her late father's sword and Tetsunosuke, hates samurai, picks fights to
protect the weak, lives with Saya. あたし, あんた/おまえ, rough boyish (〜だよ!, 〜しな!, うるさい!). Her father
founded the Muso Yuun-ryu (夢想夕雲流) style; a former oniwaban (元御庭番衆, 銃士浪) tells her the truth about him.
Dainosuke trains her; she shows up in a pretty kimono (L10). ending: they race to his family home in Kyoto to revive
her father's style together; he admits he is a runaway samurai heir.

## DoM3 Saya
scripts: story/dom3Saya_S*.json story/dom3Saya_M*.json story/dom3Saya_L*.json story/dom3Saya_X*.json story/dom3Saya_ending*.json

Saya, 22, from England: teaches English at the terakoya, Rinka's guardian-friend. Flirty big sister: ワタシ, katakana
on random words (アラ, ヤァネェ, カシラ, イイ男), ☆, calls him "{P22}-chan" ("cute"); he stumbles over "Eggeresu"
English. Reveal: real name Sasha; she leaves for England to visit her mother's grave (one route bully: 夜血).
ending: he goes abroad with her, mangling "forever together".

## DoM3 Mikoto
scripts: story/dom3Mikoto_S*.json story/dom3Mikoto_M*.json story/dom3Mikoto_L*.json story/dom3Mikoto_X*.json story/dom3Mikoto_ending*.json

Mikoto: bedridden girl at Haohmaru's temple, raised by Haohmaru, Gaira and her grandfather. わたくし, {P11}様,
〜ございます/〜ませ, refined and self-effacing. Reveal: her "illness" is a demon (悪魔) living in her that speaks
through her in archaic court-lady speech (ワラワ, ソナタ, 〜かえ, ホホホ); a one-eyed man (隻眼の男, ワシ, オゥ) chases
her. Haohmaru reveals her parents truly loved each other. ending: cured, she outwalks him on the road to Kyoto to
meet his parents.

## DoM3 Shiki
scripts: story/dom3Shiki_S*.json story/dom3Shiki_M*.json story/dom3Shiki_L*.json story/dom3Shiki_X*.json story/dom3Shiki_ending*.json

Shiki: Chiyo's fellow geisha at the Mitsubachi-ya, wears an eyepatch, who found Dainosuke bleeding. 私, languid,
nihilistic (いずれは……消える運命), short sentences with "……". She is thrown out of the geisha house and turns to a
banned drug (L10); Yuga calls her "my doll" and tries to take her back; Genjuro is tied to her past. ending: she and
Dainosuke are married with a baby.

## DoM3 Iroha
scripts: story/dom3Iroha_S*.json story/dom3Iroha_M*.json story/dom3Iroha_L*.json story/dom3Iroha_X*.json story/dom3Iroha_ending*.json

Iroha: the girl who insisted on serving Dainosuke as 旦那様 and gives her name haltingly ("I... ro... ha"). 私,
devoted maid-wife politeness (〜ませ, 〜くださいまし), cooks, cleans, weaves. Late reveal (never state early): she is
the crane he freed, and the magic breaks if he finds out. Yuga wants the cloth she weaves. ending: she stays as his
wife, keeping her one lie.

## DoM3 generic scenes
scripts: story/dom3TrainingMain.json story/dom3TrainingSTR.json story/dom3TrainingINT.json story/dom3TrainingANG.json story/dom3ENC_*.json story/dom3HZR.json story/dom3Festival.json story/dom3Birthday.json story/dom3ED_*.json

`Training*`: stat training with Haohmaru, Ukyo, Genjuro. `ENC`: random encounters. `HZR`: misses. `Festival`:
every heroine. `Birthday`: party led by Kyoemon. `ED_*`: no-heroine endings (Genjuro, Haohmaru, Haohmaru+Ukyo,
Kyoemon, Rimururu, Ukyo); `ED_Jiketu`: he blames himself and draws his blade (seppuku bad end).
