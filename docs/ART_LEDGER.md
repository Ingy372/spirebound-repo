# The art ledger (2026-12-26)

Written by `python tools/art_ledger.py` (roadmap PL3) from the files, never by hand. "Ours" means drawn by us and listed in `art/APPROVED.txt`; a "cousin" wears another of our creatures' looks; a "Tibia look" is a placeholder. Rows marked *by hand* are carried from the road table of 2026-12-22 until their task makes them countable.

| Art | Pieces | Approved and in the game | Built, waiting | Sketched | Not started | Road table said | Source |
|---|---|---|---|---|---|---|---|
| Creatures, Floor 1 | 79 | 69 | 0 | 0 | 10 | 79/53/0/0/26 | counted |
| Creatures, Floor 2 | 23 | 12 | 0 | 0 | 11 | 23/8/1/0/15 | counted |
| Bosses, Floors 1 and 2 | 14 | 14 | 0 | 0 | 0 | 14/11/1/0/2 | counted |
| NPCs (every NPC file) | 135 | 69 | 0 | 0 | 66 | 79/20/0/0/59 | counted |
| Class looks | 8 | 8 | 0 | 0 | 0 | 8/8/1/0/0 | counted |
| Addons | 16 | 16 | 0 | 0 | 0 | 16/14/0/2/0 | counted |
| House set | 23 | 23 | 0 | 0 | 0 | 12/12/0/0/0 | counted |
| Armoury item icons | 164 | 164 | 0 | 0 | 0 | 9/9/0/0/0 | counted |
| Spell art for the new ladder | 37 | 0 | 0 | 0 | 37 | same | *by hand* (PL7) |
| Mounts | 7 | 1 | 3 | 2 | 1 | same | *by hand* (HL9, HL10) |
| Riders | 8 | 0 | 4 | 0 | 4 | same | *by hand* (HL17, HL18) |
| Hired companions | 3 | 0 | 0 | 0 | 3 | same | *by hand* (AI6) |
| Azhrakkar redesign (Floor 10) | 3 | 0 | 0 | 0 | 3 | same | *by hand* (QA25) |
| Money monster banner renders | 15 | 0 | 0 | 0 | 15 | same | *by hand* (N6) |
| Once-a-season monsters | 6 | 0 | 0 | 0 | 6 | same | *by hand* (AI2i2) |
| Ascended weapon icons | 12 | 0 | 0 | 0 | 12 | same | *by hand* (WA9) |
| Other custom item icons | 116 | 0 | 7 | 0 | 109 | same | *by hand* (PL6) |
| Interface pieces requested | 9 | 0 | 0 | 0 | 9 | same | *by hand* (PL8) |
| **Total (without the shop and the stock spell visuals)** | **678** | **376** | **14** | **2** | **286** | about 380 / 75 / 16 / 4 / 286 | |

**In short:** 376 of 678 pieces are ours and approved (55%); 14 wait for the lead or Jay; 286 are not started.

Why the total is larger than the road table's "about 380": that total was added by hand, and the road table's own rows add up to about 460; this ledger also counts every NPC file (not only Floors 1 and 2's), and the bosses are counted both in their floor's creatures and in their own row, as the road table did.

## Why some rows differ from the road table

- **Creatures, Floor 1:** since the road table, Floor 1's cousins and six creatures drawn on Tibia figures (the Vault Warden, Keep Warden, Duskfang, the Grey Foreman, the Drowned Warden and Patrolman Teodric, art/creatures/local_looks.json) took looks of their own.
- **Creatures, Floor 2:** the Crowned Aurochs, Sunscale, the Mesa Wyrmling and the Fell Wether went into the game in their own looks on 2026-12-25; the road table is older (and its own row adds up to 24, not 23).
- **Bosses, Floors 1 and 2:** the Crowned Aurochs went into the game in its own look on 2026-12-25, the Vault Warden and the Drowned Warden took theirs on 2026-12-26; the road table is older.
- **NPCs (every NPC file):** the road table counted 79 NPC files for Floors 1 and 2; the tool counts every file in npc/ (the town's helpers and hired staff too), and it lists cousins apart from our own looks.
- **Class looks:** the road table's 'waiting' 1 is the Arcanist's arm swing, a walk not a look: the tool counts looks.
- **Addons:** art/APPROVED.txt still lists both Arcanist addons from the first round; the road table counted the Arcanist's sash, sent back for more detail, as sketched (its redraw is on the approvals page).
- **House set:** the road table counted 12 objects by eye; the house set file holds 13 objects (47 pieces).

## Art waiting on the approvals page

- The Vanguard on the pony, facing east and south, sat properly (one picture)
- The Hornguard, drawn fresh: the skull-masked herdsman, facing east (one picture)
- The Deep Sentinel: the pillar grasped in his fist (four standing views)
- The Iron Shade: lightning and collar fire animated (films, standing and walking)
- Ironpurse: two-handed battle axe, strongbox fixed on his back (four standing views)

## Who still wears a placeholder (the lists PL4 and PL5 work from)

- **Creatures, Floor 1, Tibia look (5):** Deep Sentinel, Iron Shade, Ironpurse, Mirror Image, Twin Fang Warden
- **Creatures, Floor 1, cousin (5):** Deadeye Sorrel, Lanternless Kett, Pen Rat, The Page-Thief, Vigil-Captain Ossery
- **Creatures, Floor 2, Tibia look (4):** Grulla Fell Pony, Hornguard, Hornguard Slinger, Red Dun Fell Pony
- **Creatures, Floor 2, cousin (7):** Dun Fell Pony, Greymane, Heath Grouse, Highland Roe, Old Bellwether, Scarback, The Hive Regent
- **NPCs (every NPC file), Tibia look (59):** Banker of Bluegate, Banker of Cinderhold, Banker of Lakehold, Banker of Last Market, Banker of Reedhaven, Banker of Rimewatch, Banker of Ringhold, Banker of Rootwell, Elder of Bluegate, Elder of Cinderhold, Elder of Lakehold, Elder of Last Market, Elder of Reedhaven, Elder of Rimewatch, Elder of Ringhold, Elder of Rootwell, Lost Lamb, Merchant of Bluegate, Merchant of Cinderhold, Merchant of Lakehold, Merchant of Last Market, Merchant of Reedhaven, Merchant of Rimewatch, Merchant of Ringhold, Merchant of Rootwell, Miller Agna, Outfitter of Bluegate, Outfitter of Cinderhold, Outfitter of Lakehold, Outfitter of Last Market, Outfitter of Reedhaven, Outfitter of Rimewatch, Outfitter of Ringhold, Outfitter of Rootwell, Priest of Bluegate, Priest of Cinderhold, Priest of Lakehold, Priest of Last Market, Priest of Reedhaven, Priest of Rimewatch, Priest of Ringhold, Priest of Rootwell, Quartermaster of Bluegate, Quartermaster of Cinderhold, Quartermaster of Lakehold, Quartermaster of Last Market, Quartermaster of Reedhaven, Quartermaster of Rimewatch, Quartermaster of Ringhold, Quartermaster of Rootwell, Scout of Bluegate, Scout of Cinderhold, Scout of Lakehold, Scout of Last Market, Scout of Reedhaven, Scout of Rimewatch, Scout of Ringhold, Scout of Rootwell, taskmasters
- **NPCs (every NPC file), cousin (3):** Marmalade, Patrolman Teodric, Saffron
- **NPCs (every NPC file), look not read (4):** Hired Bard, Hired Cook, Hired Doorkeeper, Hired Gardener
