# The Arbiter: the AI that runs the Spire (design)

Status: first design, 2026-11-29. (2026-12-02: Jay made the name final, "the Arbiter system will be what we be calling it", and answered Q123-Q127 with "yes to all your recommendation"; the upgrade is the v2 design beside this file.) Name is temporary (Jay: "we will rename it closer to the end of it being built and
have its name match closer to its functionality"). Jay went to bed with: "begin building on the aspects your sure of.
anything your not sure on, just wait and ill assist when i wake up." The parts marked **built now** are the sure ones;
**waits for Jay** parts are in QUESTIONS.md (Q123 onward).

## 1. What Jay wants (his words)

Jay, 2026-11-29: "I want it to fully manage the server. Record what hunting grounds are popular, which are rarely
touched, player patterns, host random events based on a scale of 1-5. 1's are slight surprises where as 5's are the
entire map changing, bosses escaping from their dungeons that held them and rampaging towards town, etc. there will
also be more predictable events that happen that it will be in charge of as well. It can tell what's working with the
events, and suggest tweaks, improvements, or changes in content."

What players should feel (Jay's three moments):
1. **Noticed and rewarded:** "a player receives a rare monster in front of them because they are WAY out in the middle
   of nowhere with no one else close to them. They feel noticed by the system and rewarded."
2. **Justice:** a veteran guild that keeps killing new players gets "a kingdom that summons an incredibly tough wizard
   to come and teach the guild a lesson", or "the system creates an event to hunt down a murder guild and helps the
   community come together". "pking in itself isn't a problem, but strictly hunting noobs is."
3. **The one-time chance:** "A rare monster that's just outside your ability to kill but you know has a really good
   drop and you're not going to see the monster again. So you scramble to figure out how to defeat it and risk dying."

Who counts as new (Jay): "level 10-15 should be the end of the protected levels, or have it as level 20 but players
can opt out. also the protection level can grow as the level cap grows ... noob killing will be considered anyone
around the level cap. for floor 1 i would say anyone getting killed continuously within the first 5-7 levels."

## 2. What we borrow from the story's world-running AI (research)

The world-running AI in the anime Jay loves is the engine itself: it balances items, money and experience on its own,
patches mistakes and escalates serious ones to a human admin, writes endless quests from stories and recurring
characters, can reshape the world for everyone after a great event, creates NPCs that react like people, watches
players' state through a separate monitoring mind, hands out rare unique skills to the one player who best meets a
hidden test, and enforces the rules (warnings, then jail) without a human. Two minds check each other.

What Spirebound takes from it (our own design, our own names):
- **It watches everything and keeps a ledger** (our "ledger of every climber" voice already says this).
- **It acts through the world, not through menus:** monsters appear, events fire, the land changes.
- **It keeps the balance** but suggests changes to Jay instead of rewriting numbers itself (a live game run by
  volunteers needs a human hand on the big levers).
- **It enforces fairness:** punishes preying on the weak, never PvP itself.
- **Two minds:** the AI decides; the game's own code checks every decision against hard limits before anything
  happens (the code is the second mind, and it always wins).
- **It escalates to the admin:** anything it can't do, or any pattern it can't judge, goes to Jay in the report.

## 3. Goals, non-goals, anti-goals

Goals: the Arbiter records what players do; fires events on a 1-5 scale chosen from what it sees; makes lone
explorers feel noticed; protects new players and punishes those who prey on them; tells Jay (and Claude) what works
and what to change.

Non-goals (for now): the Arbiter never edits game numbers, map files or code by itself; it never invents items, gold
amounts, experience numbers or new monsters (it chooses among things the game already has); it never chats with
players in game (that is the wiki helper, AI1, and the info broker, AI3).

Anti-goals (a failure even if it works):
- **Feels like favouritism or a rigged game:** events must be readable ("the Arbiter noticed you because you were
  alone far out"), never "the AI likes that guild".
- **Punishes the wrong people:** justice only on clear, repeated patterns, recorded with evidence for Jay.
- **Can be farmed:** standing alone to farm "noticed" rares must not beat normal hunting (daily limits, rare odds).
- **Costs real money out of control:** hard daily spending cap; works fully without the AI (old timer).
- **Says something offensive or leaks secrets:** every line it writes passes the name checker and a word filter, or a
  fixed line is used instead.

## 4. How it is built (approach)

Approaches considered:
- **A. All inside the game server (Lua), no language model.** Cheap and predictable, but it is just a smarter timer:
  it can't write announcements, read patterns in a week of records or write Jay a report.
- **B. A helper program beside the server that asks the AI model, and the game checks and carries out its orders
  (chosen).** The game keeps the records and the hard limits; the helper reads the records every 20 minutes, asks the
  model what to do, and writes an order the game may refuse. If the helper or the AI is down, the game falls back to
  the old 3-hour timer. This is the only way the game server can use an AI service at all (Canary's scripts can't make
  web requests), and it shares the key and spending cap with the wiki helper (AI1).
- **C. The AI drives the server directly through GM commands.** Most "alive", but nothing stops a bad decision; ruled
  out by "hard limits in code, not in the prompt" (ai-roadmap.md).

So: **B**, with some fast decisions made locally in the game (the "noticed" rare must react in seconds, the helper only
sets how generous it is).

### 4.1 The pieces

```
 game server (Lua)                                   helper (Python, tools/arbiter/)
 ┌────────────────────────────┐   database tables   ┌──────────────────────────────┐
 │ Ledger: grounds, deaths,   │ ──── arbiter_* ───▶ │ reads the ledger every 20 min│
 │ PvP kills, events, online  │                     │ asks the AI model (or not)   │
 │ Director: checks + runs    │ ◀── arbiter_orders ─│ writes one order             │
 │ orders, local surprises,   │                     │ daily report for Jay         │
 │ old timer as fallback      │ ─── heartbeat ────▶ │ spend cap, dry-run mode      │
 └────────────────────────────┘                     └──────────────────────────────┘
```

- **The ledger (built now):** every minute the game counts players per hunting ground (the same rectangles as the
  crowd system) and keeps per-hour totals: player-minutes, different players, monsters killed, players killed by
  monsters. Every PvP kill is recorded with both levels, guilds, the zone and whether it was unjust. Every event the
  Arbiter runs is recorded with what happened (players who came, kills, deaths, whether the target died). Online count
  by hour of day for "player patterns". Kept 60 days, then thinned to daily totals.
- **The director (built now, levels 1-3):** the only part that changes the world. It holds the event catalogue and the
  hard limits; it carries out an order only if every limit passes, and records why it refused otherwise.
- **The helper (built now):** `tools/arbiter/arbiter.py`. Every 20 minutes: a short summary of the ledger, the
  catalogue and the limits go to the model, which answers in a fixed JSON shape (an event or "nothing", with a short
  announcement in the Arbiter's voice and its reason). The helper checks it again, then writes the order. Once a day it
  writes `reports/arbiter/<date>.md` for Jay: busiest and emptiest grounds, how each event went, PvP watch list, and
  the model's suggestions for content and tuning.
- **Dry run:** `--dry-run` (and a config switch) logs what it would do and never writes orders. It starts in dry run
  on Jay's PC until Jay has seen a day of its reports **(Claude's call, Jay can veto)**.

### 4.2 The scale (1-5) and the catalogue

| Level | Feel | Catalogue now | Limits (in code) **(Claude's call on numbers, Jay can veto)** |
|---|---|---|---|
| 1 | a small surprise for one player or spot | **Noticed** (lone hunter gets a rare roamer, below); a wandering merchant, odd weather and similar later | local; per player 1 a day; server 6 an hour |
| 2 | a ground comes alive for a while | **Frenzy** and **Fishing Frenzy** at a chosen ground | 1 running at a time; 45 min; not within 30 min of another level 2+ |
| 3 | a floor-wide happening | **Incursion** (elite packs at a ground), **Wandering Champion** | 1 every 2 hours; needs 3+ players online |
| 4 | the server talks about it for a day | waits for Jay: e.g. a held boss breaks out and walks a road toward town; a guild punished by the wizard | 1 a day; needs 6+ online; 10 min warning |
| 5 | the world changes | waits for Jay: e.g. a part of the map changes for a week | 1 a week at most; Jay approves each one (Q124) |

Never: in towns, in boss rooms, the tutorial, party caves while a party is inside, or aimed at one player by name (the
justice events are aimed at a guild's behaviour, see 4.4). The old 3-hour timer only runs while the Arbiter is offline.

### 4.3 "Noticed": the lone explorer's rare (Jay's moment 1, built now)

Every minute the game looks for a player who is (all of): outside town and outside the starter (Guarded) grounds, at
least 40 tiles from every other player, has been that alone for 10 minutes, has fought a monster in the last 5 minutes
(so standing still AFK doesn't count), level 8 or more, and hasn't been noticed today. Each such minute has a small
chance (start 4%, so on average about 25 minutes of real lone exploring) of the Arbiter sending a rare roamer a few
tiles away, picked for the player's level: the roamer whose levels reach a little above the player's (Jay's moment
3: "just outside your ability"). The player gets a private line in the Arbiter's voice ("The ledger notes a climber
far from all others. Something has noticed you too."). The roamer is the existing kind (its own loot, keepsakes,
server-wide kill line), so no new art. If a roamer is already out, nothing happens. The helper may raise or lower the
chance between 1% and 8% from what the ledger shows (e.g. if lone explorers are rare).

The truly one-of-a-kind monster you'll never see again (moment 3 in full) needs new monsters and art; it waits for Jay
(Q125).

### 4.4 Justice: protecting new players (Jay's moment 2)

**New-player protection (built now, Jay's decision):** the protected level drops from 50 to **20** on Floor 1, and
grows as more floors open: protected below `max(20, a quarter of the highest open floor's top level)` **(Claude's
math, Jay can veto; Q123)**. From level 10 a protected player can **opt out** (`!pvp fight`) to fight other players;
the choice locks for 24 hours so it can't be flipped mid-fight. The first two hours of play stay protected at any level.

**Who is a "new player" for justice:** victims at the protected level up to about a third above it (Floor 1: levels
20-27, Jay's "first 5-7 levels"), plus anyone who opted out below the protected level.

**The watch (built now):** a kill counts as **preying** when the victim is a new player, the killer is 30% or more
above the victim's level, the kill was unjust, and outside Contested/Deadzone ground. A **predator** is a player with 3
preying kills in 24 hours, or a guild with 6 in 24 hours (from at least 2 members). Predators go on the watch list in
the ledger with the evidence (who, when, where, levels). The daily report shows it; the GM command `/arbiter watch`
shows it in game.

**The punishment (waits for Jay, Q126):** Jay named two: a kingdom's wizard sent after the guild, and a server-wide
hunt of the guild. Both need content (the wizard monster and its art, how the hunt pays out). Until Jay answers, the
watch only records and reports.

### 4.5 Its voice and safety

Announcements: written by the model, at most 160 characters, in the Arbiter's voice (calm, brief, a little formal,
speaks of climbers, the Spire and the ledger), never naming a player for punishment. Each line must pass
`tools/check_names.py`'s banned list and a word filter, mention only names from the catalogue; otherwise the event uses
its fixed line. The model only ever sees counts, ground names and levels; no account data, IPs or chat.

### 4.6 Cost and the key

Key: the environment variable `SPIRE_AI_KEY` (never in git). No key: the helper still writes the daily report from the
numbers, sends no orders, and the game uses the old timer. Model: **Claude Haiku 5.5** for the 20-minute decisions
(about 72 small calls a day, around a cent a day), **Claude Sonnet 5.5** for the daily report (one call). Daily
spending cap in `tools/arbiter/config.toml` (default $0.50); past it, the helper stops calling until midnight.
**(Claude's call: Jay's plan asks for "a small, low-cost model"; Jay can veto.)**

## 5. What Jay decided, and what is left

Decided by Jay: everything in section 1; protection ends at level 20 with opt-out and grows with the floors; preying
on new players is what is punished, PvP is not.

Left to the builder (Claude's calls, written above as such): table names, numbers in the limits table, the noticed
rules, the protection math, the watch thresholds, models and cap, dry run first.

Waits for Jay (QUESTIONS.md): Q123 protection math and opt-out lock; Q124 does a level 5 need Jay's OK each time;
Q125 one-of-a-kind monsters (art budget); Q126 the punishment design; Q127 which "predictable events" it runs
(weekend bonus, derby, beacons, daily boosted creature).
