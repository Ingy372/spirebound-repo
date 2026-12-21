# The Armoury: weapons and gear for every taste (design draft, 2026-12-09)

Status: **approved by Jay, 2026-12-11: "lets go with B. 1. yes. they can be stronger 2. yes"** (approach B; rare found weapons may beat the quest weapon; two-handed weapons for Vanguards). Nothing here is built yet (roadmap AR1 to AR5). Lines marked **(Claude's call)** are mine and Jay can veto them.

Jay, 2026-12-09, on seeing the list of weapons in the game: "nooo thats not enough. thats kinda sad. there should be weapon options that cater to everything tibia natively offers. for vanguards they should have a few swords, axes, or clubs to choose from as well as the quest weapon. otherwise there is little economy outside of npc trade. armor should be the same way. examine how other servers and tibia deal with weapon progression and then mix it with our weapon system that we have in place. we also need to plan the gear players can get."

This adds to the gear design Jay approved on 2026-11-23 (`2026-11-23-gear-progression-design.md`) and to weapon qualities (`2026-12-06-weapon-qualities-design.md`). It changes one rule of theirs (section 4.1) and keeps the rest.

## 1. What is wrong today

- Each class has one growable weapon per floor (the quest weapon, in two or three shapes) and one rare named weapon. That is 12 weapons on Floor 1 and 10 on Floor 2.
- Ordinary Tibia weapons exist only in the smith's shop (a sword, a longsword, an axe, a mace, a bow, a crossbow, a spear, one wand, one rod) and none of them can be tiered, has a quality or gains familiarity. A rule in the game even says a Poor quest weapon beats any ordinary weapon. So from level 10 nothing a monster or a shop offers is worth holding.
- Result: no weapon is ever found, compared, sold or hunted for. The only trade goods are shards. Armour is a little better (ordinary pieces do drop) but it cannot be improved and nothing is rare.

The one test from the 2026-11-23 design still stands: at any level a player can say what their next upgrade is and where to get it. This design must add choice and trade without making the path murky.

## 2. How others do it

**Tibia itself.**
- Three melee kinds (sword, axe, club), each its own skill, each with one-handed weapons (used with a shield) and heavier two-handed ones (more attack, no shield). Dozens of weapons per kind, ordered by attack and by a level needed to wield them.
- Where they come from is the progression: the cheapest from shops, the middle from the monsters you hunt at that level, the best from bosses, quests and rare drops. Good weapons are sold player to player; shops pay little.
- Wands and rods come as a ladder by level, each with its own element (level 6, 13, 19, 22, 26, 33 and up).
- Bows and crossbows are few at low levels; the choice there is the ammunition (plain, poison, burst, sniper, elemental arrows; bolts) and thrown weapons (spears, hunting and royal spears, throwing stars).
- Armour by weight: plate for knights, lighter scale and leather for paladins, robes and hats for mages, spellbooks in the shield hand for mages. Rings and amulets with charges or timers (life ring, sword ring, stone skin amulet) are bought and used up, which keeps gold moving.
- Later layers: elemental enchanting of a weapon, imbuements (timed bonuses such as life leech and critical hit, paid for with monster materials), and the forge (two identical items fused into a higher tier, with a chance to destroy the item).

**Custom servers.**
- Rarity with random bonuses: a dropped item rolls a colour (uncommon to legendary) and one or more random lines (extra damage, speed, leech). Exciting drops, but the best item is a lottery and the path gets murky.
- Plus-one to plus-nine upgrading with stones, often with a chance to fail or break the item. A strong gold sink; hated when a week's work breaks.
- Tokens that combine, three into the next tier (the system Jay liked, and the base of ours).
- A quest weapon that grows with use (Cyntara; also in ours).

**What ours already has:** tiers 0 to 5 paid in Hearth Shards that never fail, quality (Poor, Average, Fine, Masterwork), familiarity from kills, the awakening at the floor boss, rare named weapons with a perk, retune (move a tier), reforge, salvage, and the "Next upgrade" window.

## 3. Approaches

| | Approach | Trade-off |
|---|---|---|
| A | Keep the quest weapon as the only growable one; add ordinary weapons as early stepping stones and looks | Clear, small. Does not answer Jay: still nothing worth trading after level 10 |
| **B** | **One ladder for everything: every weapon and armour piece in the game takes our systems (level to wield, quality, tiers, familiarity). The quest weapon is the guaranteed rung in the middle; the top rungs are found or bought from players** | The Tibia feel with our system on top; every drop can be worth something. More balance work, and the quest weapon stops being the best |
| C | B plus random bonus lines on every drop, as rarity servers do | The most loot excitement; the murkiest; best-in-slot becomes luck; hardest to balance |

**Recommended: B**, with the perk lines kept only on rare named items as today. C's lottery breaks the "say your next upgrade in one sentence" test.

## 4. The design (approach B)

### 4.1 The one rule that changes

Today: only class quest weapons and rare named weapons have tiers, quality and familiarity, and a Poor one beats any ordinary weapon.

New: **every weapon and every armour piece a player can wear is part of the Armoury.** Each has:
- a **kind** (sword, axe, club; bow, crossbow, thrown; wand; rod; and for armour: helmet, body, legs, boots, shield or spellbook),
- a **level to wield**, as in Tibia,
- a **source** (shop, hunting ground, elite, boss, quest, secret),
- and takes our systems: **quality** on every dropped piece, **tiers 0 to 5** with that floor's shards (armour too, as the 2026-11-23 design already said), **familiarity** on weapons.
Shop-bought pieces are always Average and may be tiered like any other.

### 4.2 Where the quest weapon stands

The quest weapon (Captain Dorrow's at level 10; Highrest's on Floor 2) stays the **guaranteed backbone**: free, Average, at about the strength of the best ordinary weapon for its level, and enough at tier 5 to clear the floor's boss. That keeps the clear path.

Above it sit two or three **found** rungs per kind (levels about 20, 26 and 28 on Floor 1) that are 5 to 15% stronger at the same tier and quality, and the **rare named** weapon with its perk. Those are the chase and the trade goods. **(Claude's call on the sizes; numbers in `tools/balance.py`.)**

So a player always has an answer ("my quest weapon, tier it up") and always has something better to hunt or buy.

### 4.3 Sources, the Tibia way

| Rung | Where | Sold by shops? |
|---|---|---|
| Starter (levels 1 to 8) | the smith and armourer | yes |
| Common (8 to 18) | the hunting grounds for that level, by who lives there (bandits carry blades, quarry folk hammers, ruin guards axes) | the lowest only |
| Quest (10, and the armour quest at 19) | the floor's quest line | no |
| Uncommon (18 to 26) | harder grounds, caves, group grounds | no |
| Rare (26 to 30) | elites, the Old Watchtower, the Gate Hound, the Axe-Lord, secrets and hidden beasts | no |
| Rare named (perk) | as today | no |

Every item's description says its kind, its level and where it comes from (the rule from the 2026-11-23 design). The wiki and the "Next upgrade" window list the ladder for your class and kind, with the next rung marked.

### 4.4 What makes the kinds different (so there is no one right answer)

Taken from Tibia, kept simple:
- **One-handed with a shield, or two-handed:** two-handed weapons hit about a quarter harder and give up the shield. Vanguard tank paths want the shield; damage paths may not.
- **Sword, axe, club:** swords balanced with the best defence; axes the most attack, least defence; clubs in between, and the kind most often carrying a stun or armour-break perk on its rare pieces. **(Claude's call.)**
- **Bow, crossbow, thrown:** bows fast and long range; crossbows slower and harder hitting; thrown weapons need no ammunition bag space but are picked up or lost. The **ammunition ladder** is the Ranger's second ladder: plain, poison and burst arrows and bolts on Floor 1, sniper and elemental arrows from Floor 2.
- **Wands and rods:** Tibia's ladder by level, each rung its own element (fire, energy, death for wands; earth, ice for rods), so an Arcanist picks a wand for the ground (fire is poor against fire creatures). The quest wand and rod stay the all-rounders.
- **Elemental weapons** for melee (a blade that deals part of its damage as fire, as Tibia's fire sword does) are rare rungs, strong in the right ground.

### 4.5 Floor 1 ladders (first list, Claude's call; Tibia's own items keep Tibia's names)

Attack numbers are Tibia's and will be fitted to our scale by the generator; the order is what matters.

**Vanguard**
- Swords: sabre, sword, carlin sword, longsword, serpent sword, scimitar · *Hearthguard Sword (quest)* · jagged sword, spike sword, fire sword (rare, fire) · *Briarguard Sabre (rare named)*. Two-handed: broadsword, two handed sword.
- Axes: hand axe, axe, hatchet, daramian axe · *Hearthguard Axe (quest)* · steel axe, orcish axe, barbarian axe (rare). Two-handed: battle axe.
- Clubs: club, studded club, bone club, mace, iron hammer · *Hearthguard Mace (quest)* · daramian mace, morning star, clerical mace (rare). Two-handed: battle hammer, taurus mace.

**Ranger**
- Bows: bow, elvish bow · *Trailwarden Bow (quest)* · two bows of our own for the uncommon and rare rungs (Tibia has none at these levels; drawn by us, not look-alikes) · *Copsewood Bow (rare named)*.
- Crossbows: crossbow · *Trailwarden Crossbow (quest)* · two of our own.
- Thrown: spear, throwing knife, hunting spear · *Trailwarden Spear (quest)* · royal spear, throwing star (rare).
- Ammunition: arrow, poison arrow, burst arrow; bolt, piercing bolt.

**Arcanist:** wand of vortex (6), wand of dragonbreath (13) · *Wand of Hearth Sparks (quest)* · wand of decay (19), wand of draconia (22), wand of cosmic energy (26) · *Wand of Ember Script (rare named)*.

**Mystic:** snakebite rod (6), moonlight rod (13) · *Reedroot Rod (quest)* · necrotic rod (19), northwind rod (22), terra rod (26) · *Thornward Rod (rare named)*.

Floor 2 continues each ladder (levels 30 to 60: knight axe, dragon hammer, wyvern fang, double axe, halberd, wand of inferno, hailstorm rod, royal spears, sniper arrows and so on) around the Floor 2 quest weapons already in the game. Floors 3 to 10 get theirs from the same generator.

### 4.6 Armour and the rest of the gear

Three weights, as in Tibia, with a level to wield and the same rungs and sources as weapons:

| Slot | Vanguard (plate) | Ranger (scale and leather) | Arcanist and Mystic (cloth) |
|---|---|---|---|
| Head | leather, chain, brass, soldier, iron, steel, dark helmet; warrior helmet (rare) | leather, studded, viking helmet; a ranger's hood of our own (rare) | magician hat, mystic turban; a mage hat of our own (rare) |
| Body | chain, brass, plate armor · *Hearthward Mail (quest)* · dark armor, noble armor (rare) | studded, scale armor · *quest piece* · a ranger's cloak of our own (rare) | leather, cape, magician's robe · *Millward Mantle / Thornward Robe (quest)* · spirit cloak (rare) |
| Legs | chain, brass, plate legs | studded, *Trailwarden Greaves (quest)*, elven legs (rare) | leather legs, a robe skirt of our own |
| Feet | leather boots, fur boots · *Millrace Boots (secret)* | same | same |
| Off hand | wooden, studded, brass, plate, battle, viking, dwarven shield; tortoise shield (rare) | none with a bow; shield with spears | spellbook, and one stronger spellbook of our own (rare) |
| Neck and ring | Tibia's own used-up pieces sold in town and dropped: life ring, ring of healing, sword, axe and club rings, time ring, protection amulet, bronze and silver amulets, scarf · *Shrinekeeper's Pendant, Warden's Signet (secret)* | | |

Armour takes quality and tiers (each tier a little armour); it has no familiarity. Rings and amulets with charges are not tiered: they are bought, used up and bought again.

### 4.7 Why this makes an economy

- Every hunting ground drops weapons and armour for **all four classes**; half of what you find is for someone else (the weapon qualities rule, now for everything).
- Quality and rung give each item a price: a Fine spike sword is worth far more than a Poor one, and a Masterwork one is a server event.
- Shops buy low and sell only the bottom rungs, so the market between players is where good gear moves.
- Salvage into shards sets a floor under every price; tiers stay with the item when traded (familiarity does not), so a tier 3 weapon can be sold.
- Used-up rings, amulets and ammunition keep gold leaving.

### 4.8 What does not change

Upgrades never fail and never destroy an item. No random bonus lines beyond the rare named perks. The awakening stays one per floor, on the weapon in your hand. The shop's starter gear stays outclassed. Style trees untouched.

## 5. Goals, non-goals, anti-goals

**Goals:** several real choices per class and kind at every level band; found gear worth selling; the quest path still clear; armour on the same footing as weapons.
**Non-goals:** imbuements, elemental enchanting at an NPC and set bonuses (candidates for later floors as "a new feature with every floor", FU1); crafting as a gear path.
**Anti-goals:** a murky path; a lottery for best-in-slot; the quest weapon made worthless; one kind clearly best; shops that outsell players.

## 6. What is left to the builder

The generator (`tools/gen_gear.py`, `tools/balance.py`) owns every number: level to wield, strength per rung, drop rates, prices, and the checks (the quest weapon at tier 5 clears the boss; a rare rung is 5 to 15% above it; no kind beats another by more than a few percent at equal rung, tier and quality). Loot tables by who lives where. The "Next upgrade" window and wiki pages. Tester rules: the night testers must pick up, compare, equip, tier and sell from the ladder. Our own pieces (bows, crossbows, hood, cloak, hat, spellbook, and the quest and rare named weapons, which still wear Tibia pictures) need icons: sketch first.

## 7. Open for Jay

1. A, B or C in section 3 (recommended B).
2. Is it right that found rare weapons end up a little stronger than the quest weapon (section 4.2)?
3. Two-handed weapons for Vanguards (more damage, no shield): yes?

## 8. As built: AR1, the rules and the generator (2026-12-20)

All numbers live in `tools/gen_gear.py` ("the Armoury" section); `python tools/balance.py --check` runs the checks and its selftest breaks each one on purpose. Choices made while building, all **(Claude's call)**:

- **How a piece is known.** A plain Tibia weapon or armour piece (bought, dropped, never touched) is gear by its item id: tier 0, Average. The first time anything is written on it (a tier, familiarity, a quality) it carries its own record like a class weapon. An item another system has given its own name (a keepsake) is left alone.
- **One strength per piece.** Below the quest rung a melee weapon's strength is its attack, fitted to a line by level (level 1 = 12, level 17 = 19: close to Tibia's own order and numbers) and it adds no power, exactly like shop steel before the Armoury. From the quest rung up every melee weapon carries the floor's attack (20, two-handed 25) and its rung is a power bonus, the same multiplier the quest weapon has, so it counts for spells too. Bows, crossbows, wands and rods have no attack on our scale: their rung is the power bonus (+0.5% per level below the quest rung). A wand's or rod's own shots are scaled to the starter wand's damage (8-18), so Tibia's stronger wands don't count twice; the scale now applies to the shots only, never to spells (before, the Wand of Ember Script and the Thornward Rod also cut their holder's spells by about a third).
- **Found rungs:** power bonus 0.17 at level 20 plus 0.0075 a level (0.23 at 28), against the quest weapon's 0.10. Every found rung is 5-15% above the quest weapon at every tier and quality. The rare named weapons now sit at the level-24 rung (0.20) with their perk, and need level 20 (Jay's answer 2: "they can be stronger"). The quest weapons need level 10 (Floor 2's 35).
- **Kinds:** swords balanced (defence 0.75 of attack), axes +3% damage and the least defence (0.45), clubs +1.5% and 0.6. At equal level, tier and quality no kind is more than 4% ahead. Two-handed weapons hit a quarter harder, and gain a quarter more attack per tier.
- **Elemental swords:** the serpent sword and the fire sword deal 30% of their attack as earth or fire.
- **Levels to wield** are the generator's: written into Tibia's own items where Tibia has one, and our own level check covers every piece (`SpireGear.needFor`: the piece's level or its tier's, whichever is higher).
- **Used-up pieces** (thrown weapons, arrows, bolts) are on the ladder with a kind, level and source but take no tiers, quality or familiarity: a stack cannot carry one tier. The Trailwarden Spear stays the Ranger's tiered spear.
- **Swaps from the 4.5 list:** the carlin sword is replaced by the katana (its name holds a banned place name); the hunting spear is left off the ordinary ladder (it is the Trailwarden Spear's own picture, made unbreakable).
- **Our own pieces** (two bows, two crossbows, the ranger's hood and cloak, a mage hat, a robe skirt and a spellbook) are on the ladder by name with no item yet; AR5 draws them. Working names: ashwood longbow, hawkline recurve, ironbrace crossbow, galewind arbalest, ranger's hood, ranger's cloak, starweave hat, silkweave skirt, ember-bound grimoire.
- **Armour** keeps Tibia's values except where a ladder would go down (dark helmet 7, dark armor 11, noble armor 12, cape 5, mystic turban 2, elven legs 8, tortoise shield 28). A tier adds armour (a shield or spellbook: defence); quality multiplies it.
- **At the Weaponsmith:** any weapon or worn piece can be upgraded ("upgrade helmet", "upgrade legs", "upgrade boots", "upgrade shield"); only the quest weapon reforges into another kind; common steel is never salvaged for shards (it would turn gold into shards); the rarer rungs and the class weapons are.
- **The market** still takes a plain piece; a tiered one, a non-Average one or an awakened one stays off it (it would lose that).
- **The boss check:** a raid of nine at level 30 with tier 5, Average quest weapons at familiarity 5 brings down the Axe-Lord (60,000 health) in about 140 seconds (limit: 5 minutes).

## 9. As built: AR2, the ladders in the world (2026-12-20)

All in `tools/gen_gear.py` ("AR2" section): `tools/gen_npcs.py` takes the shops from it, `tools/gen_monsters.py` the loot, `tools/junk_prices.py` what Trader Osric pays, `tools/build_server.py` the look text. `balance.py --check` adds the AR2 checks (one price per rung, no buy-low/sell-high loop, every piece with a picture can be bought or found, every ground from level 9 carries something for every class). Choices, all **(Claude's call)**:

- **Prices by rung, never by kind.** A weapon costs 35 x level^0.65 (rounded to 5): level 1 = 35, level 4 = 85, level 11 = 165, two-handed a quarter more. So the club, the hand axe, the sabre, the wand of vortex and the snakebite rod all cost 35 (they were 5, 8, 35, 500 and 500), the bow and crossbow 45 (were 400 and 500), the axe and studded club 85 like the sword, the mace 165 like the longsword. Armour by slot on the same curve (helmet 15, body 30, legs 20, boots 5, shield 15, spellbook 30 at level 1): brass armor is 115 (was 450). Shops pay back 30%. Arrows 1, bolts 2, poison arrows 3, spears 10, unchanged where they were sold.
- **Who sells what.** Garrick: the starter and lowest common weapons of every class. Fletcher Tamsin and Quartermaster Bryn: arrows, poison arrows, bolts, spears (Tamsin also bows and crossbows). Runewright Mael: wands, rods, the spellbook, and the used-up rings and amulets at Tibia's prices (life ring 900, ring of healing 2,000, sword, axe and club rings 500, time ring 2,000, protection amulet 700, bronze and silver amulets 100, scarf 15). Armorer Hesta: the starter armour; Tailor Quill the cloth and leather.
- **Loot by who lives where.** Floor 1's grounds from level 8 to 18 are all beasts, so the commons come from them, as gear dragged off fallen climbers (boars and moles: level 8 to 12; wolves, snappers, thornsnaps: 13 to 17); bandits carry blades and maces, ruin guards axes and heavy steel, the hexer and shardlings wands and rods, the archers burst arrows and piercing bolts; the rare rungs come from elites (spike sword, orcish axe, morning star, royal spear, wand of cosmic energy, terra rod, spirit cloak, warrior helmet) and the elemental and heaviest from the Gate Hound and the Axe-Lord (fire sword, barbarian axe, clerical mace). Chances per kill: common 0.5%, uncommon 0.4%, rare 2%, boss 8%; a ground monster's piece never adds more than a quarter of a gold a kill on average at Osric (pieces Tibia priced high, such as the wand of decay at 1,000, drop that much more rarely), so no ground turns into a money ground; rings and amulets from bandits, the hexer and the ruin guards. The armour of the 2026-12-07 rewards design stays as it was.
- **Quality on drops.** A ladder piece found in a corpse is Poor or Average (60/40, QA5's share); from an elite or boss a quarter are Fine, with the gift sparkle. Masterwork stays the Masterwork hunt's. An Average one stays a plain Tibia item.
- **Look text.** An untouched piece reads "Sword (one-handed) for a Vanguard, level 8. Dropped by Bristle Boars (Boar Meadow, Burrow Hills) and Meadow Wolves (Wolf Copse, The Bramble Run)." or "... Sold by Weaponsmith Garrick."; a tiered one keeps the same first sentence and adds its quality, tier and damage.
- **Pieces of our own** (the nine named in section 8) drop nowhere until AR5 gives them a picture; their look text says so.
- **Side effects of the price change:** Osric now pays the shops' buy-back for a shop piece (the bow 14, was 100; brass armor 34, was 150), so nothing bought can be sold for more; Floor 2's model and the Dusk fee moved by a few per cent with it.

## 10. As built: AR3 (2026-12-20)

- **The window.** `!upgrade` (the Journal's Upgrade tab) has a YOUR LADDERS part under the shards line: one line per kind the class uses (two-handed melee kinds apart), "best for your level" (the strongest piece at or below the character's level, by level then rung) and "NEXT" (the lowest rung above it) with its level and where it comes from. Pure functions `SpireUpgrade.ladder` / `ladderLines` in `lib/spirebound/upgrade_view.lua`; no section before a class is chosen.
- **One source of rows.** `gen_gear.ladder_rows()` writes `SpireGearData.ladder` (now with `classes`, `where`, `own`): the ordinary pieces plus each class's own quest weapon (level 10), rare named weapon (level 20) and quest armour (level 19, Iron for the Stair part 2) in their place. The wiki and the website read the same rows.
- **Our own pieces not yet drawn** (AR5) are never "best for your level" but can be the next rung: "one of our own, coming soon" (Claude's call: a Ranger at 20 sees the ashwood longbow ahead of them).
- **Secrets.** The hidden beasts (`trophies.lua`, `data/wiki_secrets.json`) are never named in a look text, the window or the wiki: "a hidden beast". On the wiki only, the bosses it keeps off its pages (scripted and rare spawns such as The Paymaster) are "a rare foe"; the game's own look texts keep their names (as accepted in AR2).
- **Wiki.** `ladder-<class>.html` per class, one table per kind (level, piece, rung, where it comes from), listed under Mechanics, Your character. A ladder piece's item page now shows the game's look text instead of Tibia's lore line (the northwind rod's mentioned a Tibia town).
- **Website.** The Vocations page shows each class's weapon ladder as level chips (shop, monster drop, your class's own, coming soon: no monster named) and links to the wiki page.
- **Proof.** `loadtest.py review --only AR3`: a fresh level 20 character of each class says `!upgrade` and `/rv arladder` reads the window's ladder lines as sent to the client.
- **Testers.** The night run already reads `!upgrade`; picking up, comparing and wearing from the ladder is AR4.

## 11. As built: AR4 (2026-12-20)

- **Testers compare by the look.** Every ladder weapon that adds damage now says so in its look ("It adds 17% to your damage."; a piece with tiers or a quality shows its real "+N% damage" instead), and Spirebound weapons say whom they are for ("Spirebound weapon for a Vanguard, Floor 1"). The client (`client/modules/game_autopilot/hands.lua`) reads attack, that number and "for a ..." from each look, refuses another class's piece and anything above its level, keeps a two-handed weapon off while a shield is worn, and wears the better piece (damage = attack, or 20 for a bow, wand or rod, times what it adds). The head logs "LADDER changed weapon to ..." and a milestone. Tiering follows the weapon in the hand (Garrick upgrades a found weapon as he does the quest weapon); selling is the town trip's own (shops and Trader Osric).
- **Rule, coverage, selftest.** `night.py selftest` runs the ladder selftest: every ladder look says whom it is for and its level, and a weapon that adds damage says how much (131 looks); a planted look that hides whom it is for is caught. Coverage lines for `gear.lua` and `gear_data.lua` name the new evidence.
- **Proof.** `night.py prove found_weapon`: a level 24 Vanguard holding a plain sabre, with a jagged sword and an Arcanist's wand of decay in the bag, put on the jagged sword (damage 26 over 14), left the wand alone, and had Garrick make it tier 1.
- **Floor 2's ladders** (`ARMOURY_WEAPONS_F2`, `ARMOURY_ARMOUR_F2`, `LADDER_LOOT_F2` in `tools/gen_gear.py`): 34 weapons and 19 armour pieces, Tibia's own, levels 30 to 60. Highrest sells the bottom rungs (level 30-35: bright sword, knight axe, crystal mace, wand of inferno, hailstorm rod, crusader helmet, knight armor and legs, crown shield, spellbook of enlightenment, onyx arrows, power bolts) on the same price curve; grazers, striders, cats and wasps carry the commons, Hill Cutthroats, Stonehide Bulls, Herd Bulls, wyrmlings and the garrison the uncommons, Greymane, Scarback, the Hive Regent and the roamers the rare rungs, the Horn Brute and the Crowned Aurochs the mystic blade and fire axe. Strength: below the Floor 2 quest weapon (level 35) a piece continues Floor 1's found line; from the harder grounds (44) up it is Floor 2's found rung (0.585 at 44, +0.006 a level: 5-15% over the Floor 2 quest weapon at every tier and quality); melee attack 25 from level 35 (Floor 2's). Armour values are our own so no ladder goes down from Floor 1's top. Floor 2's rare named weapons now sit at the level-50 rung (were the floor's base), as Floor 1's sit at 24.
- **Checks.** The Armoury checks run per floor (rung levels by floor, the found window against that floor's quest weapon); a rare named weapon is left out of the "every rung rises" check like the quest weapon (Floor 2's named club sits a hair above the level 46 lunar staff). One strength scale for every floor (attack against Floor 1's 20).
- **The window** shows Floor 2's rungs once Floor 2 is open (`Floors.isOpen(2)`); the wiki and the website keep to Floor 1 until Floor 2 is released there.

## 12. As built: AR5, our own nine pieces (2026-12-21)

Jay approved the icons on 2026-12-21 ("the steer and the icons look good, approved"); they are installed unchanged.

- **How each is a real item (Claude's call).** Each of the nine is a spare Tibia item of the same kind that stands nowhere in our game, so it already shoots, is worn or blocks as that kind does: ashwood longbow (8029), hawkline recurve (8028), ironbrace crossbow (14247), galewind arbalest (5803), ranger's hood (3405), ranger's cloak (17829), starweave hat (6096), silkweave skirt (5918), ember-bound grimoire (21400) (`OWN_PIECES` in `tools/gen_gear.py`). The server renames them (`data/item_renames.json`, with "an" where it belongs) and writes their level and armour or defence (`data/armoury_items.json`). The client draws them with our icons and shows our names in its own lists and the market: `python tools/make_item_icons.py --game` turns the approved `icon.png` files into one sheet (`art/items/game/`, never re-rendered), and `tools/install_effects.py` puts it in at every start and restart. The wiki shows our icons too.
- **Numbers, from the existing ladder rules.** Bows and crossbows: the rung's power bonus (uncommon level 20 +17%, rare level 28 +23%). Armour, our own values so no ladder goes down: hood 5, cloak 10, hat 3, skirt 3, grimoire defence 16. Tiers and quality work on all nine as on every ladder piece. No shop sells them (the spec gives them none).
- **Their class only.** Our own nine are kept to their class by the server (`SpireGear.classAllows`, checked with the level when a piece is put on, at login and after a respawn: "This is made for another class."). Tibia's own pieces stay open to every class, as before.
- **Drops, by who lives where.** Ashwood longbow and ironbrace crossbow: Ruin Archers and Bandit Crossbowmen. Silkweave skirt: Hedge Hexers and Road Bandits. Hawkline recurve: Deadeye Sorrel. Galewind arbalest: Deadeye Sorrel and the Paymaster. Ranger's hood: the Bandit Lieutenant and Deadeye Sorrel. Ranger's cloak: the Bandit Lieutenant and Ironpurse. Starweave hat: the Prism Shardling and the Page-Thief. Ember-bound grimoire: Glasswing and the Page-Thief. Chances are the rung's usual ones (capped by worth on hunting grounds). Drop income on the four grounds that gained drops rose 1 to 2.5% (Bandit Road, Smugglers' Ridge, Old Quarry, Fallen Bastion), inside every check.
- **"Coming soon" is gone** from the look text, the ladder window, the wiki ladder pages and the website.
- **Testers.** The client places a piece by the kind its look names ("Body armour for a Ranger", so the cloak, skirt and grimoire find their slots). The ladder selftest also checks that the client can place every armour kind and that no rung lacks an item (planted cases are caught). Proofs `night.py prove own_ranger own_crossbow own_caster` all pass.
