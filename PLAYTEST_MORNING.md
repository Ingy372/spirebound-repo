# Morning playtest, Floors 1 and 2 (24 December 2026)

About 50 minutes. Play in order; skip a part if you run short. Write anything you notice in `PLAYTEST.md`, or tell Claude in chat. Your words are enough: "the pony's neck still looks stiff walking north" is perfect.

**Before you start:** the lead restarts the server once more, so last night's final fixes are in. Then open **two game windows** on your own account: **Jay** in one (for the helper commands) and the character you are testing in the other. The game allows two of your characters at once, so log one test character out before the next.

**Your helper commands.** Type them in chat as **Jay**. The other character must be logged in.

| Type this | What it does |
|---|---|
| `/pos 1165, 1249, 7` | takes Jay to that spot |
| `/c Test Vanguard` | brings that character to Jay |
| `/addskill Test Vanguard, level, 30` | adds 30 levels (it adds, it does not set) |
| `/addskill Test Vanguard, sword, 30` | adds 30 sword skill |
| `/m Field Rat, 8` | makes eight rats round Jay |

Your test characters (**Test Vanguard, Test Ranger, Test Arcanist, Test Mystic**) start at level 30 with a simple kit, potions and 10,000 gold.

## What changed since you last played (21 December)

- **Bosses have real mechanics now** (your ask: "things to dodge, times to move in closer to the boss, times to move away"). **Red fangs snapping shut on a tile: leave it. A round patch of pale mint light: stand on it.** No boss gives less than 1.8 seconds, and it stops its normal hits while a big one winds up. Bramblejaw in the Proving now warns with the same fangs, a little slower (2.5 seconds).
- **Challenge is its own Vanguard spell**, as you asked: `exeta res`, level 20, 30 mana. It pulls every monster next to you, with Tibia's red shimmer.
- **Rally Cry is a party buff now:** you and your party within 4 tiles run 25% faster for 8 seconds, and it shakes off slows. It pulls nothing.
- **The war banner is a team buff only:** your party takes 12% less damage within 4 tiles of it for 8 seconds.
- **The people of Floors 1 and 2 wear our own looks**, and so do the three hired companions.
- **Hidden bosses heal** to full when nobody has fought them for a minute.
- **A new player's first hour is smoother:** lit roads and trails round Hearthgate, a one-line welcome with the advice in the Server Log, people who hear "hi" from two tiles away, no quest offered before you have the level for it, and shorter lines from Captain Dorrow.
- **A reward that lands in your Store Inbox** now tells you how to open it (the purse button).
- **First Fall Trophy:** everyone in a floor boss's first kill gets an engraved trophy for their house.
- **Inn rooms** cost four weeks' rent to take: 600 gold at The Lantern and Lark (it was 13,000).
- **Companions:** a hire ends one day after you pay, used or not.
- **Your approved spell effects** are in the game, the ones you sent back redrawn.
- **Floor 2's class armour** is on the Upgrade ladder, and a little stronger.
- **New item icons:** nineteen more of ours.
- **Mounts:** the Fell Pony's throat and neck as you approved them, in all 36 frames.

## 1. A fresh character's first hour (15 minutes)

1. Make a new character at `http://localhost:8080/newchar` with your game account (you have two places left). **Climber** will not do any more: it is a level 9 Arcanist now.
2. Walk the Arrival Yard's stone path to Registrar Maelis. Pick a class and Normal.
3. In the Proving, try your spells on the rats, then fight Bramblejaw. When red fangs show round it, step two tiles away.
4. In Hearthgate, read the letter (or say `!guide`), say `!hunt`, and take a hunting task from Taskmaster Rhen. A task is about 50 to 75 kills, so finishing it is for another day. Your first three hand-ins each day pay the most.
5. Walk out of a town gate and look at the lit road.
6. **Look at:** is it always clear where to go next? Does anything feel slow or confusing? Do the people look right in their new clothes?

## 2. One boss with the new marks: the Gate Hound (10 minutes)

1. Log in **Test Vanguard**. As Jay: `/addskill Test Vanguard, level, 30`, then `/addskill Test Vanguard, sword, 30`, then `/addskill Test Vanguard, shield, 30`. The hound is meant for three players of level 24, so a lone fighter needs the help. Nobody has tried this exact setup: if it is too hard or too easy, say so.
2. As Jay: `/pos 1232, 1079, 7`, then `/c Test Vanguard`. Then send Jay away with `/pos 1234, 1239, 7`, or the hound may aim at Jay.
3. If the hound isn't there, wait: he comes back 10 minutes after a kill. Don't make one with `/m`: that copy has none of the new moves.
4. Fight him and watch for:
   - **The Howl** (about every 20 seconds): fangs on the ring 2 tiles around him. Step in beside him, back out to 3 tiles, or behind a pillar.
   - **Lunge** (about every 15 seconds): a lane of fangs from him to you. He only does it when you are 3 to 8 tiles away, so step back once to see it, then sideways out of the lane.
   - **Scorch Circle** (at half health and at a quarter): mint light on the tiles next to him. Stand on it before the fire lands.
   - **The pack** (at two thirds and one third health): three wolves run in, and he hits harder until they die.
5. **Look at:** can you read the fangs and the light at a glance? Is 2 to 3 seconds enough time to move? Does his yell tell you what is coming? Is the fight more fun than before?

## 3. The spells (12 minutes)

Take Jay to the rat field west of Hearthgate, `/pos 1165, 1249, 7`, and bring each character there with `/c`. Say the spell's name to cast it (Challenge is `exeta res`). Attack a rat first for the spells that need a target. Drink a mana potion when you run low.

As Jay, once each character is logged in:
- `/addskill Test Vanguard, level, 30` (on top of part 2, that makes 90)
- `/addskill Test Arcanist, level, 90`
- `/addskill Test Mystic, level, 90`
- `/addskill Test Ranger, level, 60`

| Class | Spell (level you learn it) | What you should see |
|---|---|---|
| Vanguard | Rally Cry (15) | yellow notes on you and your party, and you run faster |
| Vanguard | Whirlwind (18) | a crimson-edged steel slash all round you |
| Vanguard | Challenge, `exeta res` (20) | Tibia's red shimmer on the tiles next to you |
| Vanguard | Earthsplitter (32) | stone bursting out of the ground |
| Vanguard | Standard of Defiance (56) | the banner driven into the ground, then torn away after 8 seconds |
| Vanguard | Skyrend (90) | a tall golden sword falling from above |
| Arcanist | Volt Strike (9) | violet lightning from above (this look comes at level 120) |
| Arcanist | Gravity Well (37) | a violet swirl pulling inward |
| Arcanist | Static Field (49) | forks of charge crawling over the ground |
| Arcanist | Skybrand (70) | the new fire warning, then the old rock fall you asked to keep |
| Mystic | Mist Veil (7) | a leaf-green bubble round you |
| Mystic | Thorn Strike (8) | thorns bursting out of the ground (this look comes at level 120) |
| Mystic | Springtide (17) | a ring of water rising round you |
| Mystic | Bloomburst (31) | a flower of light opening |
| Mystic | Icefall (90) | the frost warning, then ice |
| Ranger | Lance Shot (47) | a long golden-green arrow |
| Ranger | Sanctified Ground (65) | the sun on every tile of the healing square |
| Ranger | Falling Star (72) | a gold star mark, then light needles as it lands |

**Heavy Strike, Ember Strike and Frost Strike** show Tibia's plain hit for now. Their grander looks come from casting them: 400 casts, then 2,500. Added levels don't unlock those, so there is nothing new to see on them today.

**Look at:** you have already approved these effects; this is how they feel in play. Is each one clear and pleasant to watch? Does a warning ever look like a heal? Do Challenge and Rally Cry feel like two different spells?

## 4. The pony and the Ember Gauntlets (6 minutes)

1. Log in **Test Arcanist**. As Jay: `/addmount Test Arcanist, 1` and `/addaddon Test Arcanist, 2007, 3`. (2007 is the Arcanist's outfit; "all" only covers Tibia's outfits.)
2. Right-click yourself, Set Outfit, pick **Arcanist**, both addons and the Dun Fell Pony.
3. Out in the open, walk and ride in all four directions. There is no riding indoors or underground.
4. **Look at:** the pony's throat and neck, standing and walking. The Ember Gauntlets, on foot and riding: the flame should stand upright in every direction.

## 5. An inn room (4 minutes)

1. Use a test character: a room needs level 20 and 600 gold. As Jay: `/pos 1222, 1306, 6`, then `/c Test Arcanist`. That is upstairs in The Lantern and Lark, Hearthgate.
2. Move Jay out of the way. Stand on the tile right in front of room 1's door, facing it. Look at the door, then say `!buyhouse`.
3. Walk in, try the bed, and say `!portal` to read about the room's one portal. To use it, stand somewhere outdoors and say `!portal set 1` (the first time is free), then say `!portal 1` back in the room.
4. **Look at:** was the price clear before you paid? Does the room feel like yours?

## 6. The upgrade ladder (2 minutes)

1. Say `!upgrade` (or open the Journal's Upgrade tab) on **Test Arcanist** at level 120.
2. **Look at:** for each slot it names the best piece for your level and the next one, with where to get it. BODY should name the **Mesa-Weave Coat**, Floor 2's class armour (level 52). The Mystic's is the Grazer-Hide Coat and the Ranger's the Strider Leggings. The Vanguard's Hornbreaker Plate only shows between levels 46 and 55, because the golden armor beats it from 56.

## If you have time left

- **Captain Dorrow's first weapon:** as Jay, `/addskill Name, level, 9` on your new character, then talk to the Captain at Hearthgate's north gate and pick a weapon. Are the lines short and clear?
- **The wiki's Boss mechanics page** (the website, then Wiki, then Boss mechanics): does it explain the fangs and the light clearly?
