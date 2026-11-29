# Housing: the full ladder, portals and prices (design, 2026-11-28)

Written from the talk with Jay on 2026-11-28 (history and research: `2026-11-28-spire-manor-ideas.md`). Lines marked **(Jay)** are his decisions and are quoted. Everything else is Claude's call, Jay can veto. Floor 1 is built first; Floors 2-10 follow this design when Jay opens them.

The rule every paid perk follows stays as DESIGN 7.6: **space, comfort, convenience and show; never damage, defence, experience, loot, skill speed, or a way out of a fight.**

## 1. The ladder (every town)

**(Jay)** "we should build a tiered house system that gets slightly more expensive but increase in feature and quality as it goes along"; "make another paid for house that is still decent for a range of prices from 10$-50 per house. it wouldnt be a spire manor to any degree, but a good sized house varying in 1-3 stories"; "regular houses that are big medium and small that are acquired by good old in game cash. there should also be a few mansions that go for in game cash to keep things fair. but they dont have any special features except maybe a bank in the big expensive ones."

| Tier | Per town | Paid with | What it is |
|---|---|---|---|
| Spire Manor | 1 | Spire Coins | The trophy. Full feature set (section 3). Grander on each floor. |
| Estate | about 6 (three grades) | Spire Coins | 1, 2 or 3 storeys, furnished, 2 to 4 portals. No manor features. |
| Gold mansion | 2 or 3 | gold | Big, 2 storeys. No special features; the dearest one has a banker. |
| House | the rest | gold | Small, medium, big (the six plans in `maps/house_plans.py`). |

- Paid houses are at most about one lot in five of a town, and stand in their own quarter (Hearthgate: Manor Lane and Garden Row beside the manor).
- "Estate" is a working name.

## 2. Portals

**(Jay)** "all house can get a single teleport ... estates get 2-4 portals, and the manors get 6-9 portals." "gold houses get no free relocations. they have to use pay from the start. in the beginning make it a small fee and by change 3-4 it should really start to hurt the pocket. they do get a free relocation upon a new floor opening." "i think estates and manors should be able to set their portals to floors above. otherwise upon a new floor opening, all housing on the prior floor will be rendered useless."

| Tier | Portals | Free moves per portal, per season | Where it can point |
|---|---|---|---|
| House, gold mansion | 1 | none (pay from the first move) | any open floor the character has reached (assumed, Q116) |
| Estate | 2, 3 or 4 by grade | 2, then pay | any open floor the character has reached |
| Spire Manor | 6 on Floor 1, +1 every third floor, 9 on Floor 10 | 2, then pay | any open floor the character has reached |

- Setting a portal the first time is free for everyone. A "move" is pointing it somewhere new.
- Every portal gets one free move each time a new floor opens (it does not add up if unused).
- **Paid moves** cost a share of the hunting income of the floor the house stands on (`data/balance_floors.csv`, `gold_h`), counted per portal and reset each season:

| Paid move | Cost | Floor 1 | Floor 2 |
|---|---|---|---|
| 1st | 15 minutes of income | 550 | 2,750 |
| 2nd | 45 minutes | 1,700 | 8,250 |
| 3rd | 3 hours | 6,700 | 33,000 |
| 4th | 8 hours | 17,900 | 88,000 |
| 5th and later | 15 hours | 33,500 | 165,000 |

- The gold is destroyed (a gold sink). There is never a hard lock.
- This replaces DESIGN 7.5's "changed 3 times per character per season".
- **Limits (all tiers):** a portal only points where its owner has stood (you set it by standing there, as today); never boss rooms, secret interiors, Deadzones, the tutorial, party caves, or within 20 tiles of a floor boss door; never usable in a fight. A guest can only use a portal to a floor and ground that guest has unlocked.
- **Guests who may use the portals:** house 2, gold mansion 4, estate 4, manor 10. This stops one owner becoming a free taxi for a whole guild.
- **Manor only:** a free recall from any hunting-ground gate back to the manor (3 seconds standing still, never in a fight).

## 3. What each tier has

| Feature | House | Gold mansion | Estate | Spire Manor |
|---|---|---|---|---|
| Bed, fixed furniture, storage | yes | yes | yes, fully furnished | yes, fully furnished |
| Portals | 1 | 1 | 2-4 | 6-9 |
| Training dummy (town rate) | - | 1 | 1 | 3 |
| Mannequins | 1 | 3 | 3 | 10 |
| Trophy stands | 2 | 6 | 6 | a gallery |
| Kitchen (cook at home), garden, fish pond | - | garden | kitchen, garden | all three |
| Banker | - | in the dearest only **(Jay)** | - | Steward (bank) |
| Supplies and loot NPC (town prices) | - | - | - | Housekeeper |
| Private depot and mailbox | - | - | mailbox | both |
| Summoning Circle (private boss) | - | with Boss Sigils (DESIGN 7.5) | with Boss Sigils | no sigil needed |
| Open House | 2 h once a day | 2 h once a day | 4 h once a day | 6 h twice a day |
| Fortune Hall | license costs gold | license costs gold | license costs gold | free |
| Rent | weekly gold | weekly gold | none | none |
| Title | - | - | - | "Keeper of Spire Manor", kept for good |
| `!tour` while unsold | - | - | yes | yes |

**Private boss room, the fairness rule:** a kill in any house's Summoning Circle uses the same per-character cooldown as that boss in the open world. Nobody gets more kills than a diligent free player; the house buys a guaranteed, unstolen fight. No world-first credit.

**`!tour` (Jay):** "when a player walks up to the fence they will be stopped by a message telling them to type !tour. they will be accepted in for a 5 minute window." For any unsold manor or estate: the gate stops non-owners with that message; `!tour` lets the player in for 5 minutes (signs at each feature say what it does and the price), then puts them back at the gate. Nothing inside can be used or taken on a tour. Once sold, the gate admits the owner and guests, and Open House admits everyone.

**The manor grows with its floor:** every manor has the core set above. Higher floors add size and grounds, portals, and one signature feature per band:
- Floors 1-3: the core set (Floor 2-3 add a larger kitchen garden and a guest wing).
- Floors 4-6: a booked private hunting ground: the owner picks which of that floor's monsters fill it each week; normal experience and loot; 2 hours a day shared by owner and guests; the same 2 hours on every floor above.
- Floors 7-9: a host hall with a duelling arena and a stage, for owner-run events listed on every town's board.
- Floor 10: the crown manor: a statue of the owner in every town.
- The private hunting ground is not part of Floor 1's manor. It is designed here so the ladder is known, and gets its own question before it is built.

## 4. Owning, moving and seasons

- **One gold house per character** (as today). **One paid house per account** (an estate or a manor), shared by every character on the account. A character may hold both a gold house and the account's paid house.
- **Trade up:** the owner of a paid house pays only the difference to move to a dearer one; the old house goes back on sale with its `!tour`. Moving to a same-price estate on a newly opened floor is free, once per floor opening.
- **No selling paid houses between players** (it would be real-money trading). They can only be traded up or handed back.
- **Seasons:** gold houses reset with the season. A paid house stays with the account. At the reset, everything in a paid house that was not bought in the Spire Shop is wiped like the rest of the world (gold, gear, loot), so a paid house is never a vault across seasons.
- **Quiet owners:** if no character on the account logs in for 60 days, the paid house goes back on sale and the account gets a deed for a house of the same grade, usable when one is free. Scarce houses never sit dark.
- **Refund:** within 72 hours of buying, the owner can hand a paid house back for all its coins, once per account per season.
- **On sale:** each floor's manor and estates go on sale 24 hours after the floor opens, at an announced hour, so no time zone misses it. Fixed price, first come. The boss-killers' 1-hour head start (DESIGN 7.4) stays for gold houses only.
- **Show:** the manor gate carries the owner's name; a plaque in the estates' street lists their owners; the website lists manor owners; owners of a manor get a banner in their colours and that season's owner-only outfit.

## 5. Prices

### Real money (Spire Coins)
Assumed rate: **100 Spire Coins = $1** (today's placeholder catalogue already fits it: the manor at 5,000 coins is $50, an outfit at 400 is $4). Jay picks the real rate with the payment system (roadmap 7.3).

**Spire Manor (Jay: Floor 1 "$50-60", Floor 2 "$75-100", "continues to increase"):**

| Floor | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|---|
| Price | $55 | $85 | $110 | $135 | $160 | $190 | $220 | $260 | $300 | $375 |
| Coins | 5,500 | 8,500 | 11,000 | 13,500 | 16,000 | 19,000 | 22,000 | 26,000 | 30,000 | 37,500 |

**Estates (Jay: "$10-50"), the same on every floor** (their portals reach every floor, so a new floor's estate is newer, not stronger):

| Grade | Storeys | Portals | Price | Per town |
|---|---|---|---|---|
| Garden estate | 1 | 2 | $15 | 3 |
| Town estate | 2 | 3 | $30 | 2 |
| Grand estate | 3 | 4 | $50 | 1 |

If every paid house on all ten floors sold, housing would bring in about $3,400 a season (manors about $1,900, estates about $1,550). It is the trophy line; outfits, mounts and furniture carry the volume.

### Gold
Prices follow each floor's hunting income after supplies (`gold_h - supplies_h` in `data/balance_floors.csv`), which `tools/balance.py` already uses to price a typical house at about 8 hours. The grades:

| Grade | To buy | Weekly rent |
|---|---|---|
| Small house | 4 hours | 30 minutes |
| Medium house | 8 hours | 1 hour |
| Big house | 16 hours | 2 hours |
| Gold mansion | 80 hours | 6 hours |
| Grand gold mansion (banker) | 150 hours | 10 hours |

| Example | Floor 1 | Floor 2 | Floor 10 |
|---|---|---|---|
| Income after supplies, per hour | 1,750 | 9,700 | 41,000 |
| Small / medium / big to buy | Floor 1 keeps today's 1,000 gold a tile (about 15k / 31k / 60k) | 39k / 78k / 155k | 165k / 330k / 660k |
| Gold mansion to buy / rent | 140k / 10.5k | 780k / 58k | 3.3M / 245k |
| Grand gold mansion to buy / rent | 260k / 17.5k | 1.45M / 97k | 6.2M / 410k |

- A gold mansion is meant for a rich player or a group of friends pooling gold; on Floor 1 it is a late goal.
- Rent is the steady gold sink; paid houses have none.
- Portal move fees: section 2. A Fortune Hall license: 8 hours of the floor's income.

## 6. Holes this design closes

1. Portals to higher floors could skip the climb: a portal only points where its owner has stood, and guests need the place unlocked.
2. One owner as a guild's free taxi: guest limits per tier.
3. A paid house as a vault across seasons: non-shop contents wipe with the season.
4. Scarce paid houses going dark: the 60-day rule.
5. More boss loot for payers: shared cooldown.
6. A Floor 1 manor with portals to anywhere would make higher manors pointless: higher manors add size, portals and a signature feature, and trade-up costs only the difference.
7. Real-money trading: no player-to-player sale of paid houses.
8. Buyer's remorse: `!tour`, the 72-hour refund, trade-up credit, never a locked portal.
9. A town that feels paywalled: paid houses capped at about one in five, and gold mansions exist.

## 7. More ideas for houses in general (not decided, not in the first build)

- **`!home`:** every house owner can return to their front door from any town, once an hour, never in a fight.
- **Sleep in your bed:** logging out in your own bed trains like the town statues (same rate), so a house replaces the walk to the Training Yard.
- **Shop shelf:** during Open House, owners sell items from a shelf at their own prices. Houses on busy streets become worth more.
- **Guestbook and house sign:** visitors sign; the owner names the house.
- **Neighbourhood board:** each street lists its owners and tonight's Open Houses.

## 8. Bringing the paid houses to life (Jay, 2026-11-28, after seeing the first build)

**(Jay)** "i want to use the blue portal instead. i relate that style portal to a boss teleport." "i think the estates and manors should have custom items. they should have life to them. so maybe a custom statue, rug, maybeee floor? ... some other things to try to visually bring the houses to life and make them more desireable. starting with the donation houses. once everything is approved there and we get styling right, then we will shift to the in game gold houses." "im open to any suggestions you have to help spice them up and make them feel more homely and lively."

- **Portals are blue** in every house. The pink style is kept for boss teleports only.
- **Order of work:** paid houses first (estates, then the manor). Gold houses and gold mansions wait until Jay approves the paid houses' style.

**What makes a room feel lived in (Claude's call):** something that moves, something that glows, something soft underfoot, something personal on the walls, and something growing. Every paid house gets all five.

**The first custom set (new art, made with the item pipeline, never a Tibia look-alike; a review sheet goes to Jay before anything is placed):**

| Piece | What it is | Where |
|---|---|---|
| Hearth | A stone fireplace with a moving fire and a warm glow at night | every estate and the manor |
| Spire rug | A woven rug with the tower-and-ring pattern, three colourways (one per estate grade), laid in pieces to any size | every paid house |
| Keeper's statue | A robed figure holding a small tower, not a warrior or a beast | Grand Estate garden, manor forecourt |
| Inlaid floor | Two custom floors: a honey parquet with a dark border (estates) and a pale stone with a gold ring inlay (manor hall) | paid houses only |
| Ring chandelier | A hanging ring of candles, lit | Town and Grand Estates, manor |
| House plate | A carved name plate by the door showing the house's and owner's name | every paid house |
| Songbird stand | A perch with a small bird that hops and turns | Grand Estate, manor |
| House cat | A cat that wanders the owner's rooms (made with the creature pipeline; harmless, can't be attacked) | Grand Estate and manor |

Custom floors are the least certain piece: the first step is one test tile shown in the real client. If floors can't be done cleanly, the rug and the border carry the look.

**Dressed with ordinary Tibia things as well** (these keep their Tibia items): a laid dining table with food, bookcases, wall paintings and tapestries, potted plants and window boxes, candles and wall lamps on north and west walls, a made bed with a chest at its foot, a kitchen with a stove and shelves, a bath in the bigger houses.

**Outside:** a hedge or fence with a gate, a paved path to the door, flower beds, a bench, a bird bath or small fountain, gate lamps, and chimney smoke over houses with a hearth.

**By grade:** Garden Estate: hearth, rug, plate, a cottage garden. Town Estate: adds the parquet, chandelier and a walled garden. Grand Estate: adds the statue, the songbird and the cat. Manor: everything, the stone floor in the great hall, banners in the owner's colours, and staff who greet the owner by name.

## 9. The manor's guest houses (Jay, 2026-11-28)

**(Jay)** "i think spire manor should also include 2 full guest houses that are located on the ground. the owner of spire manor can decide to rent them out for in game money or use them as extra room and decoration."

Claude's calls on how it works (Q118):
- Two small furnished houses inside the manor's walls, each with its own door and gate path, a bed, a hearth and one portal.
- The owner chooses per guest house: **keep it** (it is part of the manor: guests on the manor's list can use it) or **let it** (`!manor let <1|2> <weekly gold>`); a let guest house is listed on the town board.
- A tenant rents it like a gold house: it counts as their one gold house, they get its one portal under the gold-house rules, and they can't enter the manor itself.
- Rent is capped at twice a big house's weekly rent on that floor; 15% of each payment is destroyed and the rest goes to the owner's bank. The cap keeps the manor from being a way to turn real money into a lot of gold.
- The owner can end a let with 7 days' notice; a tenant who misses rent gets the usual 7 days' grace. Tenancies end at the season reset.

## 10. Jay's direction after the second pass (2026-11-28, evening)

**(Jay)** "the houses look great. the only ones you have to pre-furnish are the estates and manor. from my understand there is a shop that sells house decor and its a big thing for players to decorate their house their own way. a lot of players also liter the ground in their house as their personal treasure trove." "for the mannor i would like the two guest houses to be at the entrance. make those decent sized house so the manor owner makes some money off renting them. also try to make it uniform and pretty. i know with a circular shape that can be a little difficult, but please try."

- **Gold houses and gold mansions are not pre-furnished.** They keep their rooms, a bed and the few fixed pieces they have today; the owner decorates. The planned gold-house styling pass is dropped. A gold-coin furniture seller in town must offer a good range (tables, chairs, rugs, plants, wall pieces, trophies' stands), and loose items left on a house floor must stay there.
- **Paid houses stay pre-furnished**, and their owners can still add their own things on top.
- **Guest houses move to the manor's entrance:** one on each side of the gate path, mirror images of each other, each a decent-sized house (about a big gold house: two rooms, a bed, a hearth, one portal) so the rent is worth having. The forecourt is laid out symmetrically around the path (matching hedges, lamps, flower beds), and the manor wall is squared or stepped where the town's round plaza would break the symmetry.
- Claude takes "the houses look great" as approval of the custom set's direction (Q119): the pieces go into the estates and the manor, with the cat and the chandelier refined first.
