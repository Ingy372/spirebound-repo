# Four classes on the same four grounds at level 15 (27 December 2026)

Night server, commit 8b48ef83 (young casters 10 mana every two seconds). One cell of about 17 minutes each, read back from the client logs by hand (the measuring tool took the end of its time for a fault and lost its own table; mended). Gold is what the monsters DROPPED at shop prices less potions drunk, per hour: these characters carried 120 potions and could not lift all the loot, which a player in ordinary kit can. Arrows are not counted. One run a cell: read the pattern, not the last digit. All were stuck for some minutes in Thornsnap Hollow but the Vanguard, so that ground's rows are weak.

```
ground           class     min kills/h xp/h coins/h items/h dropped/h manapots/h potcost/h left/h
bramble_run      vanguard   17    409  36914   2725    997    3722       0        0    3722  {'meadow wolf': 72, 'thornsnap': 38, 'grey alpha': 4}
bramble_run      ranger     17    430 115383   2738   1875    4614      31     1747    2867  {'meadow wolf': 80, 'thornsnap': 40, 'grey alpha': 4}
bramble_run      arcanist   17    349  67612   2292    940    3232      98     5478   -2247  {'meadow wolf': 60, 'thornsnap': 36, 'grey alpha': 4}
bramble_run      mystic     17    409  73166   2689   1357    4045      49     2720    1325  {'meadow wolf': 77, 'thornsnap': 37, 'grey alpha': 4}
burrow_hills     vanguard   17    343  26142   3289   1019    4309       0        0    4309  {'burrow mole': 68, 'meadow wolf': 26, 'bristle boar': 1}
burrow_hills     ranger     17    339  77294   3565    709    4275      61     3429     846  {'burrow mole': 67, 'meadow wolf': 26, 'bristle boar': 1}
burrow_hills     arcanist   17    343  68241   3281    764    4045     156     8720   -4675  {'burrow mole': 76, 'meadow wolf': 19, 'bristle boar': 2}
burrow_hills     mystic     17    341  51911   3608   1194    4803     105     5902   -1100  {'burrow mole': 70, 'meadow wolf': 26, 'bristle boar': 1}
thornsnap_hollow vanguard   17    157  17588   1319    670    1989       3      195    1794  {'thornsnap': 45}
thornsnap_hollow ranger     18    160  72897   1889    523    2412      17     1291    1121  {'thornsnap': 46, 'briar mother': 1}
thornsnap_hollow arcanist   17     91  37948   1076    266    1342      21     1177     165  {'thornsnap': 25, 'briar mother': 1}
thornsnap_hollow mystic     17    123  27471   1412    526    1938       0        0    1938  {'thornsnap': 35}
wolf_copse       vanguard   17    486  42586   2739   1994    4733       7      386    4347  {'meadow wolf': 119, 'bristle boar': 16, 'moonhowl': 6}
wolf_copse       ranger     18    647 162329   2856   2658    5514      58     3260    2253  {'meadow wolf': 167, 'bristle boar': 16, 'moonhowl': 6}
wolf_copse       arcanist   17    714 156747   3512   2596    6108     157     8815   -2708  {'meadow wolf': 179, 'bristle boar': 19, 'moonhowl': 6}
wolf_copse       mystic     17    677 112050   2981   2297    5279      94     5279       0  {'meadow wolf': 165, 'bristle boar': 23, 'moonhowl': 6}
no price: [('bolts', 38), ('health potion', 36), ('platinum coin', 15), ('health potions', 14), ('rough hearth shard', 10), ('platinum coins', 8), ('cut hearth shard', 7), ('throwing knife', 5), ('burst arrows', 4), ('fine leather armor', 3), ('poor elvish bow', 3), ('beacon ember', 3)]

class    ground            spells/h shieldhits/h hploss/h potions/h mana/kill:cast shield
arcanist bramble_run         13276      3777        80      98          38     11
arcanist thornsnap_hollow     3749      1843       287      21          41     20
arcanist burrow_hills        15041      7570        11     156          44     22
arcanist wolf_copse          23718      4772       126     157          33      7
mystic   thornsnap_hollow     3154      1055         0       0          26      9
mystic   bramble_run          9801      5236        14      49          24     13
mystic   wolf_copse          14959      6504        56      94          22     10
mystic   burrow_hills         8203      9756       116     105          24     29
ranger   wolf_copse           9658         0      6130      58          15      0
ranger   burrow_hills         9958         0      8128      61          29      0
ranger   thornsnap_hollow     4400         0      3812      17          28      0
ranger   bramble_run          7140         0      4808      31          17      0
vanguard burrow_hills         2169         0       141       0           6      0
vanguard wolf_copse           3536         0       390       7           7      0
vanguard bramble_run          2832         0        14       0           7      0
vanguard thornsnap_hollow     2443         0       544       3          16      0
```
