# Housing Build (Floor 1) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build the housing ladder of the 2026-11-28 design for Floor 1: estates, gold mansions, one portal system for every tier, account-owned paid houses, tier features, `!tour`, and the manor's portal room and boss room.

**Architecture:** Rules live in pure Lua functions (in-game tests call them directly); the map generator writes each house's tier and portal spots into `world_points.lua` (`HouseInfo`), so later floors only need data. Prices come from `tools/balance.py` into a generated `house_ladder.lua`. Real-character checks run through `tools/loadtest.py review --only HS` with a dev-only `/hs` command.

**Tech Stack:** Canary 3.6.1 Lua datapack, Python map generator (`tools/mapgen.py`, `maps/*.py`), `tools/balance.py`.

**Spec:** `docs/superpowers/specs/2026-11-28-housing-design.md` (assumptions: QUESTIONS.md Q116).

## Global Constraints

- Paid perks: "space, comfort, convenience and show; never damage, defence, experience, loot, skill speed, or a way out of a fight."
- Floor 1 only on the map; code reads per-floor data so Floors 2-10 need only data.
- Floor 1 ordinary houses keep 1,000 gold a tile.
- Coins: manor F1 5,500; estates 1,500 / 3,000 / 5,000; `SpireShop.ENABLED` unchanged.
- Portal counts: house 1, gold mansion 1, estates 2/3/4, F1 manor 6. Free moves per portal per season: gold 0, estate/manor 2. First setting free. Paid ladder: 15 min, 45 min, 3 h, 8 h, 15 h of the floor's `gold_h`, gold destroyed. One free move per portal per floor opening (not cumulative).
- Guests on portals: house 2, gold mansion 4, estate 4, manor 10; guests only to floors they have reached.
- Gold grades (hours of `gold_h - supplies_h`): small 4 / rent 0.5, medium 8 / 1, big 16 / 2, mansion 80 / 6, grand mansion 150 / 10. Fortune Hall license 8 h of `gold_h` (manor free).
- Rounding: fees and license to 50 below 10,000, else 100; buy/rent prices to 500 below 100k, 10k below 1M, else 50k (reproduces the spec's tables).
- Names: original only; `python tools/check_names.py` zero before each commit. No CipSoft files, no secrets.

## Review Focus

- A guest beyond the tier's limit steps on a portal: refused with a message naming the limit (test in Task 3).
- Setting a portal while in a fight, on a boss room, near a boss door, in a house: refused, no fee charged (Task 3).
- Owner can't pay a move fee: refused, portal unchanged, no counter bump (Task 3).
- A second character of the paying account logs in after a season wipe: gets the house back, house empty except fixed furniture (Task 4).
- A tour visitor still inside when the house sells or time runs out: put back at the entry (Task 7).

---

### Task 1: Rulebook and roadmap
**Files:** Modify `DESIGN.md` 7.3, 7.5 (House Portal, Summoning Circle rows), 7.6; append tasks HB1-HB8 to `ROADMAP.md` (Floor 1 phase); append Q117 (map placement) to `QUESTIONS.md`.
- [ ] Rewrite the sections, quoting Jay's spec lines; mark the rest "(Claude's call, Jay can veto)".
- [ ] Commit `Write the housing ladder into the rulebook and the roadmap`, push.

### Task 2: Prices
**Files:** Modify `tools/balance.py` (new `house_ladder(rows)`; writes `server/data-spirebound/lib/spirebound/house_ladder.lua` and a "Housing ladder" table in `BALANCE.md`; `--check` fails if any fee/price is not rising along the ladder or across floors); Modify `lib/spirebound/shop.lua` (manor 5,500; `estate_garden` 1,500, `estate_town` 3,000, `estate_grand` 5,000; `kind="house"` entries carry `grade`).
**Produces:** `SpireLadder.FEES[floor] = {5 numbers}`, `SpireLadder.GRADES[floor][grade] = {buy=, rent=}` for grades small/medium/big/mansion/grand_mansion, `SpireLadder.LICENSE[floor]`.
- [ ] Test (in `scripts/spirebound/tests/test_housing.lua`): `SpireLadder.FEES[1]` == `{550,1700,6700,17900,33500}`; `GRADES[1].mansion` == `{buy=140000, rent=10500}`; `GRADES[1].grand_mansion` == `{buy=260000, rent=17500}`; `SpireShop.get("spire_manor").price == 5500`.
- [ ] Implement, run `python tools/balance.py` and `--check`, commit `Price the housing ladder in gold and Spire Coins`.

### Task 3: Portal system
**Files:** Create `lib/spirebound/house_portals.lua` (pure rules), `scripts/spirebound/house_portals.lua` (`!portal`, stepping on portal tiles); remove old `!portal` from `scripts/spirebound/houses.lua`; remove the Waystone from `manor.lua` (lib + scripts), add `!manor recall`.
**Interfaces (produces):**
- `SpirePortals.tierOf(houseId) -> "house"|"mansion"|"grand_mansion"|"estate_garden"|"estate_town"|"estate_grand"|"manor"` (from `HouseInfo`, default "house").
- `SpirePortals.count(tier, floor)`, `freeMoves(tier)`, `guestLimit(tier)`.
- `SpirePortals.moveCost(rec, i, tier, floor, latestOpening) -> cost, kind` where kind is "first"|"free"|"opening"|"paid"; `rec = {season=, t={[i]={x,y,z}}, free={}, paid={}, opening={}}`.
- `SpirePortals.targetAllowed(a) -> ok, why` with a = {zone, nearBoss, secret, house, labyrinth, tutorial, partyCave, inFight}.
- `SpirePortals.mayUse(a) -> ok, why` with a = {isOwner, guestRank, limit, inFight, reached}.
- Store: `kv.scoped("spirebound-portals"):get(houseId)`; season-stamped counters reset when `rec.season ~= SpireSeason.current()`.
- `SpireManor.recallCheck(a)` with a = {isOwner, nearGate, inFight, moved}.
- [ ] Tests (pure): ladder per tier; ban list; guest limit; fee charged only on success.
- [ ] Commit `One portal system for every house tier` and push.

### Task 4: Ownership
**Files:** Create `lib/spirebound/paid_houses.lua` (account registry `kv "spirebound-paid"` house name -> {account, price, boughtAt, season}; account record `kv account.<id>.spirebound-paidhouse`), `scripts/spirebound/paid_houses.lua` (login re-assign + subowner list of the account's characters, 60-day sweep, `!house refund`, plaque/gate sign refresh); Modify `scripts/spirebound/shop.lua` (estates, trade-up, deed), `core-overrides/.../buy_house.lua` (only gold houses count for "one house"; mansion prices from `SpireLadder`), block Canary's house sale/transfer for paid houses.
**Interfaces:** `SpirePaid.buyCheck(a)`, `SpirePaid.refundCheck(rec, now, refundSeason, season)`, `SpirePaid.tradeUpCost(oldPrice, newPrice)`, `SpirePaid.quiet(lastLogin, now)`.
- [ ] Pure tests; commit `Paid houses belong to the account and survive the season reset`.

### Task 5: Map
**Files:** Create `maps/estates.py` (estate and mansion builders with portal spots, fixtures, mailbox, dummy, signs); Modify `maps/hearthgate_plan.py` (Spire Gardens -> two garden estates; Garden Row lot -> town estate; Manor Lane extended over the old Coach Yard -> garden, town, grand estates; Coach Yard moves to Southgate Row 3 + pocket garden; Crown Row lots merged into two gold mansions), `maps/hearthgate.py`, `maps/manor.py` (roof portal room of six, basement boss room), `tools/mapgen.py` (`HouseInfo` into world_points.lua).
- [ ] Render each changed area to `docs/previews/housing_*.png`, check corners; clear `tile_store` for moved houses before restarting.
- [ ] Commit `Build the estates, gold mansions and the manor's portal and boss rooms`.

### Task 6: Features by tier
**Files:** Modify `scripts/spirebound/houses.lua` (Open House lengths, Summoning Circle by tier with shared 20-hour boss lock, licence price), `house_fixtures.lua` (mannequins 1/3/3/10, trophy stands 2/6/6/all, pond manor only); Create banker NPC for the grand mansion.
- [ ] Commit `Give each house tier its features`.

### Task 7: `!tour`
**Files:** Create `scripts/spirebound/house_tour.lua` (entry step message, `!tour`, 5-minute timer, put back on sale/expiry, blocks moving/using).
- [ ] Commit `Let players tour unsold estates and the manor`.

### Task 8: Show, tests, live restart
- [ ] Manor gate sign shows owner; estates plaque lists owners.
- [ ] `HS*` loadtest cases (real characters) for each Done-when; boot test; tick roadmap; PROGRESS entries; restart live server once.
