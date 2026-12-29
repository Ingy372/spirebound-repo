# Questions for Jay

How this works: each question has Claude's recommendation. Claude assumes the recommendation and keeps working. To answer, write under "Jay's answer" (a word or two is fine). Answered questions get moved to the bottom.

---

## Open

*Questions still waiting for Jay. A word or two each is enough. Answered ones move to the bottom.*

### Q202. Make the basic mana potion cheaper? (2026-12-27, roadmap PL1)
All four classes were measured on the same grounds at level 15. Monsters drop about the same gold for everyone; the casters lose it on mana potions (56 gold each). Extra free mana up to level 20 helped, but less than expected: averaged over three grounds the Mystic now keeps about 400 gold an hour and the Arcanist still loses about 1,900, while the Vanguard keeps about 4,100. Your target for casters is about 30% of the Vanguard, so about 1,200.
- **Recommendation (changed 2026-12-28): leave the price at 56.** The level 15 numbers above counted only gold the testers managed to pick up with overfull bags. Counted from what really drops, all four classes on the same four grounds at level 18 kept, gold an hour: Vanguard 3,150, Ranger 3,090, Arcanist 1,510 (48% of the Vanguard, target about 30%), Mystic 4,620 (147%). The casters are at or above your target already, so a cheaper potion would push them further from it. One 15-minute hunt a ground, so a guide and not proof (`docs/playtests/measure/four_l18.md`).
- **Waiting on:** Jay plays a caster himself first (2026-12-28: "before we adjust the price i would like a real person to play and confirm that it should be dropped"). The price stays at 56 until then.
- **Other way:** if a caster still feels broke when you play one, sell the basic mana potion for 28 in every shop.

### Q203. Should fishing go back to plain Tibia fishing? (2026-12-28, roadmap SH5)
Jay, 2026-12-28: "thats not how tibias fishing works. you just click your pole and use with, get the cross hairs and click on the water. you either got the fish or you didnt. did you build a new system?" Yes, Claude did: you still use the rod on the water, but if something takes the bait you see "Something is biting!" 2 to 6 seconds later and must use the rod again within 3 seconds to land it. It was built so nobody can fish while away. No bobber is drawn anywhere in the game.
- **Recommendation:** go back to plain Tibia fishing: one use on the water, and you got the fish or you didn't. Keep our fish, weights, fishing log, titles and derby. Drop the two bobbers from the shop and keep the two rod looks. Nothing is changed until you answer.
- **Other way:** keep the second click. It stops unattended fishing, and the bobbers would then need to be made to show on the water.

## Answered
- **Jay's answer (2026-12-28):** "you can turn on the arbiter, i want to check it out". Done the same evening: live since 22:12.

### Q204. Should the Arbiter's AI be switched on for real? (2026-12-28, roadmap AI2)
Jay, 2026-12-28: "is the arbiter system turned and and functioning off of its key still? me and absol are going to test it out tonight". Checked the same evening: the helper runs on the live server, the key answers, the wiki's "Ask the Arbiter" answers, and about 2 cents a day is spent. But the AI part has been in practice mode since it was built: it writes down what it would do and sends nothing to the game, so the events players see come from the game's own rules.
- **Recommendation:** switch it to live (one line in the settings file on this PC, then a restart of the helper only). It can start one world event about every 20 minutes while somebody is online, inside the game's hard limits, and never spends more than $2 a day.
- **Other way:** leave it in practice mode; the rule-based events go on as now. Nothing is changed until you answer.
- **Jay's answer (2026-12-28):** "you can turn on the arbiter, i want to check it out". Done the same evening: live since 22:12.

### Q200. How much gold should each class make? (2026-12-26, roadmap PL1)
Jay, 2026-12-26: "casters typically struggle to generate gold because its so expensive keeping up with their mana burn. its the cost of doing extra damage. ... typically players play a few accounts, one or two to farm gold and then mains that receive the benefits of the extra accounts. it should be SOME what fair where casters are able to generate at least a little gold, but it should not be like what a vangaurd (who takes less damage, and is able to carry more loot) who is typically the cash cow. we dont have to follow this structure as a hard rule ... im open to suggestions about this."
Today's plan does not do this: it has the casters earning about the same as the Vanguard on most grounds, for about 8% more experience. In the test runs they really lost gold on most hunts.
- **Recommendation:** gold kept after supplies, hunting alone on the same ground: Vanguard 100%, Ranger about 70%, Arcanist and Mystic about 30%, and casters gain 15 to 25% more experience an hour for it. Up to about level 20 every class makes a comfortable profit, because a new player has no second character to pay for the first. A caster who burns mana for the fastest experience may lose gold; one who hunts normally never does.
- **Jay's answer (2026-12-26):** "Yes, use that split". The targets are his now; prices and monsters are tuned to them after the levelling test has been run again.

### Q199. Monsters drawn over Tibia's figures: may they go into the game? (2026-12-26, roadmap PL4, HL9)
Tibia's artwork belongs to the company that makes Tibia. For the newest monsters, Fable took one of Tibia's monsters as a base and drew ours on top, like tracing over a picture. That is why the poses look right now. But some of Tibia's picture is still in there, so in a public game its owner could object.
It covers the Vault Warden, Keep Warden, Duskfang, the Grey Foreman, the Drowned Warden, the Deep Sentinel, the Iron Shade, Ironpurse, Patrolman Teodric and the Hornguard. The mounts made the same way are allowed on your PC only (Q165).
- **Recommendation:** put them in the game on your PC now so you can play with them. Before launch, each one is redrawn so nothing of Tibia's is left, keeping the look you approved.
- **Other way:** redraw them all now, before any go in. Slower, and it uses more of your usage now.
- **Jay's answer (2026-12-26):** "im not stressing it. 99% of servers us full tibia stuff and have no issues. leave it as it is" So these monsters go into the game as drawn and no redraw is planned before launch. Claude's call, Jay can veto: their picture files still stay out of GitHub, as Tibia's own files do, and are carried to players inside the client.

### Q198. The Crowned Aurochs falls too fast for Floor 2's final boss (2026-12-26, roadmap PL2)
Tonight the self-playing testers fought him as he is posted: one party of eight at level 55. They won in 3.2 minutes and nobody died. The Axe-Lord on Floor 1 takes a party of eight 5.5 minutes and killed one of them, so Floor 2's boss is easier than Floor 1's.
- **Recommendation:** raise his health from 110,000 to 180,000, which should make the fight a little over 5 minutes; his hits stay as they are. The testers fight him again before it goes into the game. Nothing is changed yet.
- **Jay's answer (2026-12-26):** "Q198: yes". The health change is made and he is fought again by eight once the long levelling test has finished with the PC.

### Q197. May the Opus art session draw first pictures too, or do those wait for a Fable session? (2026-12-25, roadmap PL4, HL9, HL10)
On 2026-12-08 you said the first picture of any creature you judge by eye is drawn by a Fable session ("Yes, move to Fable"). The art session running now is Opus. Until you answer it keeps your rule: it makes walks, other views and installs for creatures whose first picture you have approved. The two Hornguards, three mounts and the once-a-season monsters wait, because each still needs a first picture.
- **Recommendation:** let Opus try one, the Hornguard, and judge it by eye. If it is not good enough, first pictures go back to Fable only.
- **Assumed until you answer:** your rule stands and no first pictures are drawn by Opus.
- **Jay's answer (2026-12-25):** "Let Opus try one"

### Q195. Should a hidden boss heal once it has beaten someone and everybody is gone? (2026-12-24, roadmap PL2)
Floor 1's hidden bosses keep their wounds for good. On a test copy Old Tusk stood at 6% health for ten minutes after beating a Vanguard, and the next character killed him in 4 seconds. So a boss can be worn down one death at a time, or finished off by a passer-by for the trophy. Fights: `reviews/floor1-miniboss-fights-2026-12-24.md`.
- **Recommendation:** heal it to full when nobody has fought it for a while, so a new challenger gets a whole fight.
- **Closed without asking Jay (2026-12-24):** a game-logic call, so the lead's, as Jay said on Q194: "thats a game logic question not a me question." It was already built the evening before (de43ad39): a hidden boss nobody has fought for 60 seconds is back at full health **(Claude's call, Jay can veto)**.

### Q196. Arcanists and Mystics are hardly hurt by Floor 1's hidden bosses: leave it? (2026-12-24, roadmap PL2)
Alone at the posted level, both beat Old Tusk, Hollowfang, the Briar Mother and the Drowned Warden in 24 to 70 seconds, mostly without a health potion. The Vanguard needs up to nearly three minutes and 7 to 22 potions for the Drowned Warden. Each pairing was tried two to four times, by testers.
- **Recommendation:** change nothing yet. The bosses have just been given warned attacks (FB21); look again after you or Absol have fought one with a caster.
- **Closed without asking Jay (withdrawn, 2026-12-24):** nothing for Jay to answer. No change until Jay has played one of these bosses **(Claude's call, Jay can veto)**.

### Q194. Floor 2's class quest armour was weaker than shop armour: raised to fit its level (2026-12-23, assumed until you answer)
Each class earns one armour piece on Floor 2 from Scout Lowen's quest "The Hornbreaker's Due, part 2" (five Stonehide Bulls, around level 52). These four pieces were never shown in the Upgrade window or on the wiki. The reason: our own check says no piece may be weaker than an earlier piece of the same kind, and all four were. Each was built as an ordinary Floor 1 piece plus 2 armour, so a level 52 quest reward was worse than what Highrest's armourer sells at level 32 (knight armor, 12 armour; knight legs, 8) and worse than Floor 2's ordinary finds (crown armor 13, blue robe 9, lightning robe 11).

| Piece (class) | Armour before | Armour now | What it now matches |
|---|---|---|---|
| Hornbreaker Plate (Vanguard, body) | 12 | 13 | crown armor (found, level 46) |
| Strider Leggings (Ranger, legs) | 4 | 9 | one above elven legs (8, Floor 1's best for Rangers) |
| Mesa-Weave Coat (Arcanist, body) | 7 | 11 | lightning robe (found, level 50) |
| Grazer-Hide Coat (Mystic, body) | 7 | 11 | lightning robe (found, level 50) |

This follows Floor 1, where the quest armour equals the best piece found at its level. The golden armor (14, a rare elite drop at level 56) stays the best plate body on the floor. The new numbers are in the game from commit 1a5f9c09 and count as assumed until you answer.
- **Recommendation:** keep the new values. A quest reward that is worse than shop gear from twenty levels earlier reads as a mistake, and nobody would wear it.
- **Jay's answer (2026-12-23, about 20:05):** "thats a game logic question not a me question." So it is the lead's call: the new values stand (1a5f9c09) **(Claude's call, Jay can veto)**.

### Q193. The war banner's team buff: how strong, and does it still call monsters? (2026-12-23)
You asked for the Vanguard's banner (Standard of Defiance, level 56) to be a team area buff from the flag. It now works that way: the banner stands 8 seconds where it is planted, and the planter and their party take 12% less damage while they stand within 4 tiles of it; step out and it is gone, step back in and it returns. Two things were my choice: the 12% (between the Mystic's Barkskin at 10% and the Vanguard's level 60 Guardian Stance at 20%; it does not add to other damage shields, the strongest one counts), and that the banner still calls nearby monsters onto the planter as it did before, since that was all it did until today.
- **Recommendation:** keep 12% and keep the monster call.
- **Jay's answer (2026-12-23, about 20:05):** "i didnt know the war banner was the new monster challenge spell. it should not be a combined effect. i honestly think we should keep exeta res (the spell tibia used for challenge monster) and the effects with it. tibia players know it, know its mechanics and how its works. i would save the war banner for a different thing entirely, like the buff you suggested." So the banner is a team buff only and calls no monsters; the challenge stays Tibia's own spell (Rally Cry works and looks like Tibia's challenge, with its effect). The 12% stands as the buff. The spell session builds it (DESIGN 5.3b).

### Q192. Eight small loopholes from today's exploit review that are choices, not bugs (2026-12-23, roadmap CR8)
Today's exploit review (`docs/reviews/exploit-review-2026-12-23.md`) fixed eleven real holes. These eight are ways to get a bit more than intended that could also be how you want the game to work. Nothing changes until you answer; one letter each is enough ("a yes, b no...").
- **(a) Party tasks:** four friends on the same hunting task each get the task's full experience for the same kills. *Recommend: keep* (it makes hunting together worth it).
- **(b) Companions hired cheap:** a companion costs the price of the level you hire it at, and its hour only runs while it is out, so one hired at level 8 can be used at level 60 for a fraction of the price. *Recommend: change* (the hire ends after a real day).
- **(c) House portal fees:** moving your portal costs more each time, but a new house starts the count again. *Recommend: keep* (buying a house costs more than the fees saved).
- **(d) Alts and house portals:** your other characters may use your paid house's portal past the floor and level gates. *Recommend: change* (they need the floor and level like a guest).
- **(e) Late rent:** paying overdue rent buys a full week from the day you pay, so paying late saves about half the rent. *Recommend: change* (the week runs from the due date).
- **(f) Snowball Fight:** a player who joins, scores and walks off still gets the prize at the end. *Recommend: keep* (it's a light event).
- **(g) Salt and reed:** the daily gathering limit is per character, so several characters gather more (reed sells for 8 gold). *Recommend: keep* (about 48 gold a day per character).
- **(h) The paid-house refund:** a paid house can be refunded within 72 hours, so a player can try the manor's pond, garden and circle for free. *Recommend: keep* (it is how a refund works; the boss lock still applies).
- **My recommendation:** as marked above: change b, d and e; keep the rest.
- **Jay's answer (2026-12-23, about 17:30):** "Q192: yes" (as recommended: change b, d and e; keep a, c, f, g and h). beta-dress builds it under CR8 (4).

### Q191. A new reward for everyone in a floor boss's first fall, in place of the glow (2026-12-23, roadmap FB20)
You said no to the weapon glow (Q169), so it is gone. The Last Blow Shard stays. Everyone credited already gets the floor title ("Gatebreaker", "Hornbreaker"...), which others see when they look at them, and the first-kill loot. The stone in the Arrival Yard shows only the first five names. What I checked can be shown today, with no new art blocking it: an item can carry its own engraved text (the Last Blow Shard and the Arena statue already do), a reward can be sent to a player's house inbox (the Chronicle Cup already is), a stone in town can show a page of text (the Monument does), and the game can play any of its effects around a player (the auras you pick with !aura). A new line under a player's name in the game window would need client work, so I left that out.
- **A. A boss trophy for the house:** every credited fighter gets a trophy of that boss, sent to their house inbox and bound to them. Look at it and it reads, for example: "The Axe-Lord of the Stair, felled at its first fall on 23 Dec 2026 by Ana, Bo, Cyr and 9 others." Visitors to the house can read it too. It uses a Tibia trophy look until our own icon is drawn.
- **B. The Roll of First Falls:** a new stone beside the Monument lists every credited name for every floor, not only the first five, with the date and how long the fight took. The website gets the same roll, and each character's page gets the line.
- **C. A boss aura:** a new aura in !aura for each floor's first fall, played round the player when they pick it. It is easy to see, but close to the glow you turned down.
- **My recommendation:** A. It is a keepsake people show off in their houses, every credited fighter has a copy, and it needs nothing the game cannot already do. B costs little and could come with it. I build nothing new until you answer.
- **Jay's answer (2026-12-23, about 17:30):** "Q191: yes" (A: a boss trophy for the house, sent to every credited fighter's house inbox, bound, engraved with the boss, the date and the names). The combat session builds it.

### Q190. House prices on Floors 3 to 10 per tile (2026-12-23, roadmap R10c)
The price of a gold house is set per floor so that a typical house in that floor's town costs about 8 hours of the gold its hunting grounds give. Floor 1 keeps the old price, 1,000 a tile. Bought today in the client: Ledge Row 1 in Highrest, 43 tiles, 133,300 gold. The price per tile looks odd, because Floor 2 is dearer per tile than Floors 3 and 4:

| Floor | Gold an hour (after supplies) | Typical house | Price per tile | Typical house costs |
|---|---|---|---|---|
| 1 | 1,756 | 25 tiles | 1,000 | 25,000 (14 hours) |
| 2 | 9,718 | 25 tiles | 3,100 | 77,500 (8 hours) |
| 3 | 11,939 | 43 tiles | 2,200 | 94,600 (8 hours) |
| 4 | 14,460 | 43 tiles | 2,700 | 116,100 (8 hours) |
| 5 | 17,306 | 43 tiles | 3,200 | 137,600 (8 hours) |
| 6 | 20,283 | 43 tiles | 3,750 | 161,250 (8 hours) |
| 7 | 27,397 | 43 tiles | 5,100 | 219,300 (8 hours) |
| 8 | 25,996 | 43 tiles | 4,850 | 208,550 (8 hours) |
| 9 | 32,383 | 43 tiles | 6,000 | 258,000 (8 hours) |
| 10 | 41,073 | 43 tiles | 7,650 | 328,950 (8 hours) |

- **Why:** it isn't a slip. The typical house gets dearer on every floor except Floor 8. Floor 2's tiles cost more because Highrest's real houses are small (typically 25 tiles), while Floors 3 to 10 still have stand-in towns of six 43-tile houses. When those towns are built, their price per tile is worked out again from their real houses. Floor 8 sits below Floor 7 because its hunting earns a little less an hour; that will be looked at when Floor 8 is designed.
- **A. Keep the rule:** a typical house is 8 hours of its floor's gold, so the price per tile follows each town's own houses.
- **B. Price per tile always rises:** each floor's tile at least as dear as the floor below. A big house on Floor 2 would then be cheaper than the rule says.
- **My recommendation:** A, no change. The odd row comes from stand-in towns and fixes itself as they are built. Nothing changes until you answer.
- **Jay's answer (2026-12-23, about 17:30):** "Q190: yes" (A: no change; a typical house stays 8 hours of its floor's gold, and each town's price per tile is worked out again when its real houses are built).

### Q189. What renting an inn room costs (2026-12-23, roadmap QA24)
In Q20 you asked for "cheap rentable rooms in each town's inn". A test character rented The Lantern and Lark's room 1 today in the real client. It works, but renting it costs **13,000 gold up front**, because a room is priced per tile like any house (13 tiles at Floor 1's 1,000 gold a tile), plus 150 gold a week. A new climber at level 20 rarely has 13,000 gold.
- **A. As built:** 13,000 gold up front, then 150 a week.
- **B. Four weeks' rent up front:** a room costs 600 gold to take (room 1; each room four times its weekly rent), then 150 a week. Cheap, as Q20 said, and still a choice to make.
- **C. Rent only:** nothing up front; the first week's 150 is paid at once.
- **My recommendation:** B. A room is the cheap step before a house, and 600 gold is about a third of an hour's hunting at that level. Nothing changes until you answer.
- **Jay's answer (2026-12-23, about 17:30):** "Q189: yes" (B: a room costs four weeks' rent up front, 600 gold for room 1, then 150 a week). beta-dress builds it.

### Q169. The rewards for a floor boss's first fall: the weapon glow and the Last Blow Shard (2026-12-23, roadmap FB8)
DESIGN 3.2 promised these two and they were never built. They now are:
- **The boss glow:** everyone credited with the first kill of a floor boss (the Axe-Lord, the Crowned Aurochs, and later floors' bosses) gets a slow gold shimmer on the weapon in their hand. It is theirs for good: it moves to whatever weapon they pick up and leaves the one they put down. It is only a look: no stats.
- **The Last Blow Shard:** whoever strikes the last blow gets one, with their name on it. It is bound to them: it cannot be traded, dropped or handed over, and nobody else can use it. At the Weaponsmith it takes the place of all the shards one tier-up of that floor's gear needs (the gold is still paid).
- Anyone offline at the kill gets theirs at their next login. The shard gets an icon of its own (ART_REQUESTS); until then it borrows a Tibia crystal.
- **My recommendation:** keep both as built.
- **Other ways:** the glow only on the weapon held at the kill (it would be lost when they change weapons), or the shard as a tier-up of its own with no gold.
- **Jay's answer (2026-12-23, about 10:00):** "I would prefer to answer after seeing."
- **Jay (2026-12-23, afternoon):** "q169 still waiting to see the glow".
- **Jay's answer (2026-12-23, about 13:10):** **No** to the glow: "for weapon glow, that is not a good reward. i was imagining the weapon the character was holding would be glowing. either way i dont like it as a reward upon seeing it. we will need something different." The glow is to be removed and a different first-kill reward proposed in a new question.

### Q181. What should be the one big sight on Floor 3 that people take screenshots of? (2026-12-23, roadmap FX1)
All three can be built; this picks the one that gets the most time.
- **(a) The Crown.** You climb the inside of the town's tree and step out above the fog into full sun, with the town's roofs and lamps below you.
- **(b)** *(The broken Spire: dropped by Jay, see his answer.)*
- **(c) The lake of lights.** Lantern Mere at night, with the town's lamps reflected all over the water.
- **My recommendation:** (a). After hours in the fog, sunlight is a reward, and every player can reach it on their first day. I assume (a) until you answer.
- **Jay's answer (2026-12-23, about 12:30):** "i would want to see a sample or example of A and C. the broken spire wouldnt fit, according to the lore player are already in the tower and climbing."
- **Jay's answer (2026-12-23, about 13:10):** "Q181: yes" and "WOW nice job on both, thats a hard pick. im going to lean towards A though, you were right on your call. seeing in game, that looks awesome. the lake of lights would be a really cool event fishing area, quest area, or nice area to own a luxury house." (a), the Crown. The lake of lights stays in the design as a place: a fishing event spot, a quest area or luxury housing.

### Q188. A party holds at most 8 players: how big is a raid? (2026-12-23, PL2 boss fights; write-up `docs/playtests/2026-12-23-pl2-group-rules-bosses.md`)
The game lets a party have at most 8 players ("That party is full"). Our raid plans count more: the Axe-Lord was set for "about 8-10 level-30s" (Q78, "Keep him a raid"), the Crowned Aurochs for ten, Floor 3's Sleeping Trunk for about ten (Q175). Under your group rules (one party, ready in the temple, tank first), a ninth or tenth player is outside the party.
What the test fights showed (Pilot test characters, by your group rules):
- Four at level 30 cannot kill the Axe-Lord: the best try left him at 21%, and the healer ran out of mana potions.
- Nine at level 30 (eight in the party, one outside) killed him with no deaths, the tanks never below 47%. He started at 74%; his full health at that pace is about 5 minutes.
- Eight at level 55 killed the Horn Brute in about 3 minutes, nobody below 80%, and took a quarter of the Crowned Aurochs' health in 30 seconds before the run stopped.
The choices:
- **(a) A raid is one party of eight.** The two raid bosses are judged for eight, and retuned only if eight cannot fairly do it; Floor 3's boss is planned for eight too.
- **(b) The party cap rises to ten.** Raids stay at the sizes planned; shared experience is split ten ways.
- **(c) Two parties may share a raid boss room,** each getting the kill and its loot. Bigger raids, but two groups of strangers can get in each other's way.
- **My recommendation:** (a). Eight is already a big group to gather, the Axe-Lord looks fair for eight from what we saw, and nothing in the game has to change. I assume (a) until you answer: the next fights are played with eight.
- **Jay's answer (2026-12-23, about 13:10):** "Q188: yes". (a): a raid is one party of eight.

### Q183. May a rare pet be bought from another player? (2026-12-23, roadmap FX1)
The strange warm egg from Floor 1's Burrow Moles can already be traded, and it hatches into the rarest-looking pet.
- **(a) The egg can be sold, a hatched pet never.** A new player who finds one has something a level 80 player will pay well for.
- **(b) Nothing can be sold:** only the finder can hatch it. Purer, but it takes away a trade that exists today.
- **(c) Everything can be sold,** grown pets too.
- **My recommendation:** (a). I assume (a) until you answer.
- **Jay's answer (2026-12-23, about 13:10):** "Q183: yes". (a): the egg can be sold, a hatched pet never.

### Q176. Floor 3's plants grow back: how hard should that bite? (2026-12-23, roadmap FX1)
Moss Crawlers and Rootbound Husks heal 3% of their health every 4 seconds. Fire, frost, holy light or a bleeding cut would stop it for 8 seconds, so every class has an answer.
- **(a) Gentle.** Only that slow healing. A kill takes about 10% longer if you ignore it.
- **(b) Gentle alone, sharp in groups.** The same slow healing, and in the group grounds a husk that is nearly dead sinks its roots and heals fast for a few seconds, so the whole party has to finish it at once.
- **(c) Harsh everywhere.** The healing is more than doubled, and a player without the right spell can hardly kill a plant.
- **My recommendation:** (b). Solo players stay happy, and groups get something to shout about. I assume (b) until you answer.
- **Jay's answer (2026-12-23, about 13:10):** "Q176: yes". (b): gentle alone, sharp in groups.

### Q175. Floor 3's floor boss: what kind of fight should the Sleeping Trunk be? (2026-12-23, roadmap FX1; design `docs/superpowers/specs/2026-12-23-floor3-monsters.md`)
A raid of about ten players at level 85 meets it at the end of Floor 3.
- **(a) A tree that wakes up.** A stump as wide as a house, rooted in the middle of the hall. It never moves; the room is the fight. Roots shoot out like the spokes of a wheel, the raid splits up to cut thick roots that heal it, and it yawns some players to sleep until a friend walks over and wakes them.
- **(b) A walking giant.** It pulls itself out of the ground and stomps after the tank, more like the Crowned Aurochs.
- **(c) A quiet fight.** It stays asleep while the raid is careful, and loud spells wake it. Unusual, but strangers in a raid would ruin it for each other.
- **My recommendation:** (a). Nothing on Floors 1 or 2 plays like it, and waking a friend is something people remember. I assume (a) until you answer.
- **Jay's answer (2026-12-23, about 13:10):** "Q175: yes". (a): a tree that wakes up.

### Q174. How big should pets be, the new thing Floor 3 brings? (2026-12-23, roadmap FX1 and FU1; design `docs/superpowers/specs/2026-12-23-floor3-life.md` part 1)
Isla at Hearthgate's kennel already promises pets for Floor 3. A pet is a small animal you find, raise and name. It walks with you, in town too, and hides by itself whenever there is a fight.
- **Small:** three kinds, grown from the start, one trick each. About 3 sessions of building.
- **Medium:** six kinds. Three for anyone with patience, one found back on Floor 2, two rare: one hatches from Floor 1's strange warm egg, one follows you out of the floor boss's hall. They grow from little to grown, learn tricks, and bring back small finds from every hunting ground on Floors 1 to 3. About 5 sessions, plus 12 small drawings.
- **Large:** twelve kinds with colours, breeding and pet shows. 12 sessions or more, and it would hold up Floor 4.
- **My recommendation:** medium. There is something to raise and to show off, and breeding can still come later. I assume medium until you answer.
- **Jay's answer (2026-12-23, about 13:10):** "Q174: yes - hold off on breeding. that could come in future updates possibly." Medium, with no breeding.

### Q173. The two ten-minute events: Snowball Fight and Quick Last Man Standing (2026-12-23, roadmap J9)
Between the world events (every 3 hours) there are now two short events. Every number is my call:
- **When:** 45 minutes after each world event, a Snowball Fight. 45 minutes before the next one, a Quick Last Man Standing if 4 players of level 10+ are online, otherwise another Snowball Fight. Both need at least 2 players online. The Tower Quiz keeps its weekend slot halfway.
- **Snowball Fight (10 minutes, in any town):** say `!snowball` to join, then `!snowball` to throw at the nearest other thrower within 6 tiles (every 2 seconds, 3 in 4 hit). The same target scores again only after 10 seconds. No damage, nothing lost. The best three get gold as the Tower Quiz pays: all of it, half and a quarter (up to 2,000 / 1,000 / 500).
- **Quick Last Man Standing:** the arena's own equal-footing fight with a 2-minute sign-up (`!arena join`), from level 10, at most 6 minutes of fighting. The winner gets gold (50 per level, up to 2,000). The Arena Victor title and the statue stay with the evening arena events.
- **Friends test:** the Arena is switched off for the friends test, so until it is switched on that slot is always a Snowball Fight.
- **Played:** two characters in Hearthgate: 2 and 3 points, paid 500 and 1,000. Two level-30 Vanguards in the Quick run: the winner was paid 1,500 after about 3.5 minutes of fighting.
- **My recommendation:** keep it as built.
- **Jay's answer (2026-12-23, about 13:10):** "Q173: yes". Kept as built.

### Q182. Should a pet make its owner stronger? (2026-12-23, roadmap FX1)
- **(a) No.** Company, tricks and small finds worth about 100 gold an hour. A rare pet is only rarer, never better.
- **(b) A little.** For example 1% more gold or a little more carrying room, the same for every pet.
- **(c) Yes,** each kind with its own bonus. Then everyone needs the best one, and parties turn away people without it.
- **My recommendation:** (a). I assume (a) until you answer.
- **Jay's answer (2026-12-23, about 12:30):** "i love the idea of pets have effects but for now lets shelf the idea. we have enough to work with and balance at the moment. so answer A"

### Q180. How thick should Floor 3's fog look? (2026-12-23, roadmap FX1; part 4 of the same design)
This is only the look, not whether monsters can hide in it (that is Q177). The fog has not been tried in the real client yet; the picture is a mock-up.
- **(a) A thin haze.** You notice it at the edges of the screen.
- **(b) Drifting fog.** Clear for about three tiles round you, thicker toward the edges, and lanterns shine through it. Thinner in town, thicker in a few wild places, none in caves.
- **(c) Thick fog everywhere.** The strongest mood, but tiring after an hour, and hard on people with weak screens.
- **My recommendation:** (b), with a setting to turn it down or off. I assume (b) until you answer.
- **Jay's answer (2026-12-23, about 12:30):** "yes" (b, drifting fog, with a setting to turn it down or off).

### Q179. What should Rootwell, Floor 3's town, look like? (2026-12-23, roadmap FX1; design `docs/superpowers/specs/2026-12-23-floor3-design.md` part 6)
- **(a) One giant hollow tree.** The temple, depot and bank are inside a tree as wide as two screens. Its five roots run out through the town as walls, streets pass under them, and rope bridges link the rooftops.
- **(b) A town in the treetops.** Everything stands on platforms up in the branches. Striking, but every trip to the bank means stairs, and nobody sees the crowd from the ground.
- **(c) A lamplit village among ordinary big trees.** The safest to build, and the most like towns players have already seen.
- **My recommendation:** (a). It looks like nothing on Floors 1 or 2, and everything you need is still a few steps apart on the ground. I assume (a) until you answer.
- **Jay's answer (2026-12-23, about 12:30):** "yes" (a, one giant hollow tree).

### Q178. How fast should levels come from 61 up? (2026-12-23, roadmap FX1; design `docs/superpowers/specs/2026-12-23-floor3-monsters.md` part 6)
**What is wrong today:** the game multiplies the experience of every kill. The multiplier is 3 up to level 60 and jumps to 15 at level 61. Floor 3's monsters were made weak in experience to fit the 15, but Floor 2's were not. So from level 61, Floor 2 pays nearly twice as much an hour as Floor 3. Someone who stays on Floor 2 goes from 60 to 90 in about 9 hours; someone who climbs needs 16. Nobody sensible would climb.

**The fix:** one lower multiplier from level 61 up, on every floor, with the monsters of Floor 3 and up worth more to match. Your planned hours stay the same either way: 16 for Floor 3, 18 for Floor 4, 22 for Floor 5, and so on up to 45 for Floor 10. What changes is how much better the next floor pays, and how tempting it is to go up too early:

| | Today | (a) 4 times | (b) 3 times |
|---|---|---|---|
| Hours from 60 to 90 on Floor 3 | 16 | 16 | 16 |
| The same levels if you stay on Floor 2 | 9 | 30 | 40 |
| A level 45 player who goes up to Floor 3 early earns, against Floor 2 | half | 1.8 times | 2.3 times |

- **(a) 4 times from level 61.** Floor 3 is clearly the better place from 61, and a level 45 visitor gets a good reward for a real risk.
- **(b) 3 times all the way,** the same as before level 61. Simpler, but strong friends could pull a level 45 player through Floor 3 at more than twice the normal speed, and much of Floor 2 would be skipped.
- **My recommendation:** (a). The Floor 3 design uses 4 as its working number. Nothing in the game changes until you answer, because the hours and rates are yours.
- **Jay's answer (2026-12-23, about 12:30):** "yes" (a, 4 times from level 61: his go for the number).

### Q177. Should Floor 3's fog hide monsters? (2026-12-23, roadmap FX1)
- **(a) No.** The fog is only a look.
- **(b) In some places.** In marked patches of thick fog, a Fog Lurker cannot be seen until you are 3 tiles away. A small puff of fog gives it away if you watch for it, and a Ranger's Keen Sight shows it sooner. Everything else stays visible.
- **(c) Everywhere.** The whole floor has short sight and any monster can step out of the fog.
- **My recommendation:** (b). You get the jump scare without the whole floor feeling unfair. I assume (b) until you answer.
- **Jay's answer (2026-12-23, about 12:30):** "yes" (b, Fog Lurkers hidden in marked patches of thick fog).

### Q185. The workshop bench in houses: keep it cut? (2026-12-23, roadmap 3.5b and J5c)
In Q57 (8 Dec) you took my recommendation to shrink crafting and to cut the house workshop bench and the garden. Crafting today is five people in town who turn monster materials and a fee into arrows, potions, runes and the hunter outfit's two addons. All five were played today by test characters and work. One fault was fixed: if you couldn't carry what you ordered, the goods used to fall on the floor.
- **A. Strike it (as you said in Q57):** no bench. Crafting stays at the five townspeople, and houses keep their oven for cooking.
- **B. A small bench:** one in each estate and the manor. It makes the same things as the townspeople, at the same price, without the walk to town. It's handy, but adds nothing new.
- **C. A full workshop:** house-only recipes that turn materials into decorations for your own house (rugs, lamps, trophies). It gives materials a second use and houses more life, but it's a new system to build, with art for every piece.
- **My recommendation was:** A, keeping your Q57 answer. If you'd like houses to be busier, C is the one worth building, after the beta.
- **Jay's answer (2026-12-23):** "yes, same as last answer as well". The bench stays cut and is struck from the housing table.

### Q186. Gardens at home: strike them, planters, or a full garden? (2026-12-23, roadmap HB6b)
The housing plan promises a garden in gold mansions, the estates and the manor, and a fish pond in the manor. In Q57 you cut the garden along with the workbench, but the housing table still lists it, so here are the three sizes:
- **A. Strike it:** gardens stay as decoration (beds of flowers, no harvest), and the housing table is changed to say so.
- **B. Small planters:** two to four planters per garden. You plant a seed bought from a townsperson, and a day later you pick a cooking ingredient (truffles, sling herbs, bramble berries, honeycomb). That's one trip a day, it feeds the cooking you already have, and nothing is sold for more than it costs. The manor's pond gives one fish a day the same way.
- **C. A full garden:** soil you dig and water, crops that grow in stages and can wilt, many seeds, and garden-only dishes. It's a farming game inside the game: a big build, and it pulls players out of the tower.
- **My recommendation was:** B. It makes the garden do something, as "houses do things" promises, using cooking you already approved, with little to build: planters, seeds and one daily timer. A is fine if you'd rather keep Q57 exactly as it stands.
- **Jay's answer (2026-12-23):** "yes. and to specify not every house has to have a garden. that will add another layer of 'luxury' to some homes." Option B, at chosen houses only (roadmap HB6b).

### Q187. The six once-a-season monsters: are these the six? (2026-12-23, roadmap AI2i2; the whole page: `docs/design/once-a-season-monsters.md`)
In Q125 you said yes to six monsters on Floor 1 that the Arbiter sends once a season, each to one climber hunting alone, and that leave after 10 minutes. Here are my six, one per level band:
- **Thimble, the Hedge Queen** (levels 6 to 11, Waspgrass Fields in the late morning): a pony-sized hedgehog that rolls at you and hurts whoever hits it while it's curled up.
- **Mattock, the Old Digger** (11 to 16, Burrow Hills in the afternoon): a badger that digs under you and bursts up beneath your feet.
- **The Heron King** (15 to 20, Reedmarsh at dawn): pins you with its beak and beats everyone back into the water.
- **The Glass Fox** (19 to 24, Shard Fields at night): splits into three, and only the real one leaves tracks of light.
- **The Walking Cairn** (24 to 30, the Old Quarry at dusk): throws a ring of boulders that shrinks the space you fight in.
- **The Unrelieved Watchman** (30 to 35, the Fallen Bastion at midnight): a ghost guard who fights only one climber and fades if a second one comes near.

Each one comes at its own hour of the day, so players talk about "the dawn heron". Each is about five times as tough as the band's strongest ordinary monster. Killing it always gives a trophy for your house with your name and the season on it, plus a title. It gives no power, so nobody gets stronger just by being in the right place.
- **My recommendation was:** these six, with no-power trophies and titles. Then three rough sketches of each look for you to pick from, before any is built.
- **Other ways:** drops with a little power (say, a ring with a small bonus), which players chase harder but which breaks "no bullying"; or one monster per two bands (three instead of six), half the art.
- **Jay's answer (2026-12-23, about 12:30):** "q187 doesnt make sense paired with my recorded answer given. but to answer: yes this sounds good to me." (His Q170 words had been copied under this question by mistake; they are back under Q170.) The six, with no-power trophies and titles; next, three sketches of each look from the Fable art session, no files yet.

### Q170. How much experience a hunting task pays (2026-12-23, roadmap FB18)
You said tasks should pay experience too. Each one now does, on top of its gold and task points:
- **The amount:** a fifth of the experience its kills gave. Example: the Meadow Wolf task (65 wolves) gives about 9,400 experience at level 12 from the wolves themselves, and handing it in to Rhen adds about 1,900 more. It grows with your level the same way a kill's experience does.
- **What it means:** hunting with a task earns about 20% more experience an hour than hunting without one, so taking tasks is clearly worth it. The taskmaster's list, the task window and the Journal show the amount.
- **The guard:** even someone who always hunts with a task still takes the planned time per floor, give or take: Floor 1 about 13 hours instead of 15, Floor 2 about 13 instead of 16. The balance check fails if a change would let tasks push any floor under four fifths of its planned hours.
- **My recommendation was:** a fifth, as built.
- **Other ways:** a tenth (a small bonus you barely notice), or a third (tasks become close to required, and Floor 2 drops to about 12 hours for task hunters).
- **Jay's answer (2026-12-23, afternoon):** "this is going to take more thought than just simply saying a fifth. that would make it one flat training rate always. 5 tasks and a level even at level 1000 for example. this should be more of an algorithm or something that scales as levels increase. so that its a boost to XP per hour, not the core training method."
- **Then (settled by the daily tasks below):** the lead explained that the fifth is of the task's own kills (so it already grows with the monsters a level hunts, and never a set number of tasks per level), and asking whether he still wants a curve. The fifth stays as built until he answers.
- **Jay's answer (2026-12-23):** "cyntara had a pretty nice method for scaling xp on tasks. the first 3 tasks you completed were called daily tasks, and they gave a huge chunk of xp. every task after the dailies just gave you a scaled amount of xp like you explained." and "do 1 at 100% 2 at 70% and then a fifth like we planned from there."; confirmed: "yes, three dailies total. one at 100, two at 70".
- **Built (FB18b):** each character's first three hand-ins of the day are daily tasks. The first pays as much experience as the task's kills gave, the second and third 70% of it, and every later one a fifth. It resets at the 10:00 server save, and Rhen's Dusk tasks count too. The list, the task window and the Journal show how many dailies are left and what the next hand-in pays.
- **The faster pace (Jay, 2026-12-23):** "accept the faster pace. we can always adjust later if it turns out to not be the right call". With the dailies, someone who always hunts with tasks climbs Floor 2 in about 9 to 13 hours instead of 16 (1 to 8 hours of play a day). Floor 1 takes 10 to 12.5 hours, against 15 without tasks and a target of 12. The floors keep their planned hours as the pace without tasks, and the balance check's line for task hunters is now 55% of those hours (it was 80%). The slowest case, 1 hour a day on Floor 2, comes to 57%.

### Q172. Mentor mode: how a high-level player brings a newer one along (2026-12-23, roadmap FB10)
DESIGN 6.5 and 7.1 promised Mentor mode. Normally a party shares experience only if its highest level is at most 1.5 times its lowest. It is now built, and every number is my call:
- **The switch:** only the party leader can turn it on or off (`!mentor on` / `!mentor off`, also a button in the Journal). It ends when the leader leaves or the party breaks up.
- **Who is a mentor:** anyone above 1.5 times the party's lowest level.
- **What a mentor gets:** no experience at all while it is on. Nobody can use it to level up their own character.
- **What the newer players get:** half of what a mentor would have earned from a kill, split evenly among the newer members within 30 tiles on the same floor. Never to a character on the mentor's own account (an alt).
- **Played:** a level 100 and a level 20 killed a boar with it off (the 100 earned 630, the 20 nothing), then with it on (the 100 earned 0, the 20 earned 315).
- **My recommendation:** keep it as built.
- **Other ways:** pass on all of it instead of half, or allow it only between guildmates (DESIGN's own example).
- **Jay's answer (2026-12-23, afternoon):** "Q172: yes". Kept as built.

### Q171. Blood Marks: what a kill on Contested ground pays, and what Cass sells for them (2026-12-23, roadmap FB9)
DESIGN 6.3 promised Blood Marks and a bigger drop for a victim on Contested ground (each floor's apex hunt). They are now built. Every number here is my call:
- **Earning:** each player with a real share in a kill on Contested ground (or the Deadzone inside it) gets 1 Blood Mark. None is given between guildmates, party members, players who partied together in the last 24 hours, or players on the same connection. None for a victim more than 30 levels below you, and none for the same victim again within 30 minutes.
- **Spending:** Bounty Warden Cass in Hearthgate sells 10 strong health potions for 1 mark, 10 strong mana potions for 1 mark, the title Blooded for 5 marks and the title Bloodsworn for 25.
- **Bigger drop:** each loose thing in the victim's backpack has a 15% chance to fall into the corpse, on top of the normal death loss. Bound things always stay: our own gear, named keepsakes and Last Blow Shards. A corpse holds 10 things, so at most 10 fall.
- **My recommendation:** keep it as built, and add a Contested outfit or addon to Cass's wares once the art exists.
- **Other ways:** give a mark to the last hitter only, or let marks be traded.
- **Jay's answer (2026-12-23, afternoon):** "Q171: yes". Kept as built.

### Q168. The two Underkeep bosses that open early: what each fight asks of you (2026-12-23, roadmap FB1)
The Sluice Warden (Wing 1's mini-boss) and the Drain Matron (Wing 2's boss, opens with Floor 2) were plain monsters that only hit. Each now has one thing to answer:
- **Sluice Warden:** it yells "opens the sluice!", and red marks cover two rows of every three around it. A second later the water rushes through those rows (about 90 to 160 damage). Every spot is one step from a dry row, so you read the marks and step.
- **Drain Matron:** she spits drain sickness at one climber (a green glow). Five seconds later it bursts, hitting everyone else within two tiles of them (about 180 to 300). The climber with the glow walks away from the group. It never hurts someone fighting her alone.
- Played on a test copy: a pair at level 35 killed the Sluice Warden in about 15 seconds, and four at level 50 killed the Matron in about 20, nobody dying. At their current health each trick shows only once or twice. I would keep their health as it is and see how they feel in play.
- Their health, hits and loot are unchanged. The Vault Warden and the Underkeeper open on Floors 8 and 10, so their fights wait for those floors.
- **My recommendation:** keep both as built. They teach "read the floor" and "spread out" before Floor 2's bigger fights.
- **Other ways:** a slow flood that rises over the whole den unless you stand on raised stones (needs map work), or the Matron calling drain rats that must die first (close to the Crowned Aurochs' bulls).
- **Jay's answer (2026-12-23, about 10:00, from his phone):** "yes go with recommended." Both fights stay as built.

### Q167. Backups every hour and every night, with a copy on your T7 drive? (2026-12-22, roadmap PL13)
Today the game saves a backup only when the server starts or restarts. Everything for a schedule is built and tested: an hourly backup while the server runs (the last 24 kept), a nightly one (the last 30 kept), and a copy of each on a second disk. Two things change your PC, so they wait for your yes: Windows' scheduler gets two new tasks ("Spirebound hourly backup" and "Spirebound nightly backup", which can be removed again with one command), and the copies go onto your Samsung T7 Shield drive (D:), in a folder "D:\Spirebound backups" (about 80 KB each, a few MB in all). If the drive is unplugged, the backup still happens on C: and the log notes it.
- **My recommendation:** yes to both. Later, when the server moves to a host, its own storage takes the off-machine copy; nothing needs buying now.
- **Other ways:** schedule only, no copy on D: (a broken C: drive would then lose the backups too); or a free cloud folder (OneDrive or Google Drive, if you already use one) instead of D:.
- **Jay's answer:** "Q167: yes" (2026-12-22). Both installed the same day: the hourly and nightly schedule, with a copy of each backup on the T7 drive (D:).

### Q164. Hired companions: where may they go, and do they talk? (2026-12-21, roadmap AI4)
- **My recommendation:** every hunting ground, the party caves and the Underkeep; never floor bosses' first kills, private boss halls, the Monument, first-kill loot or any title; never in PvP; idle while their hirer's cavebot is on. At launch they speak fixed lines only; free AI talk can come later under the same caps.
- **Other ways:** let them help at floor bosses after the first kill (repeat kills); or give them AI talk from the start (more cost, more to check).
- **Jay's answer (2026-12-22):** "for the questions that you had earlier. i will take your recommendations on all of them." (all seven open questions, Q158 to Q164, answered together). So the recommendation stands as the decision: Companions may go to every hunting ground, the party caves and the Underkeep; never to floor bosses' first kills, private boss halls, the Monument, first-kill loot or any title; never in PvP; they stand idle while their hirer's cavebot is on. At launch they speak fixed lines only; free AI talk can come later under the same caps. **Changed by Jay the same day, after the build (AI4) barred companions from every boss to stop them being used as free tanks:** "keep companions barred from all bosses." So companions never fight any boss, hidden beast or one-of-a-kind monster and never enter a boss room or the Oathroom, before or after a first kill.

### Q163. Hired companions: how strong, and what do they cost? (2026-12-21, roadmap AI4; design `docs/superpowers/specs/2026-12-21-hireable-companions-design.md`)
A climber in a party of one or two real players could hire up to two companions (shieldbearer, mender, striker) for an hour, to do group grounds alone.
- **My recommendation:** about 60% of a real player of the hirer's level; about 10% of an hour's hunting income per hour; each companion takes a party member's share of the experience, which is lost, so a real party earns about twice as much per head and people still look for each other.
- **Other ways:** stronger (80%) and dearer, for a smoother solo game but less reason to group; or no experience cut, only gold (solo with companions would then out-earn real groups).
- **Jay's answer (2026-12-22):** "for the questions that you had earlier. i will take your recommendations on all of them." (all seven open questions, Q158 to Q164, answered together). So the recommendation stands as the decision: A hired companion is about 60% of a real player of the hirer's level and costs about 10% of an hour's hunting income per hour; each companion takes a party member's share of the experience, which is lost, so a real party earns about twice as much per head and people still look for each other.

### Q162. Let Vesper talk through the paid AI? (2026-12-21, roadmap AI3)
Her talk would use the same small model and key as "Ask the Arbiter" (AI5), inside the same daily spending cap ($0.50 a day for everything), 15 lines per player a day. Her riddle shop works without the AI.
- **My recommendation:** yes, share the Ask the Arbiter key and cap; no extra cost beyond what AI5 already asks.
- **Other ways:** keywords only, no AI talk (free, but she reads like any other shopkeeper); or give her a cap of her own on top.
- **Jay's answer (2026-12-22):** "for the questions that you had earlier. i will take your recommendations on all of them." (all seven open questions, Q158 to Q164, answered together). So the recommendation stands as the decision: Yes: Vesper's talk shares the Ask the Arbiter key and cap (the same small model, inside the same $0.50-a-day spending cap for everything, 15 lines per player a day); no extra cost beyond what AI5 already asks. Her riddle shop works without the AI.
- **Changed by Jay (2026-12-22):** "yes, switch the models and raise the cap to $2". The one cap for everything (the Arbiter, the wiki box and Vesper) is now $2.00 a day; Vesper and the wiki box stay on the small model (Haiku 5.5); the Arbiter's decisions moved to Sonnet 5.6 and its daily report, day plan and weekly review to Opus 5.6 (roadmap AI8).

### Q161. Vesper, the AI info broker: what may she sell? (2026-12-21, roadmap AI3; design `docs/superpowers/specs/2026-12-21-ai-info-broker-design.md`)
She would talk freely in her own voice and sell riddles. You said hints must be thick riddles and nothing should point at a secret.
- **My recommendation:** she sells only the riddle a secret already has (the same text a message bottle gives), for a secret on your floor that you haven't found and nobody has sold, at half what selling it pays, one a day per character. Never a place, a direction, a plainer hint or what it pays.
- **Other ways:** she talks but sells nothing (the board stays as it is); or she also sells a second, plainer hint at a higher price (easier to find secrets, against your "incredibly difficult" rule).
- **Jay's answer (2026-12-22):** "for the questions that you had earlier. i will take your recommendations on all of them." (all seven open questions, Q158 to Q164, answered together). So the recommendation stands as the decision: Vesper sells only the riddle a secret already has (the same text a message bottle gives), for a secret on the buyer's floor that the buyer hasn't found and nobody has sold, at half what selling it pays, one a day per character. Never a place, a direction, a plainer hint or what it pays.

### Q160. Item repairs: should gear wear out at all? (2026-12-21, roadmap R10b)
The plan lists repair costs as a way gold leaves the game, but repairs only work if weapons and armour wear out, and wear is a chore (watching a bar, walking to a smith). The other half of the task, travel fees between the floor towns, is built: both towns' Runewrights now sell both towns' Waycrystals. Details: `docs/superpowers/specs/2026-12-21-gold-sinks-repairs-and-travel-design.md`.
- **My recommendation:** no repairs. Gear never wears out. The other sinks already take out enough gold (no floor floods with gold in the balance tables).
- **Other ways:** wear only from dying: the Spirebound pieces you wore are "battered" (5% weaker) until a smith mends them for about 5 minutes of hunting income each (Normal mode only). Or Tibia-style refills for the few rings and amulets that already wear out.
- **Jay's answer (2026-12-22):** "for the questions that you had earlier. i will take your recommendations on all of them." (all seven open questions, Q158 to Q164, answered together). So the recommendation stands as the decision: No repairs. Gear never wears out. The other sinks already take out enough gold (no floor floods with gold in the balance tables).

### Q159. Portuguese and Spanish: should item and monster names stay in English? (2026-12-21, roadmap 6.3)
All of Floor 1 now speaks Portuguese and Spanish: every person, every quest, the riddles, the rumours and the First Climb's records. What is left is item and monster names. The game window shows those in English whatever we do: the battle list, the market and the item names come from the client itself, so a translated name would show only in a few chat lines and would not match what players see, search for and trade by. Tibia itself never translated them either.
- **My recommendation:** keep item, monster and place names in English in every language (as the translations already do, like the keywords players type), and translate only the sentences around them. That finishes 6.3 for Floor 1; Floors 2 and up follow the same way.
- **Other ways:** translate item and monster names in the look text only ("Você vê uma short sword" becomes "Você vê uma espada curta"), knowing the market and battle list stay English.
- **Jay's answer (2026-12-22):** "for the questions that you had earlier. i will take your recommendations on all of them." (all seven open questions, Q158 to Q164, answered together). So the recommendation stands as the decision: Keep item, monster and place names in English in every language (as the translations already do, like the keywords players type), and translate only the sentences around them. That finishes 6.3 for Floor 1; Floors 2 and up follow the same way.

### Q158. A new character's money for potions, levels 2 to 10: keep it as it is? (2026-12-21, roadmap NR6 parts a and c)
The first night runs said new characters had too little money for potions at levels 2 to 8 and died without any. Checked: they had the money (560 to 1,140 gold in the bank) but a shop bug kept them from buying, since fixed. By the numbers, a new character leaves the Arrival Yard with 5 health and 5 mana potions and 100 gold from the yard quest, reaches level 8 in about 7 minutes of hunting with about 270 gold, and can stock at least one more half-hour trip of potions at every level up to 10; every hunting ground at those levels pays at least twice what its potions cost. The rat cellar (part a) was measured the same way: a newcomer who fights at the doorway as the yard teaches does not die. The table is in ECONOMY.md, and the economy check now fails if a price change ever makes these levels too tight.
- **My recommendation:** keep both as they are, and look again at the next night run.
- **Other ways:** a bigger cushion: 10 health and 10 mana potions in the Registrar's kit instead of 5 each (about 475 gold more per character).
- **Jay's answer (2026-12-22):** "for the questions that you had earlier. i will take your recommendations on all of them." (all seven open questions, Q158 to Q164, answered together). So the recommendation stands as the decision: Keep both as they are (the rat cellar, part a, and the potion money at levels 2 to 10, part c), and look again at the next night run.


### Q166. Spell progression now that sword skills are shelved (2026-12-21)
Jay: "we also need to look at spell progression since we have removed the sword skill system". Every class had one attack spell until level 11 or 12, the casters got nothing in place of sword skills, the Vanguard had no area attack until 33, the Mystic lost its party heal and levels 45 to 60 were thin.
- **My recommendation:** a second attack by level 8 for every class; something new about every five levels up to 60; casters get a damage step to match what the fold gave fighters; a Vanguard area attack near level 20; the Mystic's party heal back near level 20; no change to how fast anyone levels.
- **Jay's answer (2026-12-21):** "for the spell system, work your magic. here are my stipulations. i want each class to receive spells at a different time, preferably that made sense. for example, mages reach tend to move to this training area at this time and this spell will suit it, where as rangers move to this area at this level, and this spell will be effective there. next i would like it where a player can unlock a spell and make a previous area more viable then the "new area" they just unlocked. not all the time, and the player will have to be sharp and notice it. the game shouldnt point it out. last, the spell system has to create a rush of dopeamine. the game should feel addictive and like they dont want to put it down because they want to see what the next weapon, the next spell effect, the next cool visual unlock, etc. do a little research into tibia ot spell systems and find out whats been successful and utter failures we know to avoid. i trust you with the rest." So: each class on its own clock set by where it hunts, a few unlocks that quietly make an older ground the better hunt, and an unlock worth looking forward to every few levels. The design is version 2 of `docs/superpowers/specs/2026-12-21-spell-progression-design.md` (SP2); nothing is built until Jay has seen it.

### Q165. Mounts built on Tibia's frames: may they go into the game? (2026-12-21, mounts built on a base)
The Chime Hart, the Hornwater Steer and the Horned Grazer are drawn on top of Tibia mounts' own frames (Jay's method of 2026-12-20), so their pose, legs and outline still follow Tibia's art. The older rule is that nothing of Tibia's art goes into ours and no Tibia sprite goes into the repository.
- **My recommendation:** use them in the game on Jay's PC for playtesting, as Tibia's placeholder sprites are used today; keep them out of the shop and out of the repository.
- **Jay's answer (2026-12-21):** **Yes, playtest only**. These mounts may be installed in the client on Jay's PC for playtests. They are not sold or offered in the shop and their sprites and work files stay under `.local/`, never committed, until Jay says otherwise.

### Q157. The shop's "finisher effects": what do they show on now? (2026-12-11, sword skills shelved)
The Spire Shop plans three cosmetic "finisher effects" (shattering glass, a lightning fork, a bloom of petals, 600 coins each). They were meant to play when a sword-skill finisher landed. Sword skills are shelved, so they have nothing to play on. They are not on sale yet (the shop is not open), so nothing a player owns is touched.
- **My recommendation:** keep all three and play them on the **killing blow**: when your hit finishes a monster, your effect bursts on it. It is seen more often than a sword-skill finisher was, and it keeps the name.
- **Other ways:** play them only on boss kills; or drop the three effects from the launch set.
- **Jay's answer (2026-12-14):** **killing blow works**. The three finisher effects play on the killing blow when the shop effects are built.

### Q155. The Arcanist's mana shield costs more than it can pay for; the Mystic has none (2026-12-09, caster testers)
You said casters play with mana shields. Checked: only the Arcanist has one (Mana Ward, from level 14); the Mystic has none at any level. With the testers playing your way at level 20, the Mystic (healing with spells, drinking mana) cleared Floor 1's grounds with 0 to 1 deaths and two to three times the experience. The Arcanist holding Mana Ward emptied 70 mana potions every run (about 210 to 290 an hour, 12 to 16 thousand gold against 3 to 6 thousand earned) and then died.
- **My recommendation:** make Mana Ward cheaper to hold (each point of damage costs less mana) and give the Mystic a mana shield of its own at level 14, then measure again over a night. Decide Q154 (cheaper mana potions) after that, since this may settle most of it.
- **Other ways:** stronger mana potions at these levels; or leave Mana Ward as an emergency button and have Arcanists hunt Floor 1 healing with spells as the Mystic does.
- **Jay's answer (2026-12-14):** **i would give mana shield at level 7 or 10. that is really the core mechanic of what they use to fight and simplifies combat for them. also it shouldnt be an expensive spell mana wise to activate at all.** Built 2026-12-14: Mana Ward (Arcanist) moved from level 14 to level 7 and from 50 mana to 20; the Mystic has its own, Mist Veil, at level 7 for 20 mana. Level 7 is Claude's pick of his two; say "10" to move it. What the shield costs to hold (1 mana per point of damage) is unchanged.

### Q154. Solo spellcasters spend more on mana than they earn (2026-12-09, night testers)
Measured with the fixed testers at level 20: a solo Arcanist or Mystic drinks about 60 to 140 mana potions an hour on Floor 1's level 17-27 grounds (about 3,400 to 7,800 gold an hour at 56 gold a potion) and earns about 1,200 to 3,700 gold an hour there. A Vanguard or Ranger earns about 2,200 an hour and spends far less. So a solo caster loses money while hunting, needs more trips to town, and runs out of potions more often.
- **My recommendation:** make Floor 1's mana cheaper for casters: mana potions at about 40 gold instead of 56, and a little more mana back each level for Arcanists and Mystics, then measure again over a night. Leave the grounds as they are (they are not too deadly with the fixed testers).
- **Other ways:** more coin from the casters' own grounds; cheaper spells; or leave it, so casters are meant to hunt in parties.
- **Jay's answer (2026-12-14):** **kinda ok with casters losing money on mana. as long as the burn isnt ridiculous. these classes are much easier to hunt solo and hunt large masses. so im fine with it being more expensive classes. good trade off.** So mana potion prices and mana per level stay; the night run keeps reporting what casters spend against what they earn, and it comes back to Jay only if the burn grows.

### Q153. Floor 2's arrival ledge: safe from monsters too? (2026-12-09, Floor 2 night testers)
Climbers from Floor 1 come out on a ledge beside the road west of Highrest. It is part of the town, so no player can start a fight there. But it is not a full protection zone like a temple or a depot, so a monster that wanders onto it can still attack someone who has just arrived. Nothing wanders there today; the road beside it is open land.
- **My recommendation:** make the ledge a real protection zone, like the temple: nobody, player or monster, can hurt you on the spot where you arrive. A climber's first moment on Floor 2 should be looking at the view, not fighting.
- **Other ways:** leave it as it is (safe from players only).
- **Jay's answer (2026-12-14):** **yes absolutely. every floor should have at least 1 totally safe area from both monster and players. at least until floor 5, maybe further.** Built 2026-12-14: the Floor 2 arrival ledge is a full protection zone. The rule for every floor is in DESIGN.md 3.3.

### Q156. Sword skills (answered 2026-12-11)
Three details of turning sword skills into ordinary spells were open here.
- Jay's answer (2026-12-11, after watching all of them in game): **visually that was very disappointing ... i think its just an extra system to keep track of. we might bring it back later and let players vote on it. but i am not a fan and think all focus should be put into spells instead.** So they come out and are kept in the archive for a possible return. Design: `docs/superpowers/specs/2026-12-11-sword-skills-shelved-design.md`; roadmap SK1, SK2, SP1.

### Q9. Protection from stronger players (rewritten 2026-11-27)
Outside the PvP zones and boss rooms: nobody can attack a player below level 50; you can't start a fight with anyone below 70% of your level; and you take less damage when three or more players attack you at once.
- **My recommendation:** keep. (This is separate from your Q77 answer: free deaths now stop at 30, but other players still can't attack you until 50.)
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q8. Death Game bonus (rewritten 2026-11-27)
Death Game characters are deleted when they die, so they earn more: +50% experience and +30% loot. (Hardcore, which stays (Q110), gets +25% experience and +15% loot.)
- **My recommendation:** keep these numbers.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q7. Modern Tibia systems: off at launch? (rewritten 2026-11-27)
The engine comes with Tibia's newer systems: Prey, Imbuements, the Forge, the Wheel of Destiny, Charms and Tibia's own coin store. They add complexity and some are pay-to-win paths.
- **My recommendation:** all off at launch (weapon proficiency stays, our sword skills use it). Any can be switched on later.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q12. Features from the research on top servers (rewritten 2026-11-27)
The big servers all have these, so they're in our plan: auto-loot, scheduled events, weekend experience bonuses, guild castle wars, offline training, livestreaming, boss timers, an Android client, and a free "Season Path" (daily goals that pay cosmetics). Two to think about:
- hunting tasks from NPCs (kill X monsters for gold and cosmetic points) are back in, in a simpler form than Canary's;
- players can **not** sell whole characters for shop coins (that feeds real-money trading).
- **My recommendation:** keep the whole list and both points.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q2. A stray copy of old Spirebound work is in your Dojo-game repo
Your PC's Spirebound folder was pointed at your **Dojo-game** GitHub repo, so an older session uploaded a branch called `phase-0-toolchain` there. Claude fixed the folder so it now points at `spirebound-repo`. Nothing in Dojo-game was changed besides that extra branch.
- **Recommendation:** delete the `phase-0-toolchain` branch from the Dojo-game repo on GitHub (Branches page → trash icon). Everything in it is also in spirebound-repo.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q25. Money: business, policies and tax before the shop opens? [6.5]
- **Recommendation:** launch the first season **without a shop**. Open it only once you've registered what you need to, have refund/privacy policies, and have checked tax with a professional.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q24. Azhrakkar's look [8.4]
He's too close to the boss that inspired him (giant blue horned fiend with a huge sword).
- **Recommendation:** change colour (deep red/black), no goat head, a different weapon (a chained halberd). Keep the size and the sweep attack.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q23. Who moderates at launch, in which languages? [§4]
- **Recommendation:** you plus 2 trusted friends as GMs (ideally one Portuguese and one Spanish speaker), with the report command and GM log from R14.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q21. Art: make everything with Grok, or start from an open sprite pack? [8.1]
A public launch needs every tile, wall, tree, item and effect replaced, not just the ~150 pieces in ART_REQUESTS.md: thousands of sprites.
- **Recommendation:** start from an open-licence Tibia-style sprite pack for tiles and items; make monsters, bosses, outfits and the UI yourself with Grok. I'll first prove the pipeline with one sprite (R22) so we know the real cost.
- *Updated 2026-11-25 (N4, full count in `ART_COUNT.md`): Floors 1-3 show about 900 borrowed looks (65 monster kinds, 47 NPCs, the outfits, 142 items, 79 wall pieces, 42 grounds, 186 map objects, about 100 effects); about 265 hours to make them all. New recommendation: mix. Keep making everything that moves (monsters, NPCs, outfits, mounts) with the Blender pipeline and effects with our effect maker (about 100 hours). For the still world (ground, walls, map objects: about 300 looks, about 100 hours) start from the OpenTibia Sprite Pack, the one open-licence Tibia-style pack (free with credit to the artists, Creative Commons Attribution 4.0). It is small and old, so first check which of our 300 map looks it covers, then make the gaps in a matching style. Items: Grok or Claude still renders, either works.*
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q20. Houses: many more, or rentable rooms? [3.7]
There are 63 houses on the whole server, and most house features need one.
- **Recommendation:** both: about 3× more houses on the real maps, plus cheap rentable rooms in each town's inn that give access to the portal, workshop and Fortune Hall table.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q47. Floor 1's first impression: rebuild the Arrival Yard and Hearthgate before the alpha? (2026-11-23)
From the overnight Floor 1 review (`FLOOR1_REVIEW.md` sections 2 and 7): the Arrival Yard is a plain rectangle with four wall-gates, and Hearthgate is a strict grid of same-sized buildings. These are the first screenshots any tester or streamer sees.
- **Recommendation:** yes. Rebuild the yard as an arrival at the foot of the tower (sealed Floor 2 gate in view, a plaque of first clears) and give Hearthgate a market square, varied buildings, walking townsfolk and ambient effects, before inviting alpha testers (roadmap P3 and P7).
- Assumed until you answer: yes, do it before the alpha.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q58. Too many small reward loops (2026-11-25)
A player now has nine things handing out small rewards: hunting tasks, the Season Path, the Spire Chronicle, the daily login streak, the hourly lucky climber, the Tower Quiz, Floor Beacons, the boosted creature of the day and world events. Each has its own command. It reads as clutter, and the review of other servers shows that piles of systems don't hold players (Halera: 50+ systems, about 5 online).
- **Recommendation:** keep the ones you chose (Beacons, Chronicle) plus hunting tasks and world events. Fold the daily streak into the Season Path, and drop the lucky climber, the quiz and the boosted creature, or keep them as rare weekend extras. Show everything on one Journal page (roadmap N5).
- Assumed until you answer: fold as recommended, after the friends test.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q57. Shrink crafting to arrows and potions? (2026-11-25)
You said on 23 Nov you're "not a fan of crafting", and the gear path has replaced it for weapons and armour. What's left is four crafters (Fletcher, Alchemist, Runewright, Tailor) and a material from every monster.
- **Recommendation:** keep the Fletcher and Alchemist (special arrows and cheaper potions give monster materials a use, so hunters trade), drop the Tailor's and Runewright's recipes, and cut the house workshop bench and garden (roadmap 3.5b).
- Other options: cut crafting completely (materials just sell to a trader); or keep all of it.
- Assumed until you answer: shrink it as recommended (not built yet; nothing is removed before the friends test).
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q56. Twin Fang and the Fortune Hall (2026-11-25; also Q17 and Q18)
- **Twin Fang** goes to the first 3 characters each season. That is a power prize for the fastest guild, which pulls against your "no bullying" pillar. **Recommendation:** make it a style anyone can earn through the trial (hard, but open), or make it look-only.
- **Fortune Hall** (gambling with gold) is a legal risk once gold can be bought indirectly through shop items sold on the market. **Recommendation:** leave it out of season 1 and decide after talking to a professional (roadmap 7.5).
- Assumed until you answer: both stay as designed; neither gets more work.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."
- **Twin Fang part moved to Q114 (2026-11-28).** The Fortune Hall part is answered below.
- **Fortune Hall settled (2026-12-22, records):** Jay's answer of 2026-12-08 above takes the recommendation, so the Fortune Hall stays out of Season 1. It is switched off by one setting, `SpireHouses.FORTUNE_HALL_ENABLED = false` (roadmap FB7, 2026-12-23): `!fortune` and `!dice` refuse and take no gold, the rooms and the code stay, and a license already held is kept. It comes back only after a professional has been asked (7.5).

### Q54. Launch with 3 finished floors instead of 10? (2026-11-25)
The design says 10 floors at launch. But floors unlock about 6 days apart (the calendar gate), so Floor 4 isn't needed until about week 3 and Floor 10 until about week 8. Ten floors of our own maps and art before launch is most of a year's work; three is a few months.
- **Recommendation:** launch with Floors 1-3 finished to the standard Floor 1 is getting, and add a floor every week or two during the season. Say "new floors every week" instead of "10 floors".
- Other option: keep 10 at launch and accept a much later launch date.
- Assumed until you answer: the design stays at 10, but I work on Floors 1-3 first either way.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q63. Class outfits: only your own class, and for women too? (2026-11-25, art)
Your four approved class outfits are going into the game (task 6.5). My calls:
- each class can wear only its own outfit (Vanguards the Vanguard outfit...), given when you pick the class and put on once; you can still change back to the other outfits. A glance then tells the classes apart in PvP;
- women's characters wear the same outfit until a women's version is made (four more models, next in the art queue if you want them);
- the outfit colours you pick do nothing on these four yet (that needs a colour layer, a later art job).
- **Recommendation:** yes to all three. Also: should every floor's priest and banker share the Hearthgate priest and banker looks, or wait for their own art? I recommend **wait** (each town feels different).
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q70. Put the website on a public https:// address now, or wait? (2026-11-26, 7.1b)
The scripts are ready (`windows\Open-Public-Website.bat`, steps in `windows\README.md`): free, through Tailscale Funnel, an address ending in `.ts.net` with a real certificate, no domain to buy. Only the website (sign-up and account pages) goes public; the game itself still needs Tailscale. Anyone on the internet could then make accounts on your PC.
- **Recommendation:** wait until the friends test (9.3) is close; switch it on that day, and off again after. A proper domain name comes with picking a host (10.1).
- Assumed until you answer: wait; nothing is public.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q96. One manor, one buyer: sell it once a season, or let more people pay? (2026-11-26)
There is one Spire Manor and one owner, so it can be sold once per season (the last owner gets first refusal next season). That keeps it special, but it is one sale. Options: (a) keep it as the single trophy house; (b) auction it for Spire Coins at each season start; (c) add two or three smaller "estate" houses with a few of the manor's comforts (depot, steward) at a lower price.
- **Recommendation:** (a) for the friends test, then (b) at public launch: an auction makes the one house worth far more than a fixed price, and losing bidders keep their coins for cosmetics.
- Assumed until you answer: (a).
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q95b. Spire Manor: are these the right things to sell with it? (2026-11-26)
You asked for the manor to "feel premium" and have "features that players would want to pay for, but not be totally game breaking". It is rebuilt (four furnished floors) and comes with: a private depot and mailbox, a steward who is your bank, a housekeeper who sells supplies and buys loot at the town's own prices, three training dummies, 10 mannequins, a free Fortune Hall license, longer Open House, a permanent title, and the Waystone on the roof (travel to any open floor's town; the owner can be called home from inside any town; every 30 minutes, never in a fight). Nothing gives experience, damage, defence or loot. Full list: DESIGN.md 7.6, or `!manor` in game.
- **Recommendation:** keep all of it. The Waystone is the one to think about: it saves the owner (and guests) walking and, later, teleport crystals. I think that is exactly the kind of comfort worth paying for, and it can't be used to escape a fight. If you'd rather it not replace crystals at all, I'd make it owner-only or once an hour.
- Assumed until you answer: as built.
- **Jay's answer (2026-11-27):** "need to talk about this one more" Stays as built until we talk.
- **Jay (2026-11-28), talk in progress:** wants a Spire Manor on every floor; finds today's perks not enough ("the waystone feature under that currently logic is a little pointless ... the features should feel more premium"); "i want to try to avoid the player having buyers remorse for the spire manor. it should be worth the money and loaded with features." Examples from other servers he gave: private boss summoning with normal cooldowns (guaranteed fight, no stolen loot); house-only monsters that gave the best experience in the game, whose kills and spawn times owners sold to others; 6 house portals the owner points anywhere, 2 changes then locked; an NPC-run casino whose winnings went to the house owner, with item bets against live hosts. Claude's answer: three levels (no power / time and certainty but no stronger character / real power), recommending the middle one. Full write-up: `docs/superpowers/specs/2026-11-28-spire-manor-ideas.md`.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q95. Waycrystals: the name and the rules I chose (2026-11-26, from your idea in Q94)
You asked for teleport crystals, one colour per floor. What I am building, my call until you say otherwise:
- **Name:** "Waycrystal" (for example "Amber Waycrystal (Floor 1)"). "Teleport Crystal" is the exact item name in Sword Art Online, and our rule is no SAO names players can see.
- **Use:** right-click it: a small menu offers that floor's town, or any of its hunting grounds your level has reached (you arrive at the ground's gate). It is used up when the teleport happens.
- **Not an escape:** you stand still for 3 seconds (moving or being hit cancels it); refused while in a fight, in boss rooms, arenas, the tutorial and party caves, and for floors that are not open yet. This matters most for Death Game characters.
- **Where to buy:** each floor's Runewright, never the donation shop. It replaces the Runewright's old 300-gold temple scroll.
- **Price:** about 4 minutes of that floor's hunting income each (there and back costs about 8 minutes); Floor 1's is 150 gold.
- **Recommendation:** keep all of the above.
- Assumed until you answer: as above.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

*Q82-Q94 come from the Floor 1 review and the map review (2026-11-26). Nothing is built for them until you answer.*

### Q101. The story I wrote for the tower, and my calls on Floor 1 depth (2026-11-27)
You said: "i would lean in the direction of a place to conquer with a grand prize waiting at the top of the tower kinda thing. does that sound good, not the best story teller." This is what I built on it. Change anything.
- **The prize:** the **Summit Wish**. One wish, for whoever reaches the top of the Spire. Nobody is trapped; everyone came by choice to win it.
- **Floor 1's mystery:** a company called the **First Climb** went up long ago and never came down. Their names are chiselled off the Monument. The ruins, quarry and watchtower are theirs, the ruin guards are their garrison still at their posts, and the Axe-Lord was their rearguard captain, ordered to let nobody follow. The last page says the Wish is real and costs something, and that they went on to the Highlands anyway.
- **The big quest's rewards:** take one of four chests, once a season: one free weapon tier step, a backpack with its own look, 10,000 gold, or a mantle. Only the first is power, and it stays inside the gear system.
- **Cooking:** no bench and no recipe window. You use food on a fire. Dishes never help in a fight.
- **Town Works:** gold given is destroyed; the top giver of each project gets a title for the season, nothing else.
- **Recommendation:** keep all of it. Assumed until you answer. Full design: `docs/superpowers/specs/2026-11-27-floor1-depth-design.md`.
- **Jay's answer (2026-11-27):** "ill check it out"
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q114. Twin Fang and a hero weapon for each class: how do they work? (2026-11-28; parked, Jay will come back to it)
You liked a "hero" in each class: Twin Fang for the Reaver, a hero weapon for each other class, one holder per season, power that creates FOMO but "nothing crazy or game breaking", and a PvP limit. My suggestion, combining your two ideas:
- **Four hero weapons:** Twin Fang (the Vanguard's paired blades), plus one each for the Ranger, Arcanist and Mystic (I name and draw them).
- **One holder each per season.** Each has a hidden trial (a secret, found through riddles like the others) on a middle floor. The first to beat it owns the weapon for the season.
- **Power, but not crazy:** about 10% stronger than the best normal weapon on the floor the holder is on (it grows with them, so it never goes out of date and never runs away), plus 2 or 3 special moves of its own, plus a **rally** in boss fights: the holder's party gets a small boost while the hero is alive ("lead the way").
- **PvP:** in fights against players it drops to the strength of the best normal weapon on that floor (your nerf idea).
- **Can't be traded** (one per season would make it the target of real-money trading). If the holder doesn't log in for 7 days, the weapon returns to its trial for someone else.
- **Twin Fang still gives the Reaver its strongest off-hand:** every Reaver dual-wields, but the Twin Fang holder's off-hand strike is the best in the game.
- Assumed until you answer: as above.
- **Jay (2026-11-28):** "im loving the hero weapon idea ... but i dont want to see a good handful of players throw a fit and quit because they didnt get the hero weapon. im weighing whether the benefits of weapons outweigh the risks." **My input (style design 9.5):** add two guards to the plan above: (1) everyone who beats a trial after the first gets an **echo** (same look and special moves, no extra power, no rally), so nobody is locked out, only the first is the hero; (2) at most one hero weapon per guild and per account each season, so one guild can't sweep all four. With those, I think the benefits clearly win.
- **Parked (2026-11-28):** "record what we have discussed about the hero weapons. ill come back to this idea at a later time and continue to refine it." Everything so far is in style design 9.6. Nothing is built meanwhile.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q116. Housing: the calls I made to finish your design (2026-11-28)
Your housing decisions from today (a manor on every floor with rising price and features, paid estates, gold mansions, portal counts, paid portal moves) are written up in `docs/superpowers/specs/2026-11-28-housing-design.md`. To make it complete I assumed these. A yes/no on each is enough:
- **a. Gold houses' one portal can also point to higher floors** (you named estates and manors; you also gave gold houses a free move when a floor opens, which only helps if they can).
- **b. Portal move fees:** 15 minutes of the floor's hunting income, then 45 minutes, 3 hours, 8 hours, 15 hours (Floor 1: about 550, 1,700, 6,700, 17,900, 33,500 gold). Estates and manors get 2 free moves per portal first.
- **c. Real-money prices:** manors $55, $85, $110, $135, $160, $190, $220, $260, $300, $375 (Floors 1 to 10); estates $15, $30 and $50, the same on every floor; 100 Spire Coins = $1.
- **d. Gold prices:** small, medium and big houses at about 4, 8 and 16 hours of hunting; gold mansions 80 hours, the one with a banker 150 hours; weekly rent about an eighth of an hour's price per hour of value (30 minutes to 10 hours of hunting).
- **e. One paid house per account**, kept between seasons, but anything inside that was not bought in the shop is wiped at the season reset; an account quiet for 60 days hands the house back and gets a deed for an equal one.
- **f. Private boss rooms share the open-world boss cooldown**, so a house never gives more kills.
- **g. A 72-hour refund, trade-up for the difference, and no selling paid houses between players.**
- **h. The private hunting ground waits** until Floor 4's manor and gets its own question first.
- **Recommendation:** yes to all. Assumed until you answer.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q117. Housing build: where the estates went, and five small rules I had to pick (2026-11-28)
The housing ladder is built on Floor 1 (DESIGN.md 7.3-7.6). To fit it I made these calls. A yes/no on each is enough:
- **a. Where (redone 2026-11-28 evening, after the design session's review: the first estates were the size of an ordinary house and all alike):** the six estates now stand in a walled, safe quarter of their own just outside the east gate, where the eight east cabins were (those cabins are gone; the west cabins and fisher's huts stay). Each estate has its own plan with real rooms and a hedged front garden; garden estates are bigger than any gold house, Highcrest the biggest home after the manor. Manor Lane, Garden Row and the Carriage Station inside the walls are back as they were. The two gold mansions replaced four houses on Crown Row; the grand one (with Banker Roswyn in his own office) is Crownhill Mansion.
- **b. Only Spire Manor has a fish pond** (your table gave the pond to the manor only). Until now `!pond stock` and `!pond bait` worked in every house; now only in the manor. Anyone can still read a pond's list.
- **c. Every house keeps its kitchen oven** (your answer to Q111 gave every house one; the new table had kitchens only for estates and the manor).
- **d. "A ground the guest has unlocked" means "has the level for it"**, the same rule the Waycrystal menu uses, plus a floor the guest has stood on.
- **e. The boss cooldown a house shares is the private hall's 20-hour lock** (the open world has no per-character cooldown, only the boss's respawn). One house summon or one private-hall kill per boss floor every 20 hours.
- **Recommendation:** yes to all. Assumed until you answer.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q118. Manor guest houses and the first custom house items: my calls (2026-11-28)
You asked for two guest houses on the manor's grounds that the owner can rent out for gold, and for custom items to bring the paid houses to life. Details: `docs/superpowers/specs/2026-11-28-housing-design.md` sections 8 and 9. My calls:
- **a. Guest house rent is capped** at twice a big house's weekly rent, and 15% of each payment is destroyed. Without a cap, buying the manor would be a way to turn real money into gold.
- **b. A tenant's guest house counts as their one gold house**, with one portal, and they can't enter the manor itself. The owner can end it with 7 days' notice.
- **c. The first custom set is eight pieces:** a hearth with a moving fire, a Spire rug in three colours, a Keeper's statue, two inlaid floors, a ring chandelier, a house name plate, a songbird stand and a house cat. You get a review sheet before anything is placed.
- **d. The house cat and songbird are only in the Grand Estate and the manor**, as something the cheaper houses don't have.
- **Recommendation:** yes to all. Assumed until you answer.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q120. Which donation shop ideas should we keep? (2026-11-29)
Eight ideas from my research into other servers' shops are now in DESIGN.md section 11 under "Shop ideas": Death Game memorial cosmetics, finisher and level-up effects, house servants, supporter milestones and loyalty titles, guild banners and Spire Siege skins, fishing cosmetics, name colours/titles/wings/auras, and seasonal limited cosmetics.
- **Recommendation:** keep all eight. None of them gives power, and the shop doesn't open until public launch, so nothing gets built yet.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q122. Should the rare roamers and named ground monsters be on the wiki? (2026-11-29)
The wiki hides every monster that is never placed on the map by itself: the rare roamers (Pale Stag, Goldback Toad, Glasswing, Elder Sproutling, Frenzied Boar, Nest Queen) and some named monsters that appear through scripts (Bandit Lieutenant, Deadeye Sorrel, Ironpurse, The Paymaster, Hollowfang, Briar Mother, Drowned Warden, The Page-Thief). They aren't secrets in the secret system, but you asked me to hide anything that looks like one, and veterans may enjoy discovering them.
- **Recommendation:** keep them hidden for launch (finding them is part of the fun; the Info Broker can sell where they roam later). Name any you want shown and I add them to the wiki's reveal list.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q139. Which face for each of the four class outfits? (2026-12-07, roadmap WB2 and OA1)
The approved outfits are untouched. I drew three face choices per class by hand, pixel by pixel, on copies: only the head changes (20 to 46 pixels each), in the sprite's own colours, with the outline and everything below the neck exactly as approved. Why the faces did not read before: facing south the eyes sat against the left edge of the face and inside its dark side, so they merged into the outline and shadow; facing east the front of the face was its darkest part. The Ranger also had bright bare skin above the fringe, and the Mystic's leaf band had a dark row where the forehead should be.
- **A, the lightest touch:** eyes moved so skin shows on both sides, the dark side of the face lifted. Hair untouched.
- **B, hair frames the face:** A, plus a fringe over the forehead (the Ranger: the hood's shadow, then the fringe; the Mystic: a forehead under the leaf band and a blond lock), so the eyes sit mid-face.
- **C, fuller:** B with one-pixel eyes, lit cheeks, a mouth hint and a darker jaw.
- Pictures (on your PC): `ART_FOR_JAY/faces/all_four_faces.png` (original beside my pick for all four), then `vanguard_faces.png`, `ranger_faces.png`, `arcanist_faces.png`, `mystic_faces.png` in the same folder (original, A, B, C; head close up, whole figure at six times size, and game size).
- **Recommendation:** B for all four. Its two-pixel-tall eyes still show at game size, where C's single-pixel eyes and mouth mostly vanish, and the fringe fixes the bare forehead that A leaves. C is the prettiest close up; pick it if you care more about the zoomed look. You can mix (for example "Vanguard C, the rest B").
- Nothing is applied until you choose. Your pick is then drawn onto the standing frame and carried through the walk frames with the workbench, and becomes the style book's first entry. One thing I noticed that is not part of this choice: facing east, the Mystic's three choices are close to each other, because the leaf band leaves the face only three pixels wide.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q140. Should party members who did nothing still get task and quest kills? (2026-12-06, roadmap CR5)
The exploit review (`reviews/exploit-review-2026-12-06.md`) found one thing that is a design choice, not a bug. Since the party playtest (P1-3) every party member within reach of a kill gets it counted for hunting tasks and kill quests, whatever their level and whether they fought. That fixed the tank-takes-all problem, but it also lets a strong character carry low-level friends or extra characters: they stand nearby, collect each task's gold and points (720 to 2,400 gold a task on Floor 1, every day, on every character), and finish kill quests, including the Stair Key's pieces, without fighting.
- **Recommendation:** count a party member only if they would also share the kill's experience (the engine's shared-experience rule: within the party's level range and active in the last minute). Real parties keep working exactly as now; a level 100 dragging level 10s along stops paying out. Nothing is changed until you answer.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q141. The Stair Camp: how big should the bar be? (2026-12-07, roadmap FU3)
The Stair Camp is the server-wide effort before the Axe-Lord falls: supplies, shards and scouting reports of the labyrinth fill one bar; three milestones each switch on a small benefit for everyone on opening day. The bar's size decides how long the server prepares.
- **Recommendation:** 2,400 points, capped at 120 a day per character and 180 per account: four active players fill it in about five days, twenty in a day. For your own playtests I can shrink it with one command. If the friends test has only two or three players, I'd set it to 1,200 for that weekend.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q142. Floor 1 teasers: rare finds and the four closed places (2026-12-07, roadmap FU2)
I built four closed places in Hearthgate (an empty stable for Floor 2's mounts, a boarded-up kennel for Floor 3's pets, a harbour office with no boats for Floor 4, the cold Great Forge for Floor 6), each with a keeper who talks about the climb and has one errand for a title. Four rare finds drop on Floor 1 that nothing can use yet: a strange warm egg (Burrow Moles), a lump of star-iron (Field Shardlings), an oversized bridle (Bandit Captains) and a sea-chart (Smugglers' Ridge crossbowmen).
- **Recommendation:** keep it as built: one find per about 8 hours of hunting its ground, they can be traded but no NPC buys them, and the keepsakes are titles only. If you want the finds to do something later (hatch the egg into a Floor 3 pet, forge the star-iron on Floor 6), I write it into those floors' designs.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q143. Sword skills never change between level 1 and 35: open the fourth skill on Floor 1? (2026-12-07, Floor 1 review gap 10)
Every weapon family has 6 sword skills: 3 from the start, then one each at levels 60, 100 and 150. Floor 1 ends at level 35, so a player fights with the same three skills for the whole floor, about 10 to 14 real hours; only spells change. The level gates are written as Claude's call, but the skills are your system, so I have not changed them.
- **Recommendation:** open the fourth skill of each family at **level 30, through a short trial with the class trainer after the Axe-Lord's story chapter** (a skill you earn, not one that just appears), and move the fifth and sixth to **60 and 100**, so each of the first floors brings one new skill. What it takes: change three numbers in the skill list, add one quest step to the class trainer, and rerun the balance check. The fourth skill hits about a quarter harder than the first three, so Floor 1's last band would go about 10% faster; I would add that much to the band's experience need, so the planned hours stay the same.
- **Other ways:** keep 60/100/150 as they are (the floor has spells, Dusk writs and gear tiers for variety); or give the three starting skills a "rank 2" at level 25 (same skill, a bigger effect and a new look), which keeps the six-skill plan untouched.
- **Assumed until you answer:** nothing changes; the skills stay at 60, 100 and 150.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q144. The Company Board: may anyone join a listed group straight away? (2026-12-07, Floor 1 review gap 3)
Floor 1 now has a Company Board (the notice board at the Stair Camp, `!company`, or the Journal): climbers list themselves for the Gate Hound, the Axe-Lord, the Stair Key's Stonehorn Ram, the Lost Patrol, the Old Watchtower, a party cave or hunting together, with a short note from a fixed list, and others press Join. When enough wait for one fight, the Arbiter tells Floor 1 climbers of a fitting level.
- **Recommendation:** Join puts you straight into that group's party (listing yourself is the invitation), and the leader can remove anyone. If unwanted joiners become a problem in playtests, I add an "ask me first" choice to the listing.
- **Other ways:** every Join asks the leader first (one more click for them, slower groups).
- **Assumed until you answer:** straight in, as built.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q150. How finished must Floor 2 be before the friends test? (2026-12-07, Floor 2 plan)
The audit (`docs/reviews/floor2-state-2026-12-07.md`) found Floor 2 is a working skeleton: about a fifth of what a player meets is finished. Floor 1 takes 11 to 15 hours, so friends will not reach Floor 2 on the first evenings.
- **Recommendation:** the friends test does not wait for Floor 2. Floor 2 is built now in this order: the land, the town, the tower part (Pass, labyrinth, boss hall), then people, secrets, houses and mounts. It must be at Floor 1's standard before public launch.
- **Other ways:** hold the friends test until Floor 2 is finished (weeks later); or launch with Floor 2 sealed "under construction" (breaks "winning Floor 1 must not lead to a placeholder").
- **Assumed until you answer:** build Floor 2 now, the friends test does not wait for it.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q151. Must Floor 2's story wait until a player has finished Floor 1's? (2026-12-07, roadmap HL5)
Floor 2's story, the Herd Road, carries the First Climb on from where Floor 1's ended (Elder Odila of Highrest was the herders' girl who guided them as a child). A player can stand on Floor 2 without having finished Floor 1's story, because the floor opens for everyone once a party beats the Axe-Lord.
- **Recommendation:** no wait. Anyone on Floor 2 can start the Herd Road at level 36; it makes sense on its own, and players who did Floor 1's story recognise the names.
- **Other ways:** chapter 1 only after Floor 1's last chapter (a tidier story, but it blocks people who skipped it and makes them go back down).
- **Assumed until you answer:** no wait.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q152. Highrest has only six gold houses next to its seven paid houses (2026-12-07, roadmap HL11)
Floor 2's houses are built: six estates (three garden, two town, one grand, sold in the Spire Shop at the same prices as Floor 1's), two gold mansions (Fleecegate 780,000 gold, Ramsfold with its banker 1,450,000) and Hornwater Manor (8,500 coins). Highrest itself has only six ordinary gold houses, so paid houses would be more than half of the town's homes; the housing design caps them at about one in five.
- **Recommendation:** keep all six estates and the manor (they stand in their own places round Highrest, not in its streets) and give Highrest about thirty more ordinary gold houses on new lanes outside its walls, the way Hearthgate has its outskirts, as a task of its own.
- **Other ways:** fewer estates on Floor 2 (three, one of each grade); or count only Highrest's walled streets and leave it small on purpose.
- **Assumed until you answer:** all seven paid houses stay; more gold houses for Highrest become a roadmap task.
- **Jay's answer (2026-12-08):** "i trust your answers. ive gone through a few of them and you answered pretty solid. ill take your recommendation for all 36 open questions."

### Q149. How long should Floor 2 last? (2026-12-07, Floor 2 plan)
You set Floor 1 at about 11 to 15 hours (Q30). Floor 2 (levels 35 to 60) is aimed at 14 hours, but with the game's rested bonus it comes out near 9, and experience jumps from 3x to 15x at level 51, so levels 51 to 60 pass about five times faster than 35 to 50.
- **Recommendation:** 16 to 20 hours for Floor 2 (each floor a little longer than the last), with the jump at level 51 smoothed out so the last ten levels take as long as they should.
- **Other ways:** the same 11 to 15 hours as Floor 1; or leave it as it is (about 9 hours, a fast finish).
- **Assumed until you answer:** 16 to 20 hours; nothing is retuned until the Floor 2 economy task (HL8).
- **Jay's answer:** (2026-12-07) "this is fine. it should take longer than floor 1."

### Q148. What may a mount give its rider? (2026-12-07, Floor 2 plan)
In Tibia a mount gives speed. Your rule is that firsts and paid things stay cosmetic.
- **Recommendation:** every mount gives the same small travel speed, and you are off its back the moment you attack or are hit, so it never helps in a fight or an escape. Mounts differ only in looks: common ones tamed from the herds, rare ones from secrets and bosses, shop ones for looks only.
- **Other ways:** looks only, no speed at all (safest, but less to hurry up the tower for); or Tibia's way, faster mounts are better (pay or luck buys power).
- **Assumed until you answer:** one small travel speed for all, none in a fight. Nothing is built before you answer.
- **Jay's answer:** (2026-12-07) "mounts sound good to me." (said to the lead's summary: a small travel speed and nothing in a fight)

### Q147. Is Floor 2's new feature mounts, tamed from the Highlands herds? (2026-12-07, roadmap FU1)
You wanted each floor to switch something on for the whole server ("come on guys we have to hurry and push to the next floor so we can...."). My first list said Floor 2 = mounts, and Hearthgate's stable keeper already tells players so.
- **Recommendation:** yes. Mounts open for everyone when Floor 2 opens; you tame your first from the herds on the Downs with a short quest from Highrest's stable.
- **Other ways:** something else for Floor 2 (then the stable keeper's lines change) and mounts later.
- **Assumed until you answer:** yes, mounts. The design is written first and shown to you; nothing is built before that.
- **Jay's answer:** (2026-12-07) "mounts sound good to me."

### Q138. More room on Floor 1 for a launch evening: widen the grounds? (2026-12-06, roadmap 10.4)
The level 17-30 grounds are about 30 monsters short of holding a launch crowd, and the danger limits mean more monsters need more ground, not denser packs. This is about room to play, not looks (your Q93 answer on looks stands).
- **My recommendation:** widen the five tight grounds (Thornsnap Hollow, the Bandit Road, the Old Quarry, Smugglers' Ridge, the Fallen Bastion) by about a third each, keeping their gates quiet. Since their edges get redrawn anyway, the new edges wander a little at no extra cost. No new area.
- **Jay's answer (2026-12-06):** "yes widen the five grounds"

### Q137. Weapon qualities: smaller calls I made while building them (2026-12-06)
Building your qualities (QA5) needed a few more numbers. All are mine to change if you disagree:
- **Grey Alpha and Bandit Captain do not give Masterwork.** They lead packs on solo grounds and come back every few minutes, so a single player could farm them. They give Fine like the other harder-ground monsters. Masterwork comes from the six named elites, the Gate Hound, the Axe-Lord, the hidden beasts and the Arbiter's one-of-a-kind monsters.
- **An elite hunted far above its level gives no Masterwork** (more than 10 levels above its ground's top level), so nobody farms them safely.
- **The pace model** assumes about 4 dangerous kills an hour of elite or group hunting. That gives one Masterwork for your class about every 40 hours, and the limit on bad luck at kill 320 (twice the average).
- **Of the Poor-or-Average drops, 6 in 10 are Poor.** A rare named weapon is Masterwork 1 time in 5, otherwise Fine.
- **Refine prices:** Poor to Average costs what tier 2 costs (3 rough shards, 1,000 gold); Average to Fine what tier 5 costs (3 flawless shards, 6,000 gold). **Salvage:** Poor 1 rough shard, Average 1 cut, Fine 1 flawless, Masterwork 2 flawless (after asking twice).
- **The Arbiter's alarm** goes off at 3 Masterwork weapons for one character in a day, or 25 on the whole server.
- **A brand-new Floor 2 weapon passes a maxed Masterwork Floor 1 weapon after about 3.5 hours** once it has its free field temper (on familiarity alone it never quite does). This is the "worth keeping an hour or two longer, no more" rule from the design.
- **Recommendation:** keep all of these. I am building with them now.
- **Jay's answer (2026-12-06):** "yes to your recommendations on all those questions". All the builder's numbers stay.

### Q115. Three more Arrival Yard gates: what should they teach? (2026-11-28, roadmap P7)
The yard's gates already teach: beat a rat, loot it, read your spells (!spells), drink a potion. P7 also lists gates for "cursors, the Journal and skills", but not what each should ask.
- **My recommendation:** one more gate, "open your Journal" (press its button once; the server sees it), and no cursor or skill gate: weapon skills need a class, which you only choose at the Registrar at the end of the yard, and the cursors explain themselves on the first hover. The Registrar's first line can then point at the weapon-skill bar.
- **Jay's answer (2026-12-06):** "yes to your recommendations on all those questions". So: one more gate, "open your Journal"; no cursor or skill gate; the Registrar's first line points at the weapon-skill bar (roadmap P7).

### Q68. More tutorial gates in the Arrival Yard (cursors, the Journal, skills)? (2026-11-26, P7)
The roadmap asks for three more gates in the yard (learn the cursors, open the Journal, use a skill). Every tester so far has got stuck somewhere in the first 30 minutes, and each new gate is one more place to get stuck.
- **Recommendation:** don't add them until you've played the first hour yourself (R0). If you find yourself not knowing the Journal or the skill keys, I add those two as signs plus one gate.
- **Jay's answer (2026-12-06):** "yes to your recommendations on all those questions". So: no gates beyond the Journal gate of Q115 unless Jay's own first hour shows one is needed.

### Q109. Which caves are pitch dark at night and day? (2026-11-27)
You asked for torches in some dungeons and others completely dark. I chose by level: the deeper caves are dark (Shard
Grotto, the Lower Works, the Bastion Cellars, and the secret Sealed Cut); the starter and early caves (Ratwarren,
Molework, Alpha's Den, Rootcellar, Ridge Tunnels, Smugglers' Cellar), boss halls, story rooms and the Underkeep keep
their torches. Each dark cave's hub sign says "Below is pitch dark: no torches. Bring a light."
Also: the Millcross road stretch with the Town Works' Road Lanterns stays dark until players light them (the deed).
**My recommendation (assumed until you answer):** keep it this way. Tell me any cave you want flipped.
- **Jay's answer (2026-12-06):** "yes to your recommendations on all those questions". The dark caves stay as chosen.

### Q93. How hand-made should Floor 1 look before friends see it? (2026-11-26, map review M3, M4, M7, M8, M10-M15)
The map is tidy and correct, but it looks generated: every hunting ground is a box, most roads are straight with square corners, all ~80 homes are the same empty square, and the public halls (Hunters' Hall, Registrar, the inns, Spire Manor) are big rooms with little in them.
- **Recommendation:** two jobs before the friends test, each in the generator so Floors 2-10 inherit them: (1) wandering outlines and winding roads for every ground (roadmap MR3); (2) five or six house plans with beds and furniture, and furnished public halls (roadmap MR4). The smaller polish (MR5) is left for the Cowork finishing pass you planned.
- Jay's answer (2026-11-26): "im not worried about the game feeling hand made, im worried about it being fun and functional. currently the housing options are boring and all the same. unique housing options with 1 grand mansion house that a player can buy for real money is what i was going for. i wanted the town to have somewhat of a resemblance to sword art onlines town of beginnings. but at the same time dont want anything having restrictions on it to hold to that hope." So: the pure looks (box-shaped grounds, straight roads, the labyrinth and watchtower looks: MR3, MR5) wait in "Later"; housing and Spire Manor went to the review session at Jay's request; a nod to that kind of town only where it costs nothing (the central plaza), with original names and layout as always.
- (Moved here 2026-12-06: Jay answered this on 2026-11-26 and that answer stands; the room for more monsters is now its own question, Q138.)

### Q119. The first custom house set is ready for your look (2026-11-28)
Review sheet: `ART_FOR_JAY/house_set_review.png` (plus moving pictures `house_hearth_4x.gif`, `house_chandelier_4x.gif`, `house_songbird_4x.gif`, `house_cat_walk_S_4x.gif`). It shows each piece alone and Highcrest Estate's hall dressed with them: honey parquet with a dark border, the pale stone floor with the gold ring (manor hall), the Spire rug in green, red and blue, the house plate, a stone hearth with a moving fire, the Keeper's statue, a hanging ring chandelier, a songbird on a perch, and a ginger house cat with a blue collar.
- **a. Do you approve the set (or which pieces to redo)?** Nothing goes on the map until you say so.
- **b. Custom floors work.** The parquet was packed into the game's own picture format and put on a spare floor number in a copy of the client files: the client decodes it exactly as drawn. The last step, seeing it on screen, needs one floor tile placed on your server, so it waits for your yes on (a) (no restart needed then).
- **c. Moving pieces:** the fire, the candles and the bird have 4 frames each; the game shows them still (frame 1) until I teach the installer to animate custom items, which I'll do after your approval.
- **d. The cat is a first pass:** it passes the creature checker; it gets the full refinement pass (DETAIL_RULES) once you like the direction.
- **Recommendation:** approve, then I place the pieces in the six estates and the manor and show them in the client.
- **Jay (2026-11-28):** "also art is approved. i like the new floor" (approved in his own words; this replaces the design session's earlier reading of "the houses look great"). The pieces are in the estates and the manor, placed after the cat and the chandelier were refined.
- (Moved here 2026-12-06: answered and built on 2026-11-28.)

### Q107. Is the Oathroom hard enough? (2026-11-27)
Four level-30 test characters in a party cleared it on the second tuning in about 12 minutes with no deaths; the first tuning was impossible for them. Test characters fight in a scripted way (two of them always put the braziers out), so real players may find it harder or easier.
**My recommendation (assumed until you answer):** keep these numbers until a real group of four tries it; if they clear it on the first try, give the Oathkeeper about 25% more health.
- **Jay's answer (2026-11-27):** "i will test it"
- (Moved here 2026-12-06: Jay will test it himself; the numbers stay until then.)

### Q136. The night run (self-playing playtesters): the six calls I made (2026-12-06)
You asked for testers that play by themselves at no extra cost, all four classes every few nights. Design: `docs/superpowers/specs/2026-12-06-night-run-playtesters-design.md`. Your PC can do it (measured: four clients need about a third of the processor and 2 GB of memory). My calls, each yours to change:
- **When:** every third night, 23:00 to 07:00. It never starts while your own game is open and stops if you open it. The PC has to be left on those nights.
- **Where:** on a separate test copy of the server, so your real world, its economy and the Arbiter's records are never touched.
- **Alone and together:** each class hunts alone on the solo grounds; the four form a party for the group grounds and the bosses.
- **No cheating:** a tester only knows what a player can know. That means secrets (riddles) are not tested by it.
- **Frames capped at 30** during a run, to keep the PC cool and quiet.
- **A fresh start** only after the four beat the Axe-Lord; if they have not after 6 runs, that is the report's top problem.
- **Jay's answer (2026-12-06):** "yes to all your calls"

### Q135. Weapon qualities: the seven calls I made to finish your design (2026-12-06)
You chose four qualities on weapons only: "i like the 4 categories oppose to 6 ... i dont want the game to hold your hand, i just want it to be balanced and fair." Design: `docs/superpowers/specs/2026-12-06-weapon-qualities-design.md`. My calls, each one yours to change:
- **Strength:** Poor is 5% weaker, Average is the weapon as it is today, Fine 5% stronger, Masterwork 10% stronger. A tier still matters more (Masterwork is worth about three tiers).
- **Masterwork only drops** (elites, mini-bosses, the Gate Hound, the Axe-Lord, the Arbiter's one-of-a-kind monsters). The Weaponsmith can refine a weapon up to Fine for a real price, never to Masterwork.
- **A hidden limit on bad luck:** the unluckiest player waits at most twice as long as the average one for a Masterwork. Same idea as the shard timers already in the game.
- **Half of weapon drops are for your own class**, half for other classes, so there is something to trade.
- **The rare named weapons** (Briarguard Sabre and its sisters) always come Fine or Masterwork.
- **Unwanted weapons can be broken down for shards** at the Weaponsmith.
- **Average shows no word** in the name; you only see Poor, Fine or Masterwork. **Changed by Jay (2026-12-06):** "make average weapons say "average". it may be confusing to some players when they see no wording for the weapons quality." Average weapons now say Average.
- **Jay's answer (2026-12-06):** "yes to all your calls, start the build"

### Q134. The challenge: how should the Arbiter carry itself as the players' opponent? (2026-12-02)
You decided the public release is "AI (gamemaster) vs players". The Arbiter's voice so far is calm, brief, a little formal and never cruel, and the upgrade has it thanking helpers and noticing good climbers. As the opponent it could be either a **fair opponent** (it keeps its own rules, publishes them, respects those who climb well, and its big events are its moves against the town) or a **menacing villain** (taunts, threats, gloating when players die).
- **Recommendation:** the fair opponent. It fits the voice players will already know from alpha and beta, it can't be called rigged because its limits are published on the website, and a villain's taunts written by AI are the easiest thing for critics to mock. It can still be chilling when the mood turns Wrathful.
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision. Jay, same day, on the name: "friendly enough to be accepted as a manager and guide but challenging enough to fight": the fair opponent.

### Q133. The Arbiter: may its weekly findings become my work list? (2026-11-29)
The upgraded design (`docs/superpowers/specs/2026-11-29-arbiter-v2-design.md`, 5.8) has the Arbiter write a ranked list each week of what it can't fix by itself (a ground too deadly, a level range with nowhere to hunt, a quest nobody finishes, bugs players reported), each with its evidence. I would read that list at the start of every session, like your playtest notes, build what is mine to decide, and bring you the rest as questions. Afterwards the Arbiter checks whether the change helped.
- **Recommendation:** yes. Your playtest notes always come first; the Arbiter's list comes second.
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q132. The Arbiter: may it restart a crashed server, and how should it reach you? (2026-11-29)
A night watch beside the server would notice a crash, start the server again (backup first, as the start script does), and write down what happened. Three crashes in an hour and it stops trying.
- **Recommendation:** yes to restarting. For reaching you: a note at the top of the daily report now; later a private Discord message to your phone (that needs you to make a Discord webhook address, which stays out of GitHub). **Added 2026-12-02:** the challenge checklist now needs this before public release (alarms, crash notes and the off switch from your phone: items C5, C9, C11), so the Discord address is needed by then, not now.
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision. The Discord address is only needed before public release.

### Q131. The Arbiter: roll call for hidden bots, and holds on suspicious trading (2026-11-29)
Two new watch-dog powers. **Roll call:** when a character moves like a hidden bot, a harmless wisp appears and waits to be clicked; three misses in a day and the character gets the normal cavebot cut (45% experience, 50% loot) and is flagged for you. No bans. **Tripwires:** if gold or levels arrive far faster than the best possible hunt, or the same rare item appears many times at once, the Arbiter alerts you with the evidence.
- **Recommendation:** roll call on, with the cut applied automatically after three misses. Tripwires alert you only at first; after a season, let them also put that character's trading on hold until you look (stops a duplication bug from flooding the market overnight).
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q130. The Arbiter: a standing for every climber, visible to all? (2026-11-29)
Each player would have a standing with the Arbiter: up for helping new players level, defending the gate, hunting a declared predator; down for preying on new players and deserting arena events. High standing earns titles and a warmer tone from the Arbiter, never power in a fight.
- **Recommendation:** yes, and visible to everyone (on `!ledger` and when you look at a player), so doing good is seen and predators are known before the Arbiter punishes anyone.
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q129. The Arbiter: big events as a rising threat players can stop (2026-11-29)
Instead of a level 4 or 5 simply happening, each would be the end of a story that climbs your 1-5 scale over three to seven days: omens, a ground stirring, elite packs, then the breakout marching on town. Players push the threat back by answering it; ignoring it lets it climb. If the town's defence fails, the level 5 is the result: part of the map changed for a week until players win it back. Small stand-alone surprises still happen in between.
- **Recommendation:** yes. A level 5 becomes something the whole server saw coming and failed to stop, which is a better story than a random disaster, and nobody loses a house or items to it. You still approve each level 5 for the first season (Q124).
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q128. The Arbiter: how much may it tune by itself? (2026-11-29)
"Keeping the balance" needs levers. The upgraded design gives it a few **dials** it may move a little at a time inside narrow limits: a bonus on hunting grounds nobody visits (up to +25% experience and loot, shown on the gate, fading as people come), which creature is boosted today, how often rare roamers appear, what its own bounties pay. It may never touch monster strength, drop tables, prices or experience rates; for those it can only ask.
- **Recommendation:** yes, with those limits. Every move is logged with its reason (`/arbiter why`) and can be undone (`/arbiter undo`).
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q127. The Arbiter: which "predictable events" should it run? (2026-11-29)
You said it should also be in charge of the more predictable events. Today these run on their own clocks: the weekend bonus (rotates every weekend), the Saturday Fishing Derby, the boosted creature of the day, and the old 3-hour world event (which now only runs when the Arbiter is offline). Players light the Beacons themselves.
- **Recommendation:** the Arbiter picks the boosted creature of the day (from what is under-hunted) and announces the weekend bonus and the Derby in its own voice; the dates and rewards stay fixed so players can plan. The Beacons stay in players' hands.
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q126. The Arbiter: how should it punish players who hunt new players? (2026-11-29)
It already watches for this: a kill counts when the victim is a new player (Floor 1: levels 20-26), the killer is 30% or more above them, the kill was unjust and not on Contested ground. Three such kills in a day makes a player a "predator", six in a day by two or more members makes a guild one. You see them in the daily report and with `/arbiter watch`. Nothing happens to them yet. Your two ideas were a kingdom's wizard sent after the guild, and a server-wide hunt.
- **Recommendation:** both, in steps. First offence: the Arbiter warns the guild by name in a broadcast and puts a bounty on its predators, paid by the Arbiter. Again within a week: a "Hunt" event (level 4), where every predator glows on the map for 30 minutes and anyone who kills one gets a reward, with no skull for the hunters. Third time: the Warden-Mage (a new, very tough mage monster made with the art pipeline) spawns near the guild's members wherever they hunt, for an hour. A wrong judgment would hurt, so each punishment is logged with its evidence, and you can cancel one with `/arbiter end`.
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q125. The Arbiter: one-of-a-kind rare monsters (2026-11-29)
Your third moment (a rare monster just above your level, with a great drop, that you will never see again) works today with the four existing rare roamers: when the Arbiter notices a lone hunter, it sends the roamer whose levels reach a little above the player's. True one-of-a-kind monsters need new monsters and art.
- **Recommendation:** make a pool of 6 "once in a season" monsters for Floor 1 (one per level band, each with its own look, a signature attack and a unique drop that can only be earned from it). The Arbiter sends each one at most once a season, to one lone player, and it leaves after 10 minutes if not killed. Art made with the Blender pipeline as usual, sent to you for approval first.
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q124. The Arbiter: do the biggest events (level 5) need your OK each time? (2026-11-29)
Level 4 (for example a held boss breaking out and walking toward town) and level 5 (part of the map changing for a week) don't exist yet: each needs content built first. The game already limits them (level 4 once a day with 6+ players online, level 5 once a week).
- **Recommendation:** level 4 runs on its own; level 5 waits for your yes each time (the Arbiter suggests it in the daily report, you approve with one command), at least for the first season. Tell me which level-4 and level-5 events you want first; my picks: "the Breakout" (Floor 1's boss escapes and walks the road toward Hearthgate, players stop it before the gate) and "the Blight" (one hunting ground turns into a harder twisted version of itself for a week).
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q123. New-player protection: my math and the opt-out (2026-11-29)
You set protection to level 20 with an opt-out, growing as floors open. What I built: protected below level 20 on Floor 1 (was 50); later it becomes a quarter of the highest open floor's top level, never below 20 (so it stays 20 until a floor's levels reach 80, and is about 75 when a floor tops out at 300). From level 10 a protected player can say `!pvp fight` to give up protection (and `!pvp safe` to take it back); each change locks for 24 hours so nobody flips it mid-fight. The first 2 hours of play stay protected at any level, as before.
- **Recommendation:** keep this. One effect to know: Floor 1 now has PvP for levels 20-30 outside town and the Guarded land (before, nobody on Floor 1 could fight).
- **Jay's answer:** Jay, 2026-12-02: "yes to all your recommendation." So the recommendation above is now the decision.

### Q121. The AI game master's name: "the Arbiter"? (2026-11-29)
The in-story AI that runs the tower needs an original name (never "Cardinal"). It will speak on the wiki ("Ask the Arbiter") and later announce world events.
- **Recommendation:** **the Arbiter**. Short, calm, sounds like something that keeps the rules of a world; used nowhere else in the game. Other options if you prefer: the Warden of the Spire, the Keeper's Mind, the Loom.
- **Jay's answer:** Jay, 2026-12-02: "the Arbiter system will be what we be calling it. it sounds friendly enough to be accepted as a manager and guide but challenging enough to fight." The name is final: the Arbiter.

### Q113. A summoner style? (2026-11-28)
You asked: "one of the style choices could be a summoner? thoughts on this? this is a mechanic that already exists in tibia and we could have a lot of fun with it."
- **My view: yes, it fits.** Tibia players know summons, and a pet that fights beside you is fun.
- **Where:** the Mystic's Wildcaller path. Its "kill it" final (Blightcaller) becomes the summoner: you call one or two wild beasts that fight for you, and your own spells hit weaker. Blightcaller's poison thorns become one of its spells. Frostwarden stays the controller. Tibia's druids are the nature callers, so it feels natural.
- **Problems summons caused in Tibia, solved from the start:** at most 2 beasts; they never block other players' paths and can't be used to trap a player; their kills count for their owner (no stealing kills); they vanish if the owner logs out or goes too far; they don't work with the cavebot (no AFK army).
- **Other options:** make the summoner an Arcanist style instead (fire spirits); or give every class one small summon at a high level, the way newer Tibia gives every vocation a familiar.
- Assumed until you answer: the Mystic summoner in place of Blightcaller.
- Jay's answer:
- **Jay's answer (2026-11-28):** "if its already been tested and tibia caused trouble in tibia, maybes its a system we should just exclude and avoid then." Excluded; Blightcaller stays.

### Q46. When do players pick their class path? (rewritten 2026-11-27)
Each class splits into two paths (for example Ranger: Marksman or Trapper). Today that choice comes at about level 37, just after Floor 1 ends, so someone who only plays Floor 1 never gets to choose.
- **(a)** A free try-out of both paths at about level 25, the real choice still at 37.
- **(b)** Move the real choice earlier, to about level 30 (around the Axe-Lord).
- **My recommendation:** settle it when we talk about the new style trees (Q103), since it's part of the same system. Until then: (a).
- **Jay's answer (2026-11-27):** "like you said, ill cover it in our convo about it"
- **Jay (2026-11-28):** "the 1st style choice should come upon players arriving to floor 2. the second can happen at mastery level 10 as planned." Built into the design (section 8.1): the path is chosen on first arriving on Floor 2, the final style at Mastery 20 (around level 110) as planned; the free try-out stays at Mastery 5 on Floor 1. Check: by "mastery level 10" did you mean the second choice stays where it was planned (Mastery 20)? Assumed yes.
- **Jay (2026-11-28):** "the time gap between first choice and second choice is a little too big. maybe mastery level 15? im shooting for the second choice to be around level 80-90." Settled: first choice on arriving at Floor 2; second at Mastery 20, sped up to land around level 85 (style design 9.1). The free stance is replaced by a sealed Path Trial at the trainer (9.2).

### Q103. The new style trees: my calls (2026-11-27)
Written in `docs/superpowers/specs/2026-11-27-style-trees-v2.md` from your brief. Not built yet (roadmap ST1). Every class now forks into two jobs, then into an "extreme" version that pays with a minus or a "balanced" one with no minus.
- **Vanguard:** Bulwark (shield tank) → **Ironwall** (-20% damage, much tougher, taunts) or **Bladeward** (tough and still hits, counter-strikes). Reaver is unchanged. **Recommendation: keep.**
- **Bulwark needs a shield, not a sword:** any one-handed weapon plus a shield counts, so axe and club players can tank too. **Recommendation: keep.** (Say "sword only" if you want it strict.)
- **Mystic:** Wildcaller → **Blightcaller** (big damage, little control) or **Frostwarden** (holds groups in place). Lifebinder → **Dawnmender** (heavy heals and buffs, -15% damage) or **Briarmender** (5% less healing than a Lifebinder, damage that heals allies). **Recommendation: keep.**
- **Arcanist:** Emberwright (destruction) → **Cinderheart** (boss-breaker) or **Ashwalker** (burning ground). Stormbinder (control) → **Tempest** (skirmisher) or **Spellbreaker** (makes the whole party hit harder). **Recommendation: keep.**
- **Ranger:** Marksman → **Deadeye** (boss sniper) or **Volley Captain** (crowds). Trapper becomes **Huntwarden** (control and support) → **Snareweaver** (solo kiter) or **Pathfinder** (party speed and heals, low damage). **Recommendation: keep.**
- Aegis Warden and Wardkeeper are retired (their party shields fold into Shieldwall Vow and Second Dawn). Test characters who picked them get a free re-pick.
- **Jay's answer (2026-11-27):** "i need to talk about this in more depth" Nothing is built (ST1 waits) until we talk.
- **First talk (2026-11-27):** Jay likes the trees but wants them easy to take in, Reaver rebuilt around an off-hand weapon, and a closer look at Dawnmender, Spellbreaker, Pathfinder and Snareweaver. Changes written in the design's section 7 (also: how choices are shown, via the class trainer's summons). Still open: Jay's reactions to section 7, Twin Fang's place (section 7.3), and Q46.
- **Second talk (2026-11-28):** "i love pretty much everything thats been created for styles ... all of the balances look good to me." Approved with changes (design section 8): first choice on arriving at Floor 2, briars stay with the Mystic, monsters build resistance to being held (bosses can be held once, then not for a while). Still open: Q113 (summoner) and Q114 (hero weapons).
- **Settled (2026-11-28):** approved, with the changes in style design sections 7-9. Only the hero weapons remain (Q114).

### Q110. Keep Hardcore mode after all? (2026-11-27)
You asked "why did we remove that all together?" It came from Q55, which you answered "yes" in the long list. My reason then: three modes split a small player base three ways, and Hardcore sits in the middle (Normal is the game, Death Game is the headline), so fewer people talk about it. Nothing is removed yet; QA11 is on hold.
- **(a)** Keep all three modes, as built.
- **(b)** Two modes (Normal and Death Game).
- **My recommendation:** (a). It is already built and working, and it gives players who want risk without permanent death somewhere to go.
- Assumed until you answer: (a), all three stay.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes keep hardcore, i see no reason to remove it." All three modes stay. QA11 now only does Q80 (free blessings only below level 8 for Hardcore and Death Game).

### Q111. What is cooking for? (2026-11-27)
You asked whether cooking levels up, and what it is for, since Tibia lets you eat raw fish. As designed it is a small hobby, not a skill with levels: about twelve dishes on Floor 1, each giving one slow comfort outside fights (health regeneration, carrying a bit more, a longer light, faster walking in town); a Cookbook of dishes you've discovered, two titles, and feasts a party shares at a camp fire. No fighting power. Raw fish stays edible as in Tibia. The theft-proof cooking task (QA1) is on hold until you choose.
- **(a)** Keep it as a small hobby (collect dishes, titles, party feasts).
- **(b)** Make it a real skill that levels up, with better dishes at higher levels.
- **(c)** Cut it; food is just food, as in Tibia.
- **My recommendation:** (a) if you like collecting things; otherwise (c). A levelled skill (b) is one more system to explain, which you said you want to avoid (Q105).
- Assumed until you answer: (a), but nothing more is built on it.
- Jay's answer:
- **Jay's answer (2026-11-27):** "cooking should have fighting boosts behind it. i love the idea of different effects from different meals. that will also give unoffical roles to people outside of combat. if it is possible to add it as a skill that can be leveled i think i would prefer it. that would also preserve better boosts for players who have grinded the skill. see if its do-able please" **Doable:** Tibia's own skill list is fixed, but our Mastery already works as a levelled skill the server saves and our client shows; cooking can work the same way (a Cooking level that rises with each dish, better dishes and stronger boosts at higher levels). Design first, then build: roadmap QA1.

### Q112. Ascended weapons: what is worth the hard grind? (2026-11-27)
You said "thats not enough of a benefit". The grind: carry your awakened Floor 1 weapon through all of Floor 2 (about 20% weaker than switching) and beat the Floor 2 boss with it. Options:
- **(a)** It becomes as strong as the **best**-quality Floor 3 weapon: the grind skips Floor 3's weapon hunt.
- **(b)** One step below the best quality on Floor 3, **plus a perk only Ascended weapons have** (for example one sword skill that hits a second target, or a combo that stays open longer).
- **(c)** It keeps ascending: beat each new floor boss with it and it climbs again, so a dedicated player can keep one weapon for the whole season.
- **My recommendation:** (b) now, and (c) later as the long-term goal. The perk makes it feel special without making every Floor 3 weapon pointless.
- Assumed until you answer: (b). Roadmap WA6 waits for your answer.
- Jay's answer:
- **Jay's answer (2026-11-27):** "i agree. for now im leaning b and C maybe as long term goal." So: one step below the best quality on Floor 3 plus a perk only Ascended weapons have; ascending again at each floor boss (c) is the long-term goal, decided when Floor 3 is real. Roadmap WA6.

### Q84. Double loot: keep it? (rewritten 2026-11-27)
A server setting doubles the chance of every monster drop. Our gold plan was written for normal drops, so right now players get about a quarter more gold than planned, and a few items (gems, cheese) drop twice as often as intended.
- **(a)** Keep double loot (it feels generous) and I lower the few items that matter, so the plan and the game match.
- **(b)** Switch to normal loot.
- **My recommendation:** (a).
- Assumed until you answer: no change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "why would we keep every drop at a doubled rate...?" Fair point: there is no good reason beyond "feels generous", and it breaks our gold plan. **Switching to normal loot (1x)** and checking the drop tables still give the planned gold. Roadmap QA20.

### Q91. Should one guild be able to take every spot at the first Axe-Lord kill? (rewritten 2026-11-27)
The first party to kill the Axe-Lord each season gets their names on the Monument and the first-clear rewards, for up to 20 players. A big guild could fill all 20 spots, so nobody outside it ever gets that honour.
- **My recommendation:** at most 10 of the 20 spots per guild; the rest go to other players in the fight.
- Assumed until you answer: no limit (today's game).
- Jay's answer:
- **Jay's answer (2026-11-27):** "cap at 10. later boss fights the cap will be removed." Roadmap QA19.

### Q79. Floor 1 swords: what feels right to you? (rewritten 2026-11-27)
You said "no i dont think i like this" about the change where the Vanguard's reward swords (from Captain Dorrow) became the best swords on Floor 1 and the weaponsmith stopped selling the expensive spike sword. Which do you want?
- **(a)** Shop swords and reward swords about equal; you pick by looks and price.
- **(b)** The reward sword is a bit better than the shop, but rare drops and the higher weapon qualities (your Q105 idea) are the best.
- **(c)** Put it back the way it was (shop swords, including the spike sword, beat the reward sword).
- **My recommendation:** (b). It fits the new quality system: shop = "average", rare drops reach the top.
- Assumed until you answer: (b), built together with the weapon qualities (QA5).
- Jay's answer:
- **Jay's answer (2026-11-27):** "B" The reward sword is a bit better than the shop; rare drops and the top weapon qualities are the best. Folded into QA5.

### Q13. Should floor bosses open on a calendar? (rewritten 2026-11-27)
Without a limit, a big guild could clear all 10 floors in the first week and the season's story would be over. So each floor's boss room opens on a set day: Floor 2's boss no earlier than day 3 of the season, then one more floor every 6 days. Each opening becomes an event everyone waits for. (It's built, and only runs once a real season starts, so your tests are never blocked.)
- **My recommendation:** keep it.
- Jay's answer:
- **Jay's answer (2026-11-27):** "no, if an hungry guild wants to wipe the game, i welcome them. thats also players who spend money. no set day when the boss doors open. its upon players being ready. this theory will be tested upon the 1st test season." Roadmap QA21 takes the calendar gate out.

### Q22. The friends test: only Floors 1 and 2? (rewritten 2026-11-27)
For the friends weekend, only Floors 1 and 2 would be open. The arena, the siege and the shop stay off; the daily and weekly goals (Season Path) stay on. Everything is wiped afterwards.
- **My recommendation:** yes.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes"

### Q27. Canary's "Forge" (fuse items to upgrade them): switch it on later? (rewritten 2026-11-27)
The engine has a Forge where players fuse two items into a stronger one, which uses up gold and items. We already have weapon tiers, and weapon qualities are coming (Q105).
- **(a)** Keep it off for good; tiers and qualities are enough.
- **(b)** Switch it on from Floor 3 as an extra way to spend gold.
- **My recommendation:** (a) now that qualities are coming: one upgrade system is easier to understand than two (your "too complex" point in Q105).
- Assumed until you answer: off.
- Jay's answer:
- **Jay's answer (2026-11-27):** "off sounds good"

### Q28. One gold vault for all your characters? (rewritten 2026-11-27)
You once asked for "a banker that can store gold between all accounts". What I built: every character on **your** account can reach one shared vault at any banker, so your characters can pass gold to each other. Sending gold to a **different** player still works as in Tibia ("transfer").
- **My recommendation:** keep it like this. If you meant something else, say it in a sentence.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes"

### Q108. Which of the 11 Batch 14 items get their own picture? (2026-11-27)
You approved my art style but not the designs: they looked like items Tibia already has. New rule (I0): a new item
never looks like a Tibia item. Ordinary things don't need new art at all, the same as with corpses.
**My recommendation (assumed until you answer):**
- **Redesign with shapes Tibia doesn't have** (these are rare drops and keepsakes players show off): the four rare
  weapons (Briarguard Sabre, Copsewood Bow, Wand of Ember Script, Thornward Rod) and the three keepsakes (Millrace
  Boots, Shrinekeeper's Pendant, Warden's Signet).
- **Keep the Tibia item, no new art**: Inn Tankard (mug), Plains Map (map), Message Bottle (message in a bottle),
  Brass Spyglass (telescope). They are ordinary things, and Tibia's versions already fit.
- Jay's answer (2026-11-27): "Yes, redesign them"

### Q106. Should a weapon keep growing after its awakening? (2026-11-27)
Your question: a Floor 1 weapon awakened at the Floor 1 boss, then taken all the way to a Floor 2 boss kill. Full answer in `docs/superpowers/specs/2026-11-27-weapon-review.md` section 5.
- **Recommendation: yes, once, as "Ascended".** Beat the Floor 2 boss holding your awakened Floor 1 weapon at familiarity 10 (earned by you) and having done at least 10% of the damage yourself. It gets a new name, your name carved in it for good, combos that stay open 1 second longer, a sparkle, the title Unbroken and a server announcement. Later you can lay it to rest as a house trophy and your current weapon jumps 2 familiarity levels.
- **My push-back: no extra power.** Power given at the Floor 2 boss only matters on Floor 3, where a small boost does nothing and a big one would make switching weapons pointless. So the reward is pride and story. It's a challenge run (about 20% less damage on Floor 2), not the best path.
- **It stops after one floor.** Two floors up the old weapon does about half the damage; I'd revisit a "Legend" mark when Floor 3 is real.
- Jay's answer:
- **Jay's answer (2026-11-27):** "you want the weapon to have a sense of purpose and accomplishment behind it. it wont be an easy feat to do. so it should be worth it. but not so powerful it nullfies all floor 3 weapons. i need help balancing it." **Claude's balance:** ascending raises the weapon to the strength of an average-quality Floor 3 weapon, never above. So it carries you into Floor 3 and stays useful there for a while, but good Floor 3 gear still beats it. The pride rewards stay (new name, your name carved in, the title, the announcement). It does not grow again after that. Roadmap WA6.

### Q105. How many weapons per class? (2026-11-27)
- **Recommendation: six kinds per class on every floor**, each from a different place: Steady (Captain Dorrow, as now), Swift (the Weaponsmith sells it: softer hits, faster sword skills), Heavy (the Gate Hound drops it: bigger hits, slower skills), Elemental (a side quest: fire, ice, earth or energy), Rare (elites, as now) and Relic (a hidden beast; secret). All roughly equal in strength, so none is "the right one". The Ranger also gets the missing spear.
- **Vanguard two-handed weapons hit 10% harder** to pay for losing the shield. **Recommendation: keep.**
- **Retune:** the Weaponsmith can move your tiers from one Floor 1 weapon to another, losing one tier, so trying a new weapon doesn't throw away your shards. **Recommendation: keep.**
- Jay's answer:
- **Jay's answer (2026-11-27):** "i dont like this idea. its getting into to many systems and to complex for an average person. you can change it to different qualities of weapon, poor, average, etc, to the highest quality. that will help to extend certain grinds if thats the goal of this system." The six kinds are dropped. A design for weapon qualities comes first (roadmap QA5); the Ranger spear stays (Q88).

### Q104. Familiarity resets when a weapon changes hands: the details (2026-11-27)
Your rule: tier stays on the weapon, familiarity resets when it changes owner.
- **Recommendation: it resets the first time a different character holds it in their weapon hand or fights with it**, not at the moment of the trade. Same result for every real trade, market buy or corpse loot, and much more reliable to build. A friend who only carries it in a bag doesn't reset it.
- **Your own other characters count as a new owner.** Otherwise a high-level alt could level familiarity for a new character. **Recommendation: keep.**
- Lending a weapon for one hunt resets it twice (for the friend, then for you when you take it back). A weapon remembers one fighter. Its look text says who: "familiarity 6/10 with Aldra".
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes"

### Q102. Ground features, cooking and Town Works: my smaller calls (2026-11-27)
Built (roadmap FD2, FD4, FD5). I assumed each of these; tell me if you want one changed.
- **Cooking is "drop it on the fire".** The game client cannot "use" food on something, so you drag raw food onto a campfire and it cooks right there; drop a second ingredient on the dish to combine. **Recommendation: keep.**
- **The three grounds the design left open:** Bramble Run gets berry bushes (berries for cooking, now and then a thornsnap wakes), Smugglers' Ridge gets hidden stashes under loose stones (gold, and two bandits come running), the Fallen Bastion gets an old ballista you can fire at the ruins. **Recommendation: keep.**
- **Works project 4:** the Old Watchtower has no tower to climb yet, so "repair the collapsed stair" became "clear the keep's fallen north gate" (a second way into the keep). When the tower gets real floors (MR5) it can become the stair again. **Recommendation: keep for now.**
- **The Stair Camp's healer and seller are objects, not people:** a healer's shrine (full health and mana out of a fight) and a supply crate (health potions at the shop price). **Recommendation: keep; real NPCs later if you want them.**
- **The Bandit Lieutenant and the signal fire are group-sized:** a lone level 28 dies to either (they sit in the deep loop and the apex). **Recommendation: keep; they are meant to be done with friends.**
- **NPCs do not buy dishes yet** (the design says "for little"); players can still sell them to each other. Open task FD4b.
- **Jay's answer (2026-11-27):** "no this system wont work. players will steal from each other. make it so that fish are used with crosshairs and then from there used on a fire to cook. that or a special fire needs to be created with stations so that players cooking wont have there stuff stolen" Roadmap QA1.

### Q100. Adventure layer, my smaller calls (2026-11-27)
Built from your answers in Q99. These are mine; say if you want any changed.
- **Riddles:** I rewrote all 13 Floor 1 hints as riddles with no place names, directions or NPC names. A riddle shows only on Vesper's list once that secret is sold, or in your Journal if a message bottle gave it to you. Nobody sees all the riddles by default any more (before, the Journal showed every hint to everyone).
- **The purse:** 1,000 gold for every secret, into the bank, once per account. The three gear secrets also pay Vesper's top price if sold, without saying why.
- **Where secret gear sits:** the Millrace Boots under the mill and the Warden's Signet in the walled-up cell. The Shrinekeeper's Pendant goes to everyone who fights the shrine's two guardians. They can't be traded, dropped, stored or sold. Next season they move with the season remix.
- **Rare weapon pictures:** until Grok's icons arrive, the rare wand and rod borrow stronger base items, scaled back so they never out-damage the quest weapon. Side effect: they need level 13 to wield.
- **On the Monument and board:** a first find of a secret reads "A secret of Floor 1 (no. 3): Name". It never says where or which one. Hidden beasts and elites are named.
- **Recommendation:** keep all of it. Assumed until you answer.
- Jay's answer:
- **Jay's answer (2026-11-27):** "secret gear can be traded." The rest stays as built. Roadmap QA2.

### Q98. Hearthgate v4.1: where should Waycrystals land? (2026-11-27)
You first said the Hearth's top floor would be the Waycrystal landing, together with the Monument; then you asked to flip the floors so the lockers and bank are upstairs. I moved the Monument down with the rest, so crystals now land on the Hearthstone on the ground floor (the same spot as respawning).
- **Recommendation:** keep it on the ground floor, next to the Monument, so everyone arriving walks into the busy hall and climbs the stairs to the lockers.
- Assumed until you answer: ground floor, on the Hearthstone.
- Jay's answer:
- **Jay's answer (2026-11-27):** "good" Waycrystals land on the Hearthstone on the ground floor.

### Q82. Can players attack each other in the boss rooms below level 50? (2026-11-26, Floor 1 review A4-2)
Today anyone can attack anyone in the Gate Hound's arena and the Axe-Lord's hall, whatever their level. A level-60 could wait in the hall and kill a level-30 party mid-fight.
- **Recommendation:** in boss rooms, players can only attack each other from level 50.
- Assumed until you answer: no change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes" Roadmap QA7.
- **Changed by Jay (2026-12-22):** "i think there should be no PVP inside of a boss room. that doesnt make any sense and doesnt create any situations other than griefing". So from now on no player can attack another inside any boss room, at any level (this replaces the level rule above). Built and played the same evening (QA27, commit a276de38); DESIGN.md 3.2 and 6.3 carry his words.

### Q85. Do Tibia's item names count as "CipSoft names"? (2026-11-26, Floor 1 review)
Many items keep their Tibia names ("magic plate armor", "wand of vortex"). Our name rule covers monsters, NPCs and places.
- **Recommendation:** rename the items players see most (weapons, armour, wands and rods sold or dropped on Floor 1) before the friends test; leave the rest for later.
- Assumed until you answer: no change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "no, tibia items should keep tibia names. the only thing with unique names are custom items we have built" Written into DESIGN.md and CLAUDE.md (the naming rule).

### Q86. Should upgraded gear need a level to wear? (2026-11-26, Floor 1 review B4-9)
A tier-5 weapon can be traded to a level-8 character and wielded at once.
- **Recommendation:** a level requirement by tier (tier 3: level 20, tier 5: level 30).
- Assumed until you answer: no change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes" Roadmap QA9.

### Q87. Mastery respecs only from the donation shop? (2026-11-26, Floor 1 review)
- **Recommendation:** also a steep in-game route (gold that grows with each respec), so the shop sells convenience, not the only way.
- Assumed until you answer: no change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes for weapon mastery" Roadmap QA10.
- **Changed by Jay (2026-11-27):** "no i only want WEAPON masteries to be able to reset with gold. though thinking on it, im not sure why you would want to. i want class mastery to reset with in game donation only." So the class Mastery respec stays shop-only and no gold respec is built (QA10 cancelled; there is no separate weapon mastery to reset).

### Q88. Spear Rangers have no barracks weapon (2026-11-26, Floor 1 review B4-3)
Rangers who use spears get nothing from the barracks the bow users get.
- **Recommendation:** add a Trailwarden Spear on the same tiers as the barracks bow.
- Assumed until you answer: no change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes rangers should have spears they can use" Roadmap QA17.

### Q90. Solo players and the Stair Key (2026-11-26, Floor 1 review A3-2 and A5-1; FYI)
The review worried that the Stair Key step (30 Road Bandits) needs a group. Checked on the built map: the Bandit Road's surface already holds Road Bandits in ones and twos only (11 on the surface, the Captain alone at the camp); the packs of 3-4 are in the Smugglers' Cellar below, which is the party part.
- **Recommendation:** keep it as it is: a solo player can finish the step on the surface.
- Assumed until you answer: keep.
- Jay's answer:
- **Closed (2026-11-27) as FYI.** Jay wasn't sure what the Stair Key step is, so in plain words: the Axe-Lord's hall is locked behind the Stair Key, made from three pieces: one from the Gate Hound, one from the Stonehorn Ram, and "Iron for the Stair" (kill 30 Road Bandits for the guard captain). The bandits on the road come in ones and twos, so one player alone can do that piece. Nothing to decide; the story behind it is part of Q101.

### Q92. The private boss hall without the Stair Key (2026-11-26, Floor 1 review A4-7)
After the first clear, any party can say !private at the top of the labyrinth and fight the Axe-Lord alone, Stair Key or not.
- **Recommendation:** keep it as a catch-up for late climbers, but each member needs the Stair Key.
- Assumed until you answer: no change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes" Roadmap QA8.

### Q81. Three hidden bugs fixed tonight change how strong and how fast everyone is (2026-11-26, Floor 1 review; FYI and one choice)
The review tested with a real character and found three things that had never worked, although 281 automatic tests passed: (1) the damage bonus of weapon tiers, familiarity, the awakening, Mastery and trophies was never applied; (2) no experience bonus or cut was ever applied (Hardcore +25%, Death Game +50%, the cavebot's 45%, Beacons, weekend events, the boosted creature), nor the double skill training below level 50; (3) the cavebot's loot cut crashed on every kill, so botting gave full loot. All three are fixed and checked on real test characters. What you will notice: a character with an upgraded weapon now hits up to 61% harder (a tier-3 weapon about 30%), Hardcore and Death Game level faster, botting really is slower, and melee and magic skills below level 50 train twice as fast as they did yesterday.
- **Recommendation:** keep all of it (it is what DESIGN.md always said), and I re-measure the Axe-Lord and the hunting pace with the bonuses working (roadmap RV1, RV2) before anything is retuned. If the doubled skill training below 50 feels too fast once you play it, say so and I'll halve it.
- Assumed until you answer: keep.
- Jay's answer:
- **Jay's answer (2026-11-27):** "good"

### Q80. Should a Hardcore death risk your items before level 22? (2026-11-26, Floor 1 review)
A Hardcore death already costs experience at any level (tested: a level-15 Hardcore character lost 7.5%, a Normal one nothing). But the game hands every character its blessings back at each login up to level 21 (the engine's "starter blessing"), so a young Hardcore character never drops an item, while it earns 25% more experience and 15% more loot from the first minute.
- **Recommendation:** Hardcore and Death Game characters keep the free blessings only below level 8 (the first minutes). From level 8 a Hardcore death costs the full 15% and can drop gear, unless the player buys blessings from the priest. I built and tested this tonight and then took it out again, because it is your rule to change: it is a 20-minute job to put back.
- Assumed until you answer: no change (today's behaviour stays).
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes" Hardcore is dropped (Q55), so this now applies to Death Game: free blessings only below level 8. Roadmap QA11.

### Q77. Normal climbers below level 50 keep their items when they die (2026-11-26, party playtest)
The game has always told young Normal climbers "your death cost you nothing", but from level 22 (when Tibia's free starter blessing ends) a death without blessings dropped the whole backpack and some gear, and the engine still took experience. Both are fixed to match the promise: below level 50 on Normal you keep your experience and your items (the game hands out the blessings for free at each login). Hardcore and Death Game keep their risk. (My call; you can veto.)
- **Recommendation:** keep it. Floor 1 deaths then cost only the walk back; if you want a sting before 50 (your "challenge" goal), say so and I'll make the message and the Registrar say clearly what a death costs instead.
- Assumed until you answer: yes, keep items and experience below 50 on Normal.
- Jay's answer:
- **Jay's answer (2026-11-27):** "i think it should be normal characters below level 30" So Normal characters keep their items and experience on death below level 30 (was 50). Roadmap QA3.

### Q76. Looted coins go straight to the bank (2026-11-26, party playtest)
In the party playtest a level-15 tank's backpack was half full of coin stacks and the next purchase failed. I switched on the engine's "coins to the bank" option: gold from monsters goes into your bank account, quest gold too, and shops already take the price from the bank. (My call; you can veto.)
- **Recommendation:** keep it. Less clutter, and nobody loses coins on the floor.
- Assumed until you answer: yes (it is on after the next restart).
- Jay's answer:
- **Jay's answer (2026-11-27):** "no, they should stay in the bag until the player deposits them in the bank." Roadmap QA4.

### Q75. Should the solo grounds stay this safe for a party, and dying cost nothing below level 50? (2026-11-26, party playtest)
Three test characters went from level 3 to 21 as a party without one death; the first deaths came at the Bandit Road (a group ground), which matches the design. On Normal, dying below level 50 costs no experience ("young climber"), so on Floor 1 a death only costs the walk back.
- **Recommendation:** keep both for now. The solo grounds are meant for one player; a party there is supposed to be comfortable. Your "challenge" lives in the group grounds, caves and bosses. Revisit after your solo playthrough.
- Assumed until you answer: no change.
- Jay's answer:
- **Settled by Jay's Q77 answer (2026-11-27):** free deaths for Normal characters stop at level 30, not 50. The solo grounds stay as they are.

### Q74. A "share the gold" option for parties? (2026-11-26, party playtest)
Loot goes to whoever gets the kill credit, so the tank ended with 1,250 gold and the healer with 56 (not enough for mana potions). The bank's "transfer 200 to Fern" works, and the Journal now teaches it.
- **Recommendation:** later (after Step 3, per the "nothing new" rule), add a party switch that splits looted gold evenly between nearby members, straight into their banks.
- Assumed until you answer: only the Journal tip for now.
- Jay's answer:
- **Claude's call (2026-11-27)** (Jay: "this is primarily game logic. you decide"): later, after the full Floor 1 run; the Journal tip stays meanwhile.

### Q73. Let Bristle Boars come in twos? (2026-11-26, 10.4)
Boar Meadow (levels 9-15) is the one ground that still can't feed a crowd: the measurement gave four hunters only 57-89 kills an hour each (200 is the aim). Boars are "loners" (my call when the spawn habits were set): always alone, never doubled, so the meadow can only grow by adding more single boars, and the danger and rest-spot rules allowed just two more.
- **Recommendation:** make boars a "pair" (ones and twos). The meadow would roughly double without changing its layout, and the Vanguard ground keeps hard hitters that walk up to you. The elite (Old Bristleback) stays alone.
- Other option: keep them loners and add a second small boar ground for levels 9-15.
- Assumed until you answer: no change (boars stay loners).
- Jay's answer:
- **Claude's call (2026-11-27)** (Jay: "this is primarily game logic. you decide"): boars come in ones and twos; Old Bristleback stays alone. Roadmap QA14.

### Q72. A launch-week crowd boost for the harder hunting grounds? (2026-11-26, N2)
The measurement (docs/N2_capacity.md) says Floor 1 feeds about 30 hunters at once at a good pace, about 9 of them in the
level 9-30 grounds; the launch target is 150. The lead session will make the grounds bigger (10.4). Separately: you
decided the crowd system lets harder grounds grow only to 1.5 times "so good spots stay worth competing for" (Q31). In
the test it added 20-60% when a ground filled up.
- **Recommendation:** keep your rule, and let the bigger map (10.4) do the work. Optionally, for the first week of a
  season only, let the harder grounds grow to 2-3 times, when everyone is on Floor 1 at once.
- Assumed until you answer: no change (your rule stays).
- Jay's answer:
- **Claude's call (2026-11-27)** (Jay: "this is primarily game logic. you decide"): yes, for the first week of a season only, the harder grounds may grow to 2x when full. Roadmap QA15.

### Q71. Outfit addons: who gives them and what they ask (2026-11-26, 6.5c)
You approved all sixteen addon drawings. Now each one is a quest reward (my calls, you can veto any of them):
- **Who:** Vanguards ask Captain Dorrow, Rangers Hunter Brannoch, Arcanists Vesper, Mystics Fisher Corwin. Say "outfit" to them. A class only gets its own two quests; the second needs the first. At level 14 the game tells each player who to ask.
- **Addon 1** (from level 14 to 17): beat one of Floor 1's six elites, the rare lone leaders (Vanguard: Moonhowl; Ranger: Blackthorn; Arcanist: the Prism Shardling; Mystic: the Mossback Snapper).
- **Addon 2** (from level 19 to 24): a harder job (Vanguard: the Granite Warden; Ranger: 40 bandit crossbowmen; Arcanist: 30 hedge hexers; Mystic: 40 field shardlings).
- Each pays some experience too, and unlocks the addon on both the man's and the woman's outfit.
- **Recommendation:** keep it like this. Elites are rare, so addon 1 is a small hunt of its own, and an addon shows you did it.
- Assumed until you answer: yes.
- **Changed 2026-11-27 (adventure layer, roadmap AD5, my call):** three of the addon 2 jobs were plain kill counts, so they are now a hunt for a named target that comes out after you drop 15 of its kind in its ground (the Journal says so): Ranger: outshoot **Deadeye Sorrel** on Smugglers' Ridge (was 40 crossbowmen); Arcanist: take the book from **the Page-Thief** on the Bandit Road (was 30 hexers); Mystic: calm **Glasswing**, the oldest shardling, in the Shard Fields (was 40 shardlings). If it gets away (10 minutes), 5 more kills call it back. Vanguard's Granite Warden is unchanged. Veto any of them and I put the kill count back.
- **Jay's answer (2026-11-27):** "you decide." Kept as built, including the three named-target hunts.

### Q69. Hearthgate's buildings: reshape them, or leave that to the final polish? (2026-11-26, N3)
I dressed Hearthgate (market parasols, goods and a cart by the stalls, flower pots round the Hearth, a well, a covered wagon, braziers at the gates, two campfires, and a notice board in the square with live news: the floor race, the beacon, the weekend bonus, the biggest bounties). What's left of N3 is "varied building shapes": today every house is the same square box. The houses are saved in the database (the game restores their doors on boot), so reshaping them can break owned houses.
- **Recommendation:** leave the houses' shapes to the Cowork polish near the end, as planned; I reshape only the shops and public buildings (an L-shaped inn, a tower over the gate) if you say the town still looks generated after you walk it.
- Assumed until you answer: leave it to the polish.
- Jay's answer:
- **Settled (2026-11-27):** Hearthgate v4 (Q97) replaced the identical houses with three neighbourhoods; the rest waits for the final polish.

### Q67. Floors 2-4 are real places now; each has its own twist (2026-11-26, R13b / S6)
Floors 2, 3 and 4 each have eight walled hunting grounds, built like Floor 1's: one training ground beside town, one ground for each class, two mixed, one party ground and party caves, with the apex as the big-group ground. The easiest grounds are next to town, the hardest far north. Each floor has one behaviour the floors below don't (my call):
  - Floor 2: the herd animals (grazers, striders) run when badly hurt and come back once they've recovered.
  - Floor 3: the plant creatures (moss crawlers, husks) regrow if you leave them.
  - Floor 4: Reed Witches mend the monsters around them; kill the witch first.
Also: the walk test in the client found that Floor 2's ordinary monsters were far too strong once a whole loop woke at once (a level 60 test Vanguard died in the level 35-41 ground). Ordinary monsters on Floors 2-10 now hit at 60% of the old numbers; bosses are unchanged.
- **Recommendation:** keep the twists. When you reach Floor 2 in a playtest, tell me whether Grazing Downs feels right for a fresh level 35.
- Jay's answer:
- **Closed (2026-11-27) as FYI** (Jay: "not sure what this question means"). In plain words: Floors 2-4 each have one special monster behaviour, and their ordinary monsters were made weaker after a test. Floor 2+ work is paused until Floor 1 is finished, so there is nothing to decide now.

### Q65. I raised the party experience bonus from +30% to +50% per extra member (2026-11-26, S1b)
The new economy model, checked against a real five-character party run, showed that hunting in a party cave paid each member only about 1.25 times what the same player earns hunting that ground alone. DESIGN.md says team hunting must beat solo, and the target for group grounds is 1.5 times. So I changed the bonus (it is marked as my call): a party of four, one of each class, now gets 70% of every kill's experience each (it was 55%). In the party caves that works out to about 1.5 to 1.9 times what a solo hunter earns there (it was about 1.15 to 1.5). Gold is not affected; loot is still split as before.
- **Recommendation:** keep +50%. If parties feel too strong in your playtest, +40% still beats solo (about 1.3 to 1.7 times).
- Your answer: (keep / go back to +30% / other number)
- **Claude's call (2026-11-27)** (Jay: "if it makes sense to do that and thats what tibia or other servers typically do"): keep +50%. Tibia itself gives a mixed party of all four vocations a 100% bonus before splitting, so a four-class party earning more each than a solo hunter is normal for Tibia, and DESIGN.md says team hunting must beat solo.

### Q63b. Rename the Bristle Boar? (2026-11-25)
You called the red-crested boar the "fire boar" and said "it might be named frenzied boar or just regular boar". It is our Bristle Boar today (Boar Meadow), and it now walks across the website banner.
- **Recommendation:** keep "Bristle Boar" for the common one, and save "Frenzied Boar" for a rarer, angrier red variant later (a money monster vets hunt for), so the name means something.
- Other option: rename the common one to Frenzied Boar now.
- Assumed until you answer: keep Bristle Boar.
- Jay's answer:
- **Settled (2026-11-27):** the common one stays Bristle Boar; "Frenzied Boar" became the rare roaming boar (adventure layer).

### Q62. New rules on the website and sign-up page (2026-11-25)
You asked for the rules and a "not allowed" list on the website. The full rulebook is now on the Rules page, on the sign-up page (players must tick "I agree" before an account is made) and in `docs/RULES.md`, all written from one file. Most of it was already decided; these lines are new, my call:
- no sharing anyone's personal details, no sexual harassment, no advertising other servers or things for sale;
- no pretending to be staff or one of the tower's NPCs; no names of real, well-known people;
- no getting into other people's accounts and no attacking the server;
- no killing your own characters or a friend's to farm bounties, rewards or leaderboard places.
The sign-up page now refuses rude names, names from other games, staff titles (GM, Admin...) and the names of our own NPCs and monsters. Names it can't judge (a famous person, a clever insult) stay a gamemaster's job.
- **Recommendation:** keep them all.
- Assumed until you answer: yes.
- Jay's answer:
- **Jay's answer (2026-11-27):** "basic website/tibia rules." The rules already match the usual Tibia rules (no harassment, no pretending to be staff, no hacking, no cheating the rewards). Kept short like that.

### Q55. Drop Hardcore mode? (2026-11-25)
Three difficulty modes split a small population three ways, and Hardcore is the one nobody will talk about: Normal is the game, Death Game is the headline.
- **Recommendation:** two modes, Normal and Death Game. A Death Game character who steps down becomes Normal.
- Other option: keep all three.
- Assumed until you answer: all three stay.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes" Two modes: Normal and Death Game. Roadmap QA11.

### Q59. Switch off big-group events until there are players for them (2026-11-25)
Spire Siege, the arena events and Spire Pressure need dozens of players online. With a handful of testers an event that starts and gets nobody looks worse than no event.
- **Recommendation:** each event starts only when enough people are online (Claude's numbers: arena 8, siege 20). Below that it doesn't announce at all. Nothing is deleted.
- Assumed until you answer: yes.
- Jay's answer:
- **Jay's answer (2026-11-27):** "no, certain events should be dependent on player count, other events should happen regardless. that way the server is always feeling active and busy." So only the big-crowd events (Spire Siege, the arena events, Spire Pressure) wait for enough players; everything else (world events, weekend bonuses, rare roaming monsters, Beacons, the notice board news) always runs. Roadmap QA18 checks the game does exactly that.

### Q60. The case against the cavebot on Floor 1 (2026-11-25; you asked for the reasons behind Grok's R5)
The calm hunting grounds you asked for each feed one or two players. With a built-in cavebot and three windows per computer, a few players can hold every spawn on Floor 1 around the clock, and at a season launch everyone needs those spawns the same evening. New players would find every ground taken by characters nobody is playing. That is the strongest version of Grok's argument, and it only bites where grounds are small and everyone is the same level: Floor 1 at launch.
- **Recommendation:** keep the cavebot as you designed it, but it does not work on Floor 1 for the first two weeks of a season, and never in the four starter grounds. Decide again once roadmap N2 has measured how many players Floor 1 really feeds.
- Other options: as designed everywhere; or off on Floor 1 for good.
- Assumed until you answer: as designed (your decision); nothing changes.
- Jay's answer:
- **Claude's call (2026-11-27)** (Jay: "this is primarily game logic. you decide"): the cavebot doesn't work on Floor 1 for the first two weeks of a season **Changed by Jay (2026-11-27): "cavebot needs to but turned on after the end of the first week. two weeks is two long." So: first 7 days only.**, and never in the four starter grounds. Roadmap QA16.

### Q61. The new roadmap order (2026-11-25)
ROADMAP.md is now one list: first-hour fixes, finish the last third of Floor 1, then a real party clears Floor 1 (you, with Grok's characters or friends), then make Floor 1 big enough for a launch evening, Floor 2's own map, Hearthgate polish, an art count, website accounts, friends test. **Nothing new gets built until the party run passes.** If you bring a new idea before then, I'll write it under "Later" and tell you so, unless you say it jumps the queue.
- Assumed until you answer: yes.
- Jay's answer:
- **Settled by Jay's Q99 answer (2026-11-27):** "yes lift the rule from the 25th". The roadmap order stays; the "nothing new" rule is lifted.

### Q53. How many game windows can one person run at once? (2026-11-25)
You said multi-clienting is welcome (extra characters, trainers, playing two at once). Today's rule is 2 game windows per computer. With the built-in cavebot, a much higher limit lets one person run a small bot army that floods the market with gold and items.
- **Recommendation:** raise it to **3 per computer**: enough for a main, a helper and a trainer, still not a bot farm. The website count shows real people separately, so nobody is fooled by the numbers.
- Other options: keep 2; or no limit.
- Assumed until you answer: 3.
- Jay's answer:
- **Claude's call (2026-11-27)** (Jay: "this is primarily game logic. you decide"): 3 game windows per computer. Roadmap QA16.

### Q52. The Arrival Yard levels you too fast (2026-11-25)
Grok: three rats in the pen took a fresh character from level 1 to 4 (Pen Rats give 135 experience at the early 10x rate, plus Pell's 300), so "levels feel meaningless" and a level 3 tip fired in the yard (the tip is fixed).
- **Recommendation:** lower the yard's rewards so a new character leaves the yard at level 2-3 and reaches level 4 (first heal) in the first hunting ground. Floor 1's overall length stays the same.
- Other option: keep it; fast early levels feel good.
- Built 2026-11-25 as recommended: a new character now leaves the yard at level 2 and the Proving at level 3 (checked in the client). Say if you want the old fast start back.
- Jay's answer:
- **Jay's answer (2026-11-27):** "good."

### Q51. The bot panel on a new player's screen (2026-11-24)
Grok (and the playtest task) asked to hide the vBot panel for new players; it looks unfinished. But the design builds bot helpers into our client on purpose (DESIGN.md 11: cavebot at 45% experience), so I left it.
- **Recommendation:** keep it, but start it collapsed for new characters, and later replace it with our own simpler cavebot window. Not urgent.
- Other option: hide it completely until our own cavebot window exists.
- Built 2026-11-25 (the recommendation): the bot panel starts folded once per install; players can unfold it.
- **Jay's answer (2026-11-27):** "ok"

### Q48. The Gate Hound now comes back after it dies (2026-11-24)
It used to appear only until the first party killed it, then never again. But the Floor 1 checklist (the gear system you approved) asks every climber to defeat it, and it pays 3 cut Hearth Shards to everyone who helped, so after launch day nobody else could finish that step.
- **Recommendation (built):** it returns 30 minutes after each kill, like the Axe-Lord. The first kill still opens the labyrinth for everyone, once, with the server-wide announcement.
- Other option: keep it one-time and move the "3 cut shards" step to something repeatable.
- Assumed until you answer: it comes back.
- Jay's answer:
- **Jay's answer (2026-11-27):** "ok"

### Q43. The new spells: Elemental Clash, and spells that move monsters (2026-11-17)
Every class now has 28 to 31 of its own spells (was 17 to 19), with new kinds: chains, knock-backs and pulls, roots,
burning ground, meteors that are marked on the ground a second before they land, and a 15-second "form" at level 230.
Two things to judge while playing:
1. **Elemental Clash**: hitting a monster with two different elements in a row (say fire, then lightning) does 25% more
   and the monster shouts the clash's name ("Flashfire!"). Recommendation: keep; it makes mixed groups stronger.
2. **Pushing and pulling monsters** (Shield Bash, Iron Reach, Repulse, Gravity Well, Recoil Shot...). Bosses can't be
   moved. Recommendation: keep; if it makes hunting too easy, the first fix is longer cooldowns.
- Assumed until you answer: keep both.
- Jay's answer:
- **Jay's answer (2026-11-27):** "i dont know if pulling monster will go over well. but we can try it in game to test and see." Kept; it goes on the playtest list. If pulls feel bad, they come out.

### Q42. Reed Snapper: a snapping turtle, not a turtle-crab? (2026-11-15)
You said the Reed Snapper "looks like a mix between a crab and a turtle". The original request asked for a "turtle-crab", which is why it had crab pincers. I rebuilt it as one animal: a spiked snapping turtle with a reed-covered shell and a hooked beak, no pincers. It keeps a low, wide, sideways scuttle as its only crab trait.
- **Recommendation:** keep it as a snapping turtle. If you want a crab instead, I would make it a full crab with a mossy shell rather than mixing the two again.
- Assumed until you answer: snapping turtle.

*Q13–Q25 come from the full review (`REVIEW.md` section B). Section numbers point into that file.*
- **Claude's call (2026-11-27)** (Jay: "sounds like a game logic question"): keep it a snapping turtle.

### Q42b. Which Floor 1 ground is for which class, and party size 8 (2026-11-16)
From the new spawn rules (`DESIGN.md` 9.4). My picks: the Ratwarren, Toad Pond and Sproutling Glade are the all-class training grounds; Boar Meadow suits the Vanguard, Reedmarsh the Ranger, Waspgrass Fields the Arcanist, Thornsnap Hollow the Mystic; Burrow Hills, Wolf Copse and Shard Fields are mixed; the party caves, the bandit Vault and the lower Quarry are for groups of 3 to 4; the Old Watchtower's inner room and cave is the one ground for 4 to 8. I also raised the party size from 6 to 8 so those 8 can share experience. Recommendation: go with these; tell me any you want swapped.
- **Claude's call (2026-11-27)** (Jay: "sounds like a game logic question"): keep the class grounds and party size 8.

### Q41. The starter grounds keep most of their monsters on the level below (2026-11-14)
To meet the calm rules (at most 3 monsters able to reach you near the gate, 4 further in), the open-air part of Toad Pond, Sproutling Glade and Waspgrass Fields now holds about 12 monsters each, spread out with quiet stretches between. The other ~36 of each ground are in the cave (or on the hill) below, where they come in pairs and threes. The Ratwarren already works this way. Recommendation: keep it. The surface is the gentle, safe part for new players, and you choose to go down when you want more. If the surface feels too empty when you try it, I can add a few more singles there.
- **Claude's call (2026-11-27)** (game logic): keep.

### Q33. Do the walled hunting grounds look the way you want? (2026-11-13)
Every ground is now a walled place with ring trails (see the playtest list in WEEKLY_REPORT.md). Up close they read like a wood or a rocky field; from far away they look a little like a hedge maze, because the loops are regular.
- Recommendation: keep the skeleton (it is what makes botting and sharing work) and let the end-of-project Cowork polish break up the outlines by hand.
- Jay's answer:
- **Closed (2026-11-27)** (Jay: "i dont see how the rest is a question"): kept as built.

### Q34. Taskmaster names, and how the coins change (2026-11-13)
Floors 2-10 needed taskmaster names: Doral, Ilsa, Varn, Kesh, Brenna, Otho, Sigra, Marlo, Quillan (Floor 2 to 10). Using a coin stack changes every full 100 up and leaves the rest; using a crystal coin breaks it into 100 platinum. A small platinum stack no longer breaks into gold (shops give change anyway).
- Recommendation: keep both as built. Rename any taskmaster you like; it is a one-line change.
- Jay's answer:
- **Jay's answer (2026-11-27):** "you create taskmaster names." Kept: Doral, Ilsa, Varn, Kesh, Brenna, Otho, Sigra, Marlo, Quillan.

### Q35. How many hunting tasks at once? (2026-11-13)
The new task window lists every monster on the floor (25 on Floor 1, 8 on the others), but you can hold one task at a time, and each task comes back 20 hours after you finish it.
- Recommendation: keep one at a time for now; if it feels slow in playtests, allow three.
- Jay's answer:
- **Closed (2026-11-27):** one task at a time, revisit after playtests.

### Q36. Spell overhaul: balance to check in playtests (2026-11-13)
All four vocations have a new spell list (docs/design/spells.md). Things to judge while playing:
1. Vanguard has no area spell until level 33 (Whirlwind, weak on purpose, like Tibia's knight). Recommendation: keep; if levelling feels too slow, move Whirlwind to 25 before raising its damage.
2. The Ranger's Scatter Shot is the strongest early area spell (the Ranger is meant to be the easiest class to level alone). Recommendation: keep.
3. Making runes now uses up a blank rune (10 gold), as the economy model always assumed. Recommendation: keep.
4. The runes themselves still carry the engine's item names (for example "great fireball rune"). Recommendation: rename them to Spirebound names in a later task.
- Jay's answer:
- **Closed (2026-11-27):** kept as built. Point 4 changed by Jay's Q85 answer: runes keep their Tibia names.

### Q14. Death Game: what does stepping down cost, and what happens on a lag/crash death? [2.7, 3.4]
Today a Death Game character earns +50% XP and can step down to Normal any time, keeping every level, so it's the *safest* way to level.
- **Recommendation:** stepping down removes the extra XP the bonus gave (you keep what a Normal character would have earned). Deaths caused by a server crash or server lag are restored by a GM; your own internet dropping is not ("the tower is cruel"), and that rule is written on the website.
- Jay's answer:
- **Jay's answer (2026-11-27):** "yes" Roadmap QA12.

### Q15. Pay-to-win line: can shop items be traded for gold? [6.3]
If shop items can be sold to players for gold, then money → gold → gear is two steps away, so "never pay-to-win" isn't quite true.
- **Recommendation:** (b) shop items stay tradeable (lets non-payers earn cosmetics), but each floor's best gear is bound to the character that earned it. Shop items can never be bet (already true).
- Jay's answer:
- **Jay's answer (2026-11-27):** "no, you can trade the best gear. that makes an economy and market." Nothing is bound to a character. Shop items still can never be bet.

### Q16. Bot rules in detail [3.8]
- **Recommendation:** auto sword-skill rotation is **not** allowed (remove the attack helper from the client; combos should be skill). Auto-target + auto-heal while standing still counts as botting after 10 minutes without manual movement. A character following a botting one gets the same 45% XP.
- Jay's answer:
- **Claude's call (2026-11-27)** (Jay: "this is primarily game logic. you decide"): cavebot and auto-target stay built in (your Q4 answer). Auto sword-skill rotation is not allowed, and a character following a botting one gets the same experience cut. Roadmap QA16.

### Q19. Boss warning time [3.9]
Big hits land 0.6 s after the warning; players far from the server have about a third of a second.
- **Recommendation:** 1.0 s for hits that can kill, 0.6 s for the rest. Decide after one boss fight.
- *Built 2026-11-13 (R9) as recommended: marked hits of 250 or more get 1.0 s.*
- Jay's answer:
- **Claude's call (2026-11-27)** (game logic): keep 1 second of warning for boss hits that can kill, 0.6 for the rest.

### Q29. Is the junk buyer too generous? (2026-11-12)
Trader Osric buys nearly every monster drop at close to the standard Tibia NPC prices. Materials sell to him for 8–25 gold each, still well under what they're worth to crafters, so trading between players stays worthwhile.
- **Recommendation:** keep these prices for the friends test, then adjust from what testers earn per hour (ECONOMY.md shows the model).
- Jay's answer:
- **Claude's call (2026-11-27)** (game logic): keep the prices for the friends test, adjust from what testers earn.

### Q11. Should the cavebot XP cut linger 10 minutes after switching it off?
Without it, someone can bot the boring parts, switch it off just before a boss or rare monster for full XP, then switch it back on.
- **Recommendation:** keep the 10 minutes. If you'd rather have full XP the moment it's off, write "no linger".
- Jay's answer:
- **Claude's call (2026-11-27)** (game logic): keep the 10 minutes, so nobody bots the boring part and switches it off for the boss.

### Q99. Adventure and "someone has something I don't": build it now, before the full-party run? (2026-11-27)
You asked whether Floor 1 keeps a player hooked the whole way and has enough FOMO. My audit: the first 30 minutes and levels 10 to 20 are good; levels 20 to 28 go flat (mostly "kill 30 or 40" in the money grounds, no new secret beast, the weapon already earned); and almost nothing on the floor is scarce or visible. Nine of the 13 secrets pay only coins, a rare weapon drop looks like the ordinary one and nobody is told, trophies can't be seen by other players, and every player of a class ends up with the same two addons. The fixes are roadmap Step 4b (AD1 to AD7).
The roadmap's one rule (your "Yes, rewrite it", 2026-11-25) says nothing new is built until a real party clears Floor 1. Step 4b is mostly new rewards and announcements on things that already exist, but AD4 (rare roaming monsters) and AD5 (treasure maps, two new hidden places) are new content.
- **Recommendation:** yes, lift the rule for Step 4b only. Do AD1, AD2, AD3 and AD6 first (existing systems, no new art), then AD4 and AD5.
- **Second choice inside it (AD3):** a few prizes each season that only the first finders can ever have (as Twin Fang already works: first 3). My recommendation: looks and titles only, never power, so late joiners are not weaker, only less decorated.
- Jay's answer (2026-11-27): "yes lift the rule from the 25th. most things have been fleshes out. i havent run the play test yet but i dont feel like the servers quite ready. it needs a few more passes of detail work, like were doing now." And on secrets: "i feel like 1-3 secrets per floor should give gear, the rest can give special cosmetics or titles. players wont know what gives what so it will be up to them to decide if the secrets worth keeping, or rolling the dice to get an exclusive item. thoughts on this? im open to feedback"
- **Built on your answer; my calls, veto any (design: `docs/superpowers/specs/2026-11-27-adventure-layer-design.md`):**
  - Secret gear is a ring, an amulet or boots, never a weapon or armour, so it never beats the quest weapon path. Floor 1's three: Millrace Boots, Shrinekeeper's Pendant, Warden's Signet.
  - Secret gear can't be traded: wearing it proves you found the place.
  - Vesper never says what a secret pays, so keeping or selling stays a gamble.
  - First-finder prizes each season are looks and titles only.
  - **Your clarification (2026-11-27):** "i do not want the location of the secret announced. the only hints i want for the secrets need to be coded in thick riddles. it should be incredibly difficult to find a secret through the hints alone ... (always) a medium gold reward. 1-3 exclusive items total that can only be obtained through secrets per floor. the rest of the rewards can be titles, cosmetics, pets, or auras." Done that way. Two readings of mine to check: when a secret is sold, Vesper's list now shows its riddle instead of directions (before, a sold secret came with directions); and "medium gold" is 1,000 on Floor 1, once per account.
  - The four rare roaming monsters: Goldback Toad, Frenzied Boar, Pale Stag, the Paymaster.

### Q97. Hearthgate's new layout: build it as planned? (2026-11-26)
You asked for a full redesign of the town unless I'd score it a solid A. I score it a B: tidy, but shops are 29 to 50 steps from where you appear (the Guild Hall 80), the middle is a building rather than a place to gather, and there are no districts. The plan (`docs/design/hearthgate_v4_plan.md`, picture `docs/HEARTHGATE_V4_PLAN.png`): the same size and gates, an eight-sided wall, a great round plaza in the middle where you appear on the Hearthstone in the open air (the Town of Beginnings nod), the Hearth as the great hall on its north side, every shop facing the plaza, the halls together in the north-east, Spire Manor in walled grounds in the south-east, and three neighbourhoods with different kinds of home. About a day of work.
- **Recommendation:** build it, after the Underkeep rebuild has finished with the map.
- Assumed until you answer: build it as planned.
- Jay's answer: (2026-11-26) build it; hand the building to an Opus session.
- **Built 2026-11-27.** Shops are now 19 to 25 steps from the Hearthstone (were 29 to 50) and the Crown Quarter 31 to 44 (was up to 80). Walked in the client on the live server. See FLOOR1.md, "Hearthgate v4".

### Q83. Floor 1's length now that the engine's own bonuses are counted (2026-11-26, Floor 1 review A3-1)
The engine quietly adds 1.5x experience below level 50 and another 1.5x for fresh stamina, on top of our stages. Measured, a kill gives 22.5x at levels 1-8, 9x at 9-20 and 6.75x at 21-50. So Floor 1 is shorter than the 11-15 hours you chose in Q30.
- **Recommendation:** keep the 11-15 hours: lower our stages so the totals match (I re-measure first; roadmap RV2).
- Assumed until you answer: no change.
- Jay's answer (2026-11-27): "Yes, 11-15 hours". Done the same night: the engine's hidden 1.5x below level 50 is taken back out on every kill; Tibia's rested bonus (1.5x for the first 3 hours of a day) stays. By the model a rested player reaches level 35 in about 6 hours of pure hunting and a tired one in about 9.4; real play is about 40% slower, so most players land in 11-15 hours. RV2 measures it in the game.

### Q89. The Underkeep: make it a real dungeon? (2026-11-26, Floor 1 review A2-1 and map review M2)
The Underkeep under the city is six big bare halls; Wing 1 holds about 18 monsters in one 70 by 50 room. It reads as a warehouse, not a secret dungeon.
- **Recommendation:** rebuild Wing 1 first as a real dungeon: corridors, guard rooms, cells, a collapsed and a flooded part, a loop and a dead end with a reward, about 50 monsters of three kinds, one mini-boss and the promised secret. The other wings follow with their floors. It is several days of work, so it waits for your yes (roadmap MR2).
- Jay's answer (2026-11-26): "yes. being honest i dont know how many people im going to get to help me play test. i may end up just being my self or maybe myself and one other person." Being built (MR2). For all planning: Floor 1 must be testable alone or as a pair.

### Q94. The empty land on Floor 1 (2026-11-26, map review M11)
About a third of the 400 by 400 floor is open lawn with nothing to find (south-east, south-west, far west, north-west).
- **Recommendation:** use it for the launch-size grounds of Step 4 (levels 17-30, helps launch-day crowding), and meanwhile scatter a few small landmarks (a shrine, a camp, a wreck) so wandering is rewarded.
- Jay's answer (2026-11-26): "i would lean towards fill in the empty land with small game monsters to help it feel less empty. i had an idea to incorporate 'teleport crystals' to help players save time, to create a unique system, and to provide another area to burn player income. the teleport crystal can be set to instantly teleport you to town, or it can open a menu and teleport you to a training zone on that floor specifically. teleport crystals should come in 10 different colors for each floor and labeled accordingly." So: small harmless creatures over the empty lawns (roadmap MR6), and the crystals (roadmap TC1, DESIGN.md 3.7; the choices left to me are Q95).

### Q78. How many players should it take to beat the Axe-Lord? (2026-11-26, party playtest)
A level-30 party of three in upgraded Floor 1 gear killed the Gate Hound in a minute without a death, then wiped twice on the Axe-Lord: the best try did 19% of his health in 45 seconds. As he is now (12,000 health, hits up to 260 plus a 300 line attack), beating him needs about 8-10 level-30 players, or 5 well-geared level-34s. The room holds 20.
- **Recommendation:** make him a party boss for 4-6 players around level 30-35 (lower his health and his biggest hits, keep his phases), so the first floor clear at launch is something a guild party can do on the first evening, and say "bring 4 or more" in the Journal. Keep him a raid only if you want Floor 1's first clear to need a whole guild.
- Assumed until you answer: a party boss for 4-6 (tuning waits for your answer; task PT5).
- Jay's answer (2026-11-27, asked again because you may test alone or as a pair): "Keep him a raid". So the Axe-Lord stays a fight for a large group (about 8-10 level-30s). RV1 re-measures him with the weapon bonuses working and keeps him at raid size; a solo or pair playtest stops at the Gate Hound or brings Pilot test characters.

### Q67b. Approve the Gate Hound's own corpse? (2026-11-26, art; renumbered from Q67 on 2026-12-06, the number was used twice)
You asked for it: Tibia's dead hellhound has three heads but is red, yellow and green, and our hound is slate-blue. Drawn the way Tibia does animal corpses: slumped with its three heads flopped on the ground, gashes and a blood pool, then rotting with the ribs showing, then its three-skulled skeleton. Sheet: `ART_FOR_JAY/gate_hound_corpse.png`.
- **Recommendation:** approve. Until then it keeps the Tibia hellhound corpse.
- Jay's answer (2026-11-26): "Approve it". Installed as N7b.

### Q66. Approve our own corpses for the golem, the Underkeeper and the Vault Wraith? (2026-11-26, art)
Every monster now leaves a body that matches it, using Tibia's own corpses wherever one fits (as you said). Only three of our monsters have nothing in Tibia that works, so I drew theirs the way Tibia draws corpses, from what I learned looking at Tibia's own: the Ruin Sentinel / Granite Warden breaks into its own stone chunks (like a Tibia stone golem), the Underkeeper collapses into a heap of bones, chain and lantern, and the Vault Wraith leaves its robe crumpled beside its strongbox. Each has three steps (fresh, older, last remains). Sheet: `ART_FOR_JAY/corpses_sheet.png` (plain grey).
- **Recommendation:** approve all three. Until you do, they keep the closest Tibia corpse (stone golem, skeleton, wraith).
- Jay's answer (2026-11-26): "Approve all three". Installing them is roadmap N7.

### Q64. The guild official's new look has a beard; the NPC is "Guildwarden Sela" (2026-11-25, art)
You approved the redrawn Guild Warden (navy robe, banner staff, short beard). In the game that job belongs to Guildwarden Sela, who wore a woman's outfit until now.
- **Recommendation (assumed):** Sela wears the approved look now, so no borrowed Tibia look is left on her. If you'd rather keep Sela as a woman, say so and I'll make a beardless version (one short art job); or rename the NPC to fit the art.
- Jay's answer (2026-11-25): "I honestly don't care on the guildmaster". Sela keeps the approved look.

### Q45. A spear for Rangers' barracks weapon? (2026-11-23)
Captain Dorrow's level 10 weapon comes in bow or crossbow for Rangers, not spear: in this engine thrown spears are used up or drop on the target, so a tiered spear would be lost on the first throw. **My recommendation: keep bow and crossbow.** If you want spears, I can make a non-thrown spear later.
Jay's answer:
- **Closed 2026-11-27:** replaced by Q88 and Q105 (the Ranger gets a non-thrown spear).

### Q44. Answered 2026-11-17: spells in PvP
Jay chose the proven Tibia core for controlling players plus his counter system as terrain (vine walls that fire
burns, a barrier rune, party haste, wall-breaking arrows), with full-chaos "Wild PvP" as a weekly arena event first.
Written into `DESIGN.md` 6.7 and built the same day. Also assumed (Claude's recommendations, Jay picked "yes, build
it"): Undying Oath works against players, Lifeseed only against monsters, the barrier rune is the Arcanist's only.

### Q17. Fortune Hall: keep, cap or drop? [6.5]
Gold has a real-money price once shop items can be sold for gold, which makes a gold casino risky with payment companies.
- **Recommendation:** keep it, but with a low cap (10,000 gold per bet), hosts set their own limit, and the 5% truly destroyed. Revisit with a professional before the shop takes money.
- Jay's answer:
- **Closed 2026-11-27:** replaced by Q56 (Fortune Hall).

### Q18. Twin Fang: real power or style? [2.5]
As built, it's +50% damage on every melee hit for three players: the strongest build in the game.
- **Recommendation:** style with a small edge: off-hand hit at 20–25%, one-handed swords only, trial solo. Keep it rare and flashy.
- *Built 2026-11-13 (R21) as recommended: 22%.*
- Jay's answer:
- **Closed 2026-11-27:** replaced by Q56 (Twin Fang); built at 22%.

### Q26. Spire Manor: price, and can the owner sell it on? (2026-11-11)
You said it should be "pay to obtain only". I built it as a shop-only house: !buyhouse refuses it, and the shop hands it over. It is cosmetic only, with no stat bonuses, and there is one per server. It is free of rent, and it is released when its owner leaves it or the season ends.
- **Recommendation:** a placeholder price of 5,000 Spire Coins, set properly with the other shop prices (7.3). The owner **can't** sell or trade it to another player (that keeps "pay to obtain only" true). Add a second manor on a later floor if there is demand.
- Jay's answer:
- **Closed 2026-11-27:** replaced by Q95b and Q96 (Spire Manor contents and how it is sold).

### Q1. GitHub: Claude can't push to the repo from this session (needs you, 2 minutes)
Claude can commit on your PC's copy but GitHub refuses the upload: the repo isn't in this session's allowed GitHub repos, and your PC's copy has no saved GitHub login for Claude to use. Work is safe on your PC, but not backed up to GitHub until this is fixed.
- **Recommendation:** in the Claude app, add `Ingy372/spirebound-repo` to the GitHub repositories Claude can access. Until then, push from your PC whenever you like (GitHub Desktop: open the repo → "Push origin").
- Jay's answer:
- **Closed 2026-11-27:** pushing to GitHub works now (every session pushes to `Ingy372/spirebound-repo`).

### Q5. Your new brief changes several decisions from the October design pack (FYI)
The new brief wins, and DESIGN.md follows it: Canary instead of TFS, 4 vocations instead of 5 paths, 10 launch floors instead of 5, Tibia gold instead of "col", standard Tibia death penalty on Normal, a donation shop that includes convenience items, dual wielding, fishing, difficulty modes. The old TFS server setup moves to a `legacy/` folder (task 1.2); the reusable tools and many design details (Floor 1 layout, bosses, PvP zones, Underkeep) are kept.
- **Recommendation:** nothing to do. Tell Claude if you want anything from the old pack back.
- Jay's answer:
- **Closed 2026-11-27:** FYI only, nothing to answer.

### Q6. How rare is Twin Fang (dual wielding)?
- **Recommendation:** only the first **3** Vanguards per season who finish the hidden Floor 8 trial. Tell Claude a different number (1 is the most "SAO", but very harsh).
- Jay's answer:
- **Closed 2026-11-27:** replaced by Q56 (Twin Fang).

### Q50. A first fight as your new class within minutes (2026-11-24)
Grok spent an hour without one kill as a Mystic: after the Registrar there is no next step, just "go hunt".
- **Recommendation (assumed, roadmap G2):** the Registrar's last line starts a tiny "First hunt" quest: kill 5 monsters at the Ratwarren (next to the west gate) with your new spells, report to Captain Dorrow for a small reward. The temple sign points the way.
- Other option: a practice dummy or a small pen right outside the temple, before any walking.
- **Jay's answer (2026-11-24):** "a small one person boss fight. you decide how should all go." Also yes to continuing the tutorial after picking a class (G2).

### Q49. The first levels come very fast (2026-11-24)
Grok reached level 5 in the rat pen in about 12 minutes and felt the levels meant little. The experience rate (25x below level 51) is your setting from the design, so I have not touched it.
- **Recommendation:** keep it for now and judge it in your next playtest; if it feels too fast, lower only the Arrival Yard's rats.
- **Jay's answer (2026-11-24):** "i honestly am not sure on the xp rate." Kept as it is; Claude's recommendation stands: judge it in the next playtest (Jay's or Grok's rerun) and lower only the Arrival Yard if it still feels too fast.

### Spawn rules: habits, ground types, the floor recipe (2026-11-16)
Jay: "yep i like the idea so far." Group size: "that is good but we should also create an occasional hunting ground that can support 4-8 players." One high-level player soloing a group ground: "yes". Written into `DESIGN.md` 9.4 and `FLOOR1_HUNTING_PLAN.md` Part 10. This also settles Q41: how many monsters stand on a starter ground's surface now follows from each monster's habit.

### Q40. Should Field Rats be able to hurt a brand-new vanguard? (2026-11-14)
The test autopilot played the Ratwarren with a fresh level 2 vanguard (sword and the starting wooden shield). Four rats stood next to it for half a minute and it never lost a single hit point: the shield blocked every bite. Rangers, arcanists and mystics have no shield and will take some damage. Recommendation: keep it. It's the very first ground, and in the original game rats barely scratch a knight too. The danger starts at Toad Pond. If you'd like rats to bite a little, I'd raise their bite slightly rather than add more rats.
- Jay's answer (2026-11-14): "q40 is a game logic question. you would know better on that one than me." Decided: keep it. Rats stay harmless to a shielded vanguard; the other classes still take bites, and real danger starts at Toad Pond and Burrow Hills.

### Q37. Cavebot on the new solo cave and hill levels? (2026-11-14, from FLOOR1_HUNTING_PLAN.md)
You said yes to "no cavebot in caves" (Q32) when every cave was a party cave. The new plan gives most grounds extra levels meant for solo hunting (tunnels, hilltops), with the party cave as the deepest level.
- **Recommendation:** allow the cavebot (with its usual penalty) on every solo level; keep refusing it in the party caves only.
- Jay's answer (2026-11-14): "ill go with your recommendations on the question."

### Q38. Which hunting areas felt fine? (2026-11-14)
You wrote "certain areas are fine but the whole spawn shouldn't be a massive swarm."
- **Recommendation (assumed):** the party caves and the Old Watchtower's inner room stay packed; each route may end in one marked dead-end "nest" of 4 or 5; everything else calms down. Tell me if a particular ground already felt right and I will keep its feel.
- Jay's answer (2026-11-14): "ill go with your recommendations on the question."

### Q39. Try two pilot grounds before the rest are rebuilt? (2026-11-14)
The Ratwarren (a yard above, a warren below) and Burrow Hills (hills, a plateau, tunnels, a party cave) get rebuilt first.
- **Recommendation:** yes, play those two and write notes in PLAYTEST.md. The builder carries on with the other ten meanwhile and applies your notes as they arrive.
- Jay's answer (2026-11-14): "ill go with your recommendations on the question."

### Q30. Slow the early levels so Floor 1 lasts? (2026-11-12, from FLOOR1_WILDS_PLAN.md)
With experience at 25 times normal, a new character passes level 35 (the end of Floor 1) after about 1 hour 15 minutes. Twelve hunting grounds go by in minutes each.
- **Recommendation:** levels 1 to 8 at 10 times, 9 to 20 at 4 times, 21 to 50 at 3 times. Floor 1 then takes about 11 to 15 hours by hand, about a day and a half on the cavebot. Later stages get the same check when Floor 2 is planned.
- Jay's answer (2026-11-12): "yes slow it down to what you recommend. it should last about 11-15 hours. this will give a great sense of FOMO on launch day and on season resets."

### Q31. Crowd system: more monsters when a hunting ground is over-full? (2026-11-12)
Each ground counts the players inside it. Past 5 players, extra monster groups switch on at set spots; past 8, all of them; they switch off five minutes after the crowd leaves. Starter grounds can reach four times their normal size (for launch day); harder grounds only one and a half times, so good spots stay worth competing for.
- **Recommendation:** build it as described in FLOOR1_WILDS_PLAN.md Part 7.
- Jay's answer (2026-11-12): "yes"

### Q32. No cavebot inside the new caves? (2026-11-12)
Six hunting grounds get a cave underneath with bigger groups, meant for a party of two to four at the keyboard. The loops above are for solo players and bots.
- **Recommendation:** refuse the cavebot in caves, the same way boss rooms do.
- Jay's answer (2026-11-12): "yes go with what you recommend."

### Q10. Cavebot numbers
- Jay's answer (2026-11-08): **XP 45% while botting** ("you want the players to have a reason to bot occasionally"); **no icon or indicator**; blocked from secrets/chests/boss rooms: yes; auto-targeting alone free: yes; third-party bots banned: yes. Loot stays 50% (my call). Linger: see Q11.

### Spells and ammo (Jay, 2026-11-08)
- Spells unlock automatically at their level, no gold. Players can't conjure ammo; ammo and healing supplies are the gold burn. DESIGN.md §5.3b updated (3 Ranger conjure spells replaced).

### Q3. Seasons or 100 permanent floors? (FYI, no action needed)
- **Recommendation: keep seasons** (about 5 months each, 10 floors at launch growing to ~25). Seasonal resets give every season a fresh "launch week", and resets close the level gap that lets top guilds farm new players. 100 permanent floors would need far more content and the world-first race would happen only once. Full reasoning in DESIGN.md §4.
- Jay's answer (2026-11-08): **"Seasons are a go then."**

### Q4. Cyntara's bot rules are stricter on paper than you may remember (FYI)
Cyntara's written rules ban macros and outside programs. In practice its own client has helpers built in (walker, looter, experimental vBot support), and the game quietly withholds some rewards from players who used the auto-walker recently.
- **Recommendation:** allow only helpers built into our client: auto-heal, auto-eat, ring/amulet refill, loot helper. Ban cavebots/walkers, auto-targeting, auto skill rotations, auto-fishing, and all outside programs. Details in DESIGN.md §12.
- Jay's answer (2026-11-08): **cavebot and auto-targeting will be built into the client; with the cavebot on, XP is cut a lot so manual play is much better; botters risk being PKed.** DESIGN.md §12 rewritten to match (see Q10 for my numbers).

