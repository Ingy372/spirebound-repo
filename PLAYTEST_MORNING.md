# Morning playtest, Floors 1 and 2 (written 2026-12-23, evening)

About 50 minutes. Play in order; skip a part if you run short. Write anything you notice in `PLAYTEST.md`, or tell Claude in chat. Your words are enough: "the pony's neck still looks stiff walking north" is perfect.

**Before you start:** the lead restarts the server tonight so everything below is in the game. The live server is built from the last saved commit, so half-finished work from other sessions does not show up.

**Your helper commands** (type them in chat as your **Jay** character; replace `Name` with the character you are testing):
- `/addskill Name, level, 20` adds 20 levels.
- `/addmount Name, 1` gives the Dun Fell Pony.
- `/addaddon Name, all, 3` gives every addon.
- `/pos x, y, z` takes you to a spot.

## What changed since you last played (21 December)

- **Bosses have real mechanics now** (your ask: "things to dodge, times to move in closer to the boss, times to move away"). Every Floor 1 and Floor 2 boss warns its big hits first. **Red fangs snapping shut on a tile: leave it. A round patch of pale mint light: stand on it.** No warning lasts less than 1.8 seconds, and the boss stops its normal hits while a big one winds up. Bramblejaw in the Proving still uses red smoke.
- **The war banner (Standard of Defiance) is a team buff only**, as you asked: your party takes 12% less damage within 4 tiles of it for 8 seconds. It no longer pulls monsters. Rally Cry now looks like Tibia's own challenge spell (the red shimmer).
- **First Fall Trophy:** everyone in a floor boss's first kill gets an engraved trophy for their house, sent to the store inbox.
- **Inn rooms:** taking a room costs four weeks' rent: 600 gold at The Lantern and Lark (it was 13,000).
- **Companions:** a hire ends one day after you pay, used or not.
- **Your spell effects are in the game:** the eighteen hand-drawn ones, the seven you sent back (redrawn), and new marks for bosses and for the Ranger's falling star.
- **Floor 2's class armour is on the Upgrade ladder**, and it was made a little stronger so it beats Highrest's shop pieces at its level.
- **New item icons:** nineteen more of ours, including the First Fall Trophies, the flowers, the Inn Tankard and the shop's house pieces.
- **Mounts:** the Fell Pony's jaw, throat and neck front were redrawn where you marked them, then copied to all 36 frames.
- **Ember Gauntlets:** the Arcanist's second addon, in the game.
- **The wiki** has a Boss mechanics page, a Mechanics table on each boss's page, and all of the above.

## 1. A fresh character's first hour (15 minutes)

Make a brand-new character (or use **Climber**, who has not picked a class yet).
1. Walk the Arrival Yard's stone path to Registrar Maelis and pick a class and Normal.
2. In the Proving, try your spells on the rats, then fight Bramblejaw. Step off the red smoke.
3. In Hearthgate, read the letter (or say `!guide`). Take a task from the taskmaster and hand it in. Your first three hand-ins of the day pay extra experience.
4. **Look at:** is it always clear where to go next? Does anything feel slow or confusing? Do the new icons look right in your backpack?

## 2. One boss with the new marks: the Gate Hound (10 minutes)

1. Use a character of about level 25 to 30 (`/addskill Name, level, 25` on a fresh one) with potions.
2. Go to the Gate Hound: `/pos 1232, 1079, 7`. If he isn't there, say `/m Gate Hound` beside you as Jay.
3. Fight him and watch for:
   - **The Howl** (about every 20 s): fangs on the ring 2 tiles around him. Step in beside him, back out to 3 tiles, or behind a pillar.
   - **Lunge** (about every 15 s): a lane of fangs from him to the furthest player. Step sideways out of it.
   - **Scorch Circle** (at half health and a quarter): mint light on the tiles next to him. Stand on it before the fire lands.
   - **The pack** (at two thirds and one third health): three wolves run in, and he hits harder until they die.
4. **Look at:** can you read the fangs and the light at a glance, on grass and stone? Is 2 to 3 seconds enough time to move? Does his yell tell you what is coming? Is the fight more fun than before?

## 3. The spell effects (10 minutes)

Use a character of each class (Climber, or new ones) and add levels as needed. Cast each spell at a monster (`/m rat` gives you one).

| Class | Spell (level) | What you should see |
|---|---|---|
| Vanguard | Heavy Strike (1) | a crimson-edged steel slash |
| Vanguard | Rally Cry (15) | Tibia's red shimmer on every tile it reaches |
| Vanguard | Whirlwind (18) | the steel slash all round you |
| Vanguard | Earthsplitter (32) | stone bursting out of the ground |
| Vanguard | Standard of Defiance (56) | the banner driven into the ground, then torn away after 8 s |
| Vanguard | Skyrend (90) | a tall golden sword falling from above |
| Arcanist | Ember Strike (1) | a column of fire |
| Arcanist | Volt Strike (9) | violet lightning from above |
| Arcanist | Gravity Well (37) | a violet swirl pulling inward |
| Arcanist | Static Field (49) | forks of charge crawling over the ground |
| Arcanist | Skybrand (70) | the new fire warning, then the old rock fall you asked to keep |
| Mystic | Frost Strike (1) | ice crystals erupting |
| Mystic | Mist Veil (7) | a leaf-green bubble round you |
| Mystic | Thorn Strike (8) | thorns bursting out of the ground |
| Mystic | Springtide (17) | a ring of water rising round you (redrawn) |
| Mystic | Bloomburst (31) | a flower of light opening |
| Mystic | Icefall (90) | the frost warning (redrawn), then ice |
| Ranger | Lance Shot (47) | a long golden-green arrow |
| Ranger | Sanctified Ground (65) | the sun on every tile of the healing square (redrawn) |
| Ranger | Falling Star (72) | a gold star mark, then light needles as it lands |

**Look at:** the ones you sent back (Springtide, Sanctified Ground, Skybrand's warning, Icefall's warning). Is each one clear and pleasant to watch, and does a warning ever look like a heal? This is where your final yes on the effects comes from.

## 4. Mounts and the Ember Gauntlets (8 minutes)

1. `/addmount Name, 1`, then ride the Dun Fell Pony. Walk it in all four directions. **Look at the throat and neck** (the part you marked), standing and walking.
2. On an Arcanist: `/addaddon Name, all, 3`, then put on the class outfit with both addons. **Look at the Ember Gauntlets** on foot and riding. The flame should stand upright in every direction.

## 5. An inn room (4 minutes)

1. With at least 600 gold, go to The Lantern and Lark in Hearthgate, stand at room 1's door and say `!buyhouse`.
2. Walk in, use the bed, and try the room's portal (`!portal`).
3. **Look at:** was the price clear before you paid? Does the room feel like yours?

## 6. The upgrade ladder (3 minutes)

1. Say `!upgrade` (or open the Journal's Upgrade tab) on a character of about level 35 to 50.
2. **Look at:** does it show the next piece for each slot, with where to get it? On Floor 2, the class armour (Hornbreaker Plate, Strider Leggings, Mesa-Weave Coat, Grazer-Hide Coat) should be listed.

## If you have time left

Open the wiki's **Boss mechanics** page (the website, then Wiki, then Boss mechanics) and check it explains the fangs and the light clearly.
