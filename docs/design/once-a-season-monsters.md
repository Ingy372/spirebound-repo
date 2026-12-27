# The six once-a-season monsters (roadmap AI2i2; Jay's Q125: "yes to all your recommendation")

Written 2026-12-23 by the beta-dress session for Jay's yes (QUESTIONS.md Q187). No monster files, art or scripts exist yet;
this page only says what each would be.

## The rules they share (from Q125, already decided)
- Six monsters for Floor 1, one for each level band. Each has its own look, one signature attack and a drop nobody can get anywhere else.
- **Once a season, for the whole server:** the Arbiter sends each one at most once a season, and only to a climber hunting alone.
- **It leaves:** if it isn't killed within 10 minutes, it walks off and is gone until next season. Nobody else will see that one this season.

## What I add (my call, Jay can veto)
- **Who is chosen:** a climber whose level is inside the monster's band, alone on that monster's ground for at least ten minutes: no party, nobody else on the ground, and no hired companions. Before it appears, the Arbiter says one line to that player only ("Recorded: one climber, alone. Something you will not see again is coming.").
- **When:** each has its own hour of the day (server time), so players start to talk about "the morning heron". The Arbiter waits for a lone climber during that hour. Days pass between appearances, so the six are spread across the season, not crowded into its first week.
- **How hard:** about five times the band's toughest ordinary monster. A well-geared climber at the top of the band wins it alone; one at the bottom of the band probably loses it.
- **What it gives:** about ten minutes' worth of that band's hunting in experience, a handful of gold, and its drop every time (it only comes once).
  - The drop is bound to the killer, carries their name and the season ("Taken by Mira, Season 1"), and gives no power: a trophy for the house's trophy stand and a title.
  - That keeps your "no bullying" pillar: nobody gains strength from being in the right place.
- **Afterwards:** the Spire Chronicle and the website name who found and who felled each one, or that it walked away.

## Now four (Jay, 2026-12-27)
Jay scrapped two of them after three tries at their look: "scrap these ideas. i dont like it" (Thimble and Mattock, struck out below). The other four stay. So nobody from level 10 up is left out, the Heron King's band becomes 10 to 20 and his strength follows the climber's level (Claude's call, Jay can veto).

## The six

| Band | Monster (working name) | Where and when | What it is | Signature attack | Its drop |
|---|---|---|---|---|---|
| ~~6-11~~ | ~~**Thimble, the Hedge Queen**~~ (scrapped by Jay) | Waspgrass Fields or Sproutling Glade, 10:00 to 12:00 | A hedgehog the size of a pony, a silver thimble worn as a crown | **Thornball:** curls up and rolls down a straight line. While curled, anyone who hits it in melee takes its thorns back. | **Thimble's Crown** (a tiny silver crown for the trophy stand), title *Thimblesworn* |
| ~~11-16~~ | ~~**Mattock, the Old Digger**~~ (scrapped by Jay) | Burrow Hills, 14:00 to 16:00 | A grey-muzzled badger with iron claws and a miner's lamp tangled in its fur | **Undermine:** dives into the earth and comes up under you, knocking you back and stunning you for a moment. A crack in the ground shows where it will come up. | **Mattock's Lamp** (a dented miner's lamp that gives off light on the trophy stand), title *Badger-Bitten* |
| 10-20 | **The Heron King** | Reedmarsh at dawn, 06:00 to 08:00 | A tall grey heron in a crown of reeds, standing in the shallows | **Pinning Beak:** a spear-strike that holds you in place for two seconds, then a wing-beat that pushes everyone nearby back into the water | **The Heron King's Crest** (a plume of grey feathers), title *Reedcrowned* |
| 19-24 | **The Glass Fox** | Shard Fields at night, 22:00 to 00:00 | A fox grown out of shard crystal, light moving inside it | **Three Foxes:** splits into three. Two are glass copies that break at one hit, and only the real one leaves tracks of light. | **The Glass Fox** (a small glowing crystal figure), title *Fox-Finder* |
| 24-30 | **The Walking Cairn** | The Old Quarry, 17:00 to 19:00 | A pile of quarry stones that stands up, with a cracked foreman's lantern for a heart | **Rockfall:** throws a ring of boulders around you. The rubble blocks those tiles for twenty seconds, so you fight in a smaller and smaller ring. | **A Cairnstone** (a small cairn for the trophy stand that gains one stone for every season you keep it), title *Cairnbreaker* |
| 30-35 | **The Unrelieved Watchman** | The Fallen Bastion's walls at midnight, 23:00 to 01:00 | A ghost guard still on his last watch, his lantern long out | **The Lonely Watch:** a cold fog that cuts healing by a third while you stand in it. If a second player comes within seven tiles, he lowers his halberd and fades: he fights only one. | **The Watchman's Horn** (blows a long, low call to everyone nearby, once a day), title *Relieved the Watch* |

## Building it (after Jay's yes)
- **Art:** each look starts as three rough sketches to Jay (south and east), and only his pick is finished, through the art tools and the lead. They are new creatures, each beside its closest Tibia look: a hedgehog, a badger, a bird, a fox, a stone golem, a ghost.
- **Code:**
  - one monster file each, made by the monster generator;
  - the Arbiter's "lone climber" moment (`arbiter_moments.lua`), with a once-a-season record per monster that the season wipe clears;
  - the trophies on the trophy stand;
  - the six titles.
- **Testing:** a test hunter meets each one on a test copy. A second test checks it can't come twice in a season, and that it walks off after ten minutes.
