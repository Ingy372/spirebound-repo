# Measured hunting: casters_l15_b

Game: commit 8b594b9e, measured 2026-12-27 06:40. Chosen cells: each class hunted the named ground alone for about 15.0 minutes from the ground's gate, on the night server (`night.py measure --cells`).

| Class | Ground | Level | Experience/hour | Kills/hour | Deaths | Mana potions/hour | Health potions/hour | Spells cast |
|---|---|---|---|---|---|---|---|---|
| Mystic | Wolf Copse | 15 | 92569 | 592 | 0 | 76 | 0 | frost strike 160, mist veil 5 |
| Arcanist | The Bramble Run | 15 | 98711 | 348 | 0 | 82 | 0 | ember strike 71, fireburst wave 19, cinder burst 13, mana ward 6 |
| Arcanist | Burrow Hills | 15 | 72531 | 316 | 0 | 111 | 0 | ember strike 60, cinder burst 19, fireburst wave 18, mana ward 6 |
| Mystic | The Bramble Run | 15 | 72372 | 400 | 0 | 36 | 0 | frost strike 115, mist veil 5 |
| Mystic | Burrow Hills | 15 | 49465 | 324 | 0 | 91 | 0 | frost strike 96, mist veil 6, dewfall 1 |
| Arcanist | Wolf Copse | 15 | 120248 | 504 | 0 | 120 | 0 | ember strike 91, fireburst wave 22, cinder burst 19, mana ward 5 |

Read back from the client logs in the same way as grounds_l15.md (dropped gold less potions; Arcanist 7 and Mystic 6 extra mana a second):

```
ground           class     min kills/h xp/h coins/h items/h dropped/h manapots/h potcost/h left/h
bramble_run      arcanist   18    323  89888   2234   1874    4109      71     3993     115  {'meadow wolf': 55, 'thornsnap': 36, 'grey alpha': 4}
bramble_run      mystic     17    421  74682   2682   1334    4016      31     1756    2261  {'meadow wolf': 81, 'thornsnap': 36, 'grey alpha': 4}
burrow_hills     arcanist   16    314  72052   2926    819    3745     105     5860   -2115  {'burrow mole': 63, 'meadow wolf': 21}
burrow_hills     mystic     16    325  49627   3282    820    4102      87     4864    -763  {'burrow mole': 63, 'meadow wolf': 23}
wolf_copse       arcanist   17    645 162720   3082   1562    4644     147     8228   -3584  {'meadow wolf': 157, 'bristle boar': 17, 'moonhowl': 6}
wolf_copse       mystic     17    754 123496   3395   2115    5510     105     5862    -352  {'meadow wolf': 191, 'bristle boar': 19, 'moonhowl': 6}
no price: [('health potion', 12), ('health potions', 8), ('rough hearth shard', 8), ('platinum coin', 4), ('cut hearth shard', 4), ('poor wand of dragonbreath', 3), ('flawless hearth shard', 3), ('poor katana', 3), ('poor bone club', 2), ('average reedroot rod', 2), ('poor elvish bow', 2), ('poor battle hammer', 1)]

class    ground            spells/h shieldhits/h hploss/h potions/h mana/kill:cast shield
arcanist bramble_run         12207      2740         0      71          38      8
arcanist burrow_hills        13250      5524         0     105          42     18
arcanist wolf_copse          20999      7543        11     147          33     12
mystic   wolf_copse          15981      7869         3     105          21     10
mystic   bramble_run         10032      4176         0      31          24     10
mystic   burrow_hills         8026      8422        34      87          25     26
```
