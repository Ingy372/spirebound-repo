# Mounts, Floor 2's new feature: the design (2026-12-07)

Status: written by the lead session for Jay to read. **Nothing here is built until Jay says yes** (roadmap HL10).
Jay's words so far: Q147 and Q148, "mounts sound good to me." (said to: mounts open with Floor 2, tamed from the
Highlands herds; one small travel speed for all, nothing in a fight). Everything else below is Claude's call, and
Jay can change any of it.

## 1. Why

Jay wants every floor to switch something on for the whole server: "come on guys we have to hurry and push to the
next floor so we can....". On Floor 1 the answer is already promised in the game: Hearthgate's empty stable and
Stablemaster Odell, and in Highrest Stablehand Wyn, who says "No Highland beast has ever carried a rider. Not yet."
Mounts are that promise kept. They are also the first thing a Floor 1 player sees a Floor 2 player have that they do
not, in the middle of town.

## 2. Goals, non-goals, anti-goals

**Goals**
- The day Floor 2 opens, riding opens for the whole server, and everybody knows it (a server-wide line, the two
  stable keepers change what they say, both stables open their doors).
- Getting your first mount is a small adventure on the Highlands that takes patience, not strength: about 30 to 45
  minutes, doable alone at the level Floor 2 starts.
- A mount is something to show: it looks good, it is yours on every character of the account, and rarer ones say
  where you have been.
- It makes the long Highland roads pleasant without changing a single fight.

**Non-goals**
- Mounts that fight, carry bags, or do anything but carry you.
- Mounts for Floors 3 and up (each later floor adds its own beasts when it is opened).
- Shop mounts now. The shop opens at public launch (DESIGN 10); this design only leaves the door open for them.

**Anti-goals (it has failed if any of these is true)**
- A mount helps you win, escape or reach a fight sooner than a player on foot who is already in it.
- A paid or lucky mount is faster than the one everybody tames.
- Taming is a kill grind or a dice roll that can take a tester's whole evening.
- A mounted figure looks like our outfit standing on an animal's back.

## 3. Approaches considered

- **A. The game engine's own mount system, with our rules on top (chosen).** Canary already knows mounts: the
  outfit window gets a mount picker, the client draws the rider on the beast, and one key gets you on and off. We
  add our rules (one speed, off in a fight, tamed by quest) in scripts. Least new code, and it behaves the way Tibia
  players expect.
- **B. Mounts as costumes** (the player's whole look is swapped for a rider-on-beast picture). No engine work, but
  you would lose your class outfit, colours and addons while riding, which is the opposite of showing off.
- **C. Looks only, no speed at all.** Safest for balance, and Jay was offered it in Q148; he took the small travel
  speed. Kept as the fallback if playtests show the speed causes trouble.

## 4. What a mount does

- **One speed for every mount, for ever:** riding adds the speed of about ten levels (the same number for a tamed
  pony, a boss's rare beast and a future shop mount). A level 60 rider moves like a level 70 walker.
- **Never in a fight.** The moment you attack, cast at something, or are hit, you are on foot. You cannot get back
  on until ten seconds have passed with no blow given or taken. Mounting takes a two-second "settling" during which
  being hit cancels it. So a mount cannot start a chase, end one, or save you.
- **Not everywhere.** No riding underground, inside the Spire's labyrinth and boss halls, or indoors in houses and
  shops (you step off at the door by yourself). Riding on roads, open land and town streets is the point.
- **Account-wide.** A mount tamed on one character is in the stable for all of them (DESIGN 4: cosmetic mounts
  carry over). The taming quest itself can be played again on another character for its story, but pays only once.
- **Speed meals:** the Trail meal's speed and a mount's do not add together; the larger one counts.

## 5. Getting the first mount: "The First Saddle"

Given by Stablehand Wyn in Highrest's stable, to anyone who has reached Floor 2, once Floor 2 is open.

1. **The halter.** Wyn sends you to Highrest's ropemaker for a halter (a few coins and a coil of rope).
2. **Find the herd.** Wyn names the herd for the week: one of the Fell Pony herds on the Downs (a fourth herd
   animal, new for this design, grazing with the roe and wethers). The Journal marks the meadow.
3. **Gentle it.** Floor 2's twist is that a herd bolts when one of it is hurt. Taming turns that round: you must
   *not* frighten it. Walk up (no monster near you, no weapon swing within sight), offer oat cake, and stand by it.
   It takes three offerings, about a minute apart. If anything is hit nearby, or you rush it, the herd bolts and you
   find it again at its next meadow with your progress kept. There is no dice roll: three calm offerings always work.
4. **Lead it home.** It follows you back to Highrest on the halter. Monsters on the road will spook it (it stops
   and waits until you have dealt with them), so the walk back uses the roads and their lamps.
5. **The saddle.** Wyn saddles it, the stable's doors open for you, and you ride out.

Reward: the Fell Pony (three coats; the herd you gentled decides which), the title *Rider of the Downs*, and Wyn
starts selling oat cake. No experience worth mentioning, no gear.

## 6. More mounts on Floor 2 (looks only)

| Mount | How | Why it is there |
|---|---|---|
| Fell Pony (three coats) | The First Saddle | everybody's first |
| Horned Grazer yearling | Gentle one at the edge of a grazer ground with salt from the Bone Mesas (five offerings; the adults near it must be dealt with first) | shows you hunt the Shelf |
| Hornwater Steer | Reed bundles gathered at the lake's fishing spots; it only comes to drink at dusk (HL12's evening hour) | ties riding to fishing and the evening |
| Chime Hart (rare) | One of Floor 2's twelve secrets leads to it; it lets itself be gentled only by someone who has rung the bone chime | says "I found the secrets" |
| Crowned Calf (rare) | A small chance of a calf following you out of the Crowned Aurochs' hall, shared by the whole party's rolls with a limit on bad luck | says "I beat the floor boss, more than once" |

Five on Floor 2, three of them for anyone with patience. Each later floor adds its own when it opens. Hearthgate
gets none of its own: Stablemaster Odell stables and shows the ones you bring down, which is what fills Floor 1's
streets with riders.

**Firsts stay cosmetic:** the first rider on the server gets a title and a line on the first-clears stone. Nothing
else.

## 7. The stables

- **Highrest Stable** opens (it is built and shut today). Wyn: the quest, oat cake and salt, a board listing every
  Floor 2 mount with a hint for each you do not have, and your mounts standing in the stalls when you walk in.
- **Hearthgate's stable** opens too. Odell's errand for the title *Stablehand of Hearthgate* stays as it is; his
  talk changes to the open stable, and he points new players up the tower.
- **The day it opens:** a server-wide line when the Axe-Lord first falls ("...and on the Highlands, they say, a
  beast has let a rider up"), and both keepers' lines change. Riding itself needs a character on Floor 2: you tame
  there. That is the "hurry up" Jay asked for.

## 8. Art (the biggest part of the work)

- **Each mount is our own animal**, made with the Blender pipeline on the four-legged model, compared with the
  closest Tibia mount for size and walk only, obviously different in colours and one signature feature each
  (`art/QUADRUPED_RULES.md`, `art/DETAIL_RULES.md`). Five mounts, the pony in three coats.
- **Every class look needs a riding pose.** A rider sits: legs apart, hands on the reins, the approved head
  unchanged. That is a new set of frames for each of the four classes, both looks, with their addons, in four
  directions. Without it the client draws the walking figure standing on the animal (an anti-goal). This is done one
  class at a time on the approved outfits, never a rebuild of them, and each goes to Jay like any other art.
- Order: the Fell Pony and the Vanguard's riding pose first, shown to Jay together as one mounted figure with its
  walk loop, on plain grey and then in the client. The rest only after he approves that pair.

## 9. How it is checked

- A fresh character plays The First Saddle from Wyn to riding out, in the real client (the roadmap's "Done when").
- Scripted checks on the test copy: hit while mounted puts you on foot; no mounting for ten seconds after a blow;
  no riding underground or in the labyrinth; a mount tamed on one character is there on a second; every mount gives
  the same speed (`tools/balance.py --check` gets a rule for it).
- The night testers learn the quest (`tools/nightrun/`), with a coverage line, before it counts as finished.
- Exploit review: herd-bolt griefing (another player spooking your pony on purpose only costs you a walk to the next
  meadow, never progress), mount-and-run from monsters (not possible: the ten-second rule), leading a spooked pony
  to pull monsters onto others (it stops, it never runs through packs).

## 10. Left to the builder

The exact speed number (start at ten levels' worth and measure the Highrest to Pass ride against walking), the
oat cake and salt prices (`tools/economy_floor2.py`), the bad-luck limit for the Crowned Calf, the pony herds'
meadows, and the wording of every line.

## 11. Questions for Jay

1. Is the taming right: patience and calm, no killing, no dice (section 5)?
2. Five mounts on Floor 2, three for everyone and two rare (section 6): enough, too many?
3. No riding underground or in the Spire (section 4): agreed, or should caves allow it?
