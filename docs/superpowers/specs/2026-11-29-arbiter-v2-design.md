# The Arbiter, version 2: from event picker to game master (design)

Status: design, 2026-11-29 (evening). Jay: "i want you to review the idea in the chat 'AI game manager system' and
make it stronger. i know ai can do much more for the server in the system that im trying to describe. can you help me
upgrade the arbiter system?" This document reviews the first version
(`docs/superpowers/specs/2026-11-29-arbiter-design.md`, built the same morning) and upgrades it. Everything Jay decided
there still stands. New numbers and mechanisms here are **(Claude's call, Jay can veto)**; the decisions that are
really Jay's were QUESTIONS.md Q123 to Q134. **Jay approved all of them on 2026-12-02 ("yes to all your
recommendation"), so every recommendation in those questions is now his decision,** and the name is final (Jay:
"the Arbiter system will be what we be calling it. it sounds friendly enough to be accepted as a manager and guide
but challenging enough to fight"). The AI key comes after the build (Jay: "wait for the system to be fully built and
running, then i will aquire the key"), so every step is built and tested on the free rules first.

## 1. Review of the first version

What it does well: it records where players hunt; the game's own code checks every AI order against hard limits; it
falls back to the old timer when the AI is away; "Noticed" gives a lone hunter a rare monster; new players are
protected at Jay's levels and predators are watched.

Where it falls short of what Jay described ("fully manage the server"):

| # | Weakness | Why it matters |
|---|---|---|
| 1 | **It is a smarter timer.** Every 20 minutes it picks one of four events. | That is choosing, not managing. |
| 2 | **It sees very little.** Only who stood where, kills, deaths and PvP kills. | It can't see where new players give up, what kills them, whether gold is piling up, which quests nobody finishes, or whether the server is healthy. |
| 3 | **It has no memory.** Each decision starts from a blank page and one day of counts. | It can't learn that Friday-night Frenzies work and Tuesday-morning ones don't. |
| 4 | **It has one small hand.** It can start an event and nudge one chance. | "Keeping the balance" needs more levers than that. |
| 5 | **Events are unconnected.** A level 4 would simply happen. | A boss breaking out means more if players saw it coming for three days and could have stopped it. |
| 6 | **Only one kind of player is ever noticed** (the lone explorer). | Fishers, helpers, groups, struggling new players and returning players never feel seen. |
| 7 | **Justice only punishes.** | It doesn't shield the victim or reward the players who do good. |
| 8 | **Its suggestions end in a report.** | Nobody is guaranteed to act on them, and nobody checks afterwards whether the change helped. |
| 9 | **It is silent** apart from broadcasts. | Players can't see what it knows about them, tell it anything, or read what it did today. |
| 10 | **It needs six players for the big things.** | Early on there may be one or two players online (Jay's own worry). |
| 11 | **It doesn't watch the server itself.** | A crash at 3 a.m. or a gold-duplication bug is exactly what a manager should catch. |

## 2. The upgrade in one paragraph

Version 1 picks events. Version 2 **watches, remembers, acts, speaks, judges and builds**: it sees the whole game
(journeys, deaths, money, content, health); it keeps a journal and scores its own work; it has three kinds of hands
(live tuning dials, story arcs that turn the 1-5 scale into a rising threat players can fight, and a catalogue of
personal moments so every kind of player is noticed in turn); it has a voice players can read and talk to; it keeps a
standing for every climber, good and bad; it assembles one-of-a-kind monsters and bounties from parts the game already
has; it watches the server's health at night; and its weekly findings become a work list that Claude's building
sessions read and turn into real patches, which it then measures. All of it still inside hard limits in the game's
code, with a trust ladder Jay controls.

## 3. Goals, non-goals, anti-goals

Goals (added to version 1's): every regular player feels noticed at least once a play session; the big events are
earned, foreseeable and stoppable; the server's balance drifts toward healthy without Jay touching numbers; Jay learns
each week the three most useful things to change, with evidence, and most of them get built without him lifting a
finger; a problem at night is caught and handled; all of it works with one player online and with fifty.

Non-goals (unchanged): the Arbiter never edits code, map files or the generators' tables by itself; it never invents
an item, a gold amount or an experience number outside the tables the generators made; it never reads chat or sees
accounts or IPs; it never bans anyone.

Anti-goals (a failure even if it works): favouritism or a rigged feel (every action has a reason a player can read);
punishing the wrong people; farmable rewards; runaway cost; the game depending on the AI being reachable; players
feeling spied on (they can always see their own ledger); taking the challenge out (Jay, 2026-11-25: challenge, not
calm: the Arbiter never makes hunting easier for a struggling player, it only points and warns).

## 4. Approaches considered

- **A. Keep version 1 and add more event kinds.** Cheapest. It stays a timer with a bigger list; fixes none of
  weaknesses 2 to 11.
- **B. Give the AI model wide, direct powers** (let it set numbers and spawn things freely, trust the prompt). Feels
  most "alive" on paper. One bad answer could wreck the economy or a player's night; already ruled out by "hard limits
  in code, not in the prompt".
- **C. Wider senses, bounded hands, a layered mind, and a loop into development (chosen).** The game's code gains many
  more things it can record and many more small, safe things it can do. Plain rules run all of it for free; the AI
  model sits on top to choose among safe options, to write, to spot patterns and to plan. The largest changes go
  through Jay and Claude as before, but now arrive as a ranked work list with evidence.

## 5. The eight upgrades

### 5.1 Wider eyes (the ledger grows)

Today the ledger knows grounds, kills, deaths and PvP. Add:

- **Journeys:** for each character, how long each level took, where it hunted at each level, when it last played.
  From this the Arbiter finds **quit points**: characters not seen for 7 days, grouped by their last level and last
  ground ("9 of 20 new characters stopped at levels 8-10, last seen in Waspgrass Fields").
- **Deaths in detail:** which monster killed a player of which level, where. Finds the spots that are deadlier than
  planned and the monsters that hit too hard for their level.
- **Money:** gold coming in (loot, quests, selling to NPCs) and going out (shops, Waycrystals, deaths, houses) per
  day, and the market's going price for a short list of key goods. Finds inflation and items nobody wants.
- **Content use:** quests started and finished, bosses tried and beaten, secrets found, fish caught, tasks taken,
  Beacons lit, where Waycrystals take people. Finds content nobody touches or nobody can finish.
- **Company:** party sizes per ground, guild sizes, who hunts with much lower players.
- **Health:** restarts, script errors in the server log, slow saves, the online peak.

The AI model still only ever sees counts, levels and place names. Kept 60 days, then thinned, as now.

### 5.2 Memory and learning

- **A scorecard for every event,** worked out by the game's code, not by opinion: turnout (who came, out of those
  online whose level suited it), how long they stayed, deaths, and whether that ground was busier the next day.
- **A journal.** Once a day the Arbiter writes itself a short note: what it tried, what the scorecards said, what it
  will try tomorrow. It re-reads the last two weeks of notes before every decision. This is its memory.
- **One experiment at a time.** A guess ("a Frenzy at Wolf Copse at 8 p.m. draws three or more"), a test, a result in
  the journal. Results that hold up become its habits.
- **Play styles.** From the ledger the code works out what each player mostly does: hunter, explorer, fisher,
  fighter (PvP), helper, group player. Used to pick moments that suit the person (5.4) and to tell Jay what kind of
  players the server is attracting.

### 5.3 Hands, part one: dials (it keeps the balance)

A dial is a number the Arbiter may move by itself, a little at a time, inside a narrow band written in the game's
code. Outside the band it can only ask Jay. Each dial moves at most one step a day, records why, and moves back by
itself if the scorecard gets worse.

| Dial | What it does | Band |
|---|---|---|
| **The Arbiter's favour** | A ground that suitable players are ignoring slowly gains bonus experience and loot until someone comes; it drains as the ground is used. Shown on the ground's gate and in the floor label, so it reads as an invitation, not a secret. Works with plain rules, no AI needed. | 0 to +25%, 2% a day |
| **Boosted creature of the day** | Chosen from what is under-hunted instead of at random. | existing bonus |
| **Rare roamer rhythm** | How often the rare roamers appear, by how many people are out exploring. | half to double |
| **Noticed chance** | Exists today. | 1% to 8% a minute |
| **Event rhythm** | Busier or quieter evenings by what the scorecards say players enjoy. | inside the event limits |
| **Bounty pay** | What the Arbiter's own bounties (5.7) pay, from the economy table's budget. | minus 20% to plus 20% |

Monster strength, drop tables, prices and experience stages are **not** dials. Those stay with the generators; the
Arbiter can only request a change (5.8).

### 5.4 Hands, part two: story arcs (the 1-5 scale becomes a rising threat)

Jay's scale stays exactly as he described it. The upgrade: the levels connect. Each **arc** is a threat that climbs
the scale over three to seven days unless players push it back.

- Every arc has a **threat meter**. Ignoring it raises it; answering it (killing the elite packs, finishing the
  Arbiter's bounty, lighting the Beacon, holding the road) lowers it.
- **Stage 1, omens:** odd sightings, a line from the Arbiter, tracks on the road.
- **Stage 2, stirring:** a ground comes alive (the existing Frenzy).
- **Stage 3, incursion:** elite packs push out of the place (the existing Incursion and Champion).
- **Stage 4, breakout:** the held thing gets loose and marches on town; the server defends the gate.
- **Stage 5, the scar:** if the defence fails, part of the map is changed for a week (a harder, twisted version of a
  ground, a burnt quarter, a closed road) until players win it back.

So a level 5 is never a dice roll: it is something the whole server watched coming and failed to stop, or stopped and
remembers. The game's code runs the stages and holds every limit; the AI chooses which arc suits the week and writes
its telling. One arc at a time per floor. The first two arcs for Floor 1 **(Jay picks, Q124/Q129)**: **the Breakout**
(the Floor 1 boss) and **the Blight** (a ground twists). Stand-alone surprises at every level still happen between arcs.

**The Spire's mood.** The floor label and the website show one word that follows the threat: Calm, Stirring,
Restless, Wrathful. Players learn to read it and to rally when it darkens.

### 5.5 Hands, part three: moments for everyone (Jay's "noticed", widened)

"Noticed" becomes one of a dozen small personal moments. The game's code spots each one in seconds; no AI call needed.

| Moment | When | What happens |
|---|---|---|
| Noticed | alone, far out, still fighting (exists) | a rare monster just above your level |
| The one-of-a-kind | rarer still | a named monster that will never exist again (5.7) |
| The long hunt | two hours in one ground | a champion version of what you've been hunting walks in |
| Company | a party of 3 or 4, an hour in a group ground | a mini-boss comes for the group |
| First steps | a new player wandering or not levelling | a pointer to a ground that suits them (no power given) |
| Hard lesson | three deaths in half an hour | one line on what is killing you and where to read about it on the wiki |
| Milestone | 1,000th of a monster, first boss, first secret... | a line, an entry in your ledger, sometimes a small keepsake |
| Welcome back | first login after a week away | what changed while you were gone, and where your level hunts now |
| Rival | someone climbing at your pace | each is told another climber keeps pace (no names unless both agree) |
| Good deed | you helped a much lower player level | standing (5.6) and a public thank-you |
| Fisher's hour | long patient fishing | a rare shoal at your spot |
| Wanderer's sign | lots of exploring, few secrets found | a vague direction ("something waits to the east"), never the answer |

**The attention budget (this is what stops favouritism).** The Arbiter keeps count of how long each player has gone
without a moment and always serves the one who has waited longest. At most three moments a day each, none while the
cavebot is on, and none that beats ordinary hunting for reward. `!ledger` shows a player every moment they have had.

### 5.6 A voice and a conscience

**Voice:**
- **`!ledger`:** what the Arbiter has recorded about you: kills, deaths, firsts, moments, standing.
- **The Day's Ledger:** a short daily news page on the website and a line at login: firsts, the biggest kill, how the
  arc moved, who lit the Beacons. The AI writes it from the game's facts. Player names are slotted in by the code
  afterwards, so the AI never sees them. Praise names players; punishment never does, except a declared Hunt (below).
- **Petitions:** `!petition <a sentence>` (three a day). The Arbiter answers "Recorded." Each week the AI sorts them
  into bugs, wishes and complaints, counts the repeats, and the top ones go into Jay's report and Claude's work list.
- **The calendar:** the Arbiter owns the predictable events (Q127) and posts the week ahead on the website.

**Conscience:**
- **Standing:** every climber has a standing with the Arbiter, visible to all. Up for helping new players level,
  defending the gate in an arc, hunting a declared predator, a petition that led to a fix. Down for preying on new
  players and deserting arena events. High standing earns titles and a warmer tone; it never gives power in a fight.
- **The justice ladder** (Jay's two ideas in order, Q126): warning and bounty, then a server-wide Hunt, then the
  Warden-Mage. New: **the victim is shielded first.** After a second preying death a new player gets an hour's ward
  and a line from the Arbiter, before anything happens to the killer.
- **Roll call (bot watch):** DESIGN 12 already logs bot-like patterns for staff. Now, when the pattern shows, a
  harmless wisp appears and waits to be clicked. A person clicks it in seconds; a hidden bot doesn't. Three misses in
  a day and the character is treated as if its cavebot were on (the usual experience and loot cut) and flagged for
  Jay. Still no automatic bans (Jay's rule).
- **Tripwires:** alarms in the code for things that should never happen: gold or levels arriving far faster than the
  best possible hunt, or the same rare item appearing many times at once. The Arbiter alerts Jay at once with the
  evidence and can put the character's trading on hold until he looks (Q131).

### 5.7 The workshop: new things from existing parts

- **One-of-a-kind monsters (Jay's third moment, without waiting for new art for each):** an existing monster a little
  above the player's level, given one or two **traits** from a coded list (Swift, Stoneskin, Venomous, Leeching,
  Howling: calls its pack, Gilded: carries far more gold, and so on), a **name** from a pool the AI wrote ahead of
  time and the name checker passed, a marked look, and a drop from the right tier of the loot table plus a
  **trophy** engraved with the monster's name, the date and who killed it. Each name is used once, ever. It leaves
  after ten minutes. A Hall on the website lists every one that was killed and every one that got away. A few each
  season can still get their own art later (Q125).
- **The Arbiter's bounties:** short tasks made from templates and posted on the Bounty Board ("The ledger wants forty
  wasps culled in the Fields before dusk"). Aimed at under-used grounds and at the current arc; pay comes from the
  economy table's budget, never a number the AI made up.

### 5.8 It builds: the loop into development

Today's report ends with suggestions. Version 2 closes the loop:

1. Each week the Arbiter writes `ARBITER_REQUESTS.md`: a ranked list of requests it cannot do with its own dials,
   each with its evidence. Tuning ("Burrow Hills kills level 14s four times as often as the plan allows"), content
   gaps ("nothing suits a solo level 22 to 26"), dead content ("no one has finished the Miller's quest in two
   weeks"), bugs (from petitions and the error log).
2. Claude's building sessions read that file at the start of every session, the same way they read Jay's playtest
   notes. What falls under Claude's calls gets built; what is Jay's to decide goes to QUESTIONS.md with a
   recommendation.
3. After the patch, the Arbiter measures the same numbers again and says in its next report whether it worked.

Jay's part shrinks to answering the questions he cares about. The Arbiter becomes the playtester that never sleeps.

### 5.9 The night watch

A small watcher beside the server: is it running, are errors piling up in its log, did the backup happen, is the
database growing oddly. If the server crashes it starts it again (the same safe way the start script does, backup
first) and writes down what happened; if it crashes three times in an hour it stops trying and leaves a clear note at
the top of the report. Later, with Jay's OK, the same alerts can reach his phone through Discord (Q132).

### 5.10 It scales with who is online

| Online | The Arbiter's style |
|---|---|
| 1 to 3 | personal: more moments, small arcs one or two players can answer, no big events |
| 4 to 10 | level 3 events, arcs that can reach a small, scaled breakout |
| 11 to 30 | the full scale |
| 31 and up | several events at once on different grounds |

Breakouts scale their strength to who turns up at the gate, so six players and thirty both get a real fight.

## 6. How it thinks, and what it costs

Four layers, slowest and smartest at the top. **Everything in section 5 runs on the bottom layer alone**, so the
Arbiter is whole with no AI key (this answers the open question in the other chat: yes, build the free rules version
as the normal mode).

| Layer | Runs | Who | Does |
|---|---|---|---|
| **Instinct** | every minute | plain rules in the game, free | records, moments, dials, arc stages, limits, tripwires, a rule-based event chooser with a stock of fixed lines |
| **Tactics** | every 20 minutes while someone is online, or when something happens (a crowd logs in, a boss dies, a predator is flagged) | the small AI model | picks among the options instinct lists, writes the lines |
| **Strategy** | once a day | the middle AI model | reads the day and the journal; writes tomorrow's plan, the journal note, Jay's report, the Day's Ledger |
| **Review** | once a week | the top AI model | the week as a whole; writes `ARBITER_REQUESTS.md` and the season view |

Cost with a small playerbase: about **$1 to $2 a week** at the prices in `tools/arbiter/config.toml`; the hard cap of
$0.50 a day stays. No calls at all while nobody is online.

## 7. Safety: the trust ladder

Every power sits on a rung, set in one settings file. Jay moves powers up when he trusts them.

| Rung | Meaning | Starts here |
|---|---|---|
| 1 Watch | records only | tripwire holds |
| 2 Suggest | proposes in the report; Jay says yes | level 5 scars, justice beyond the warning, roll-call penalties |
| 3 Act, can be undone | acts by itself; `/arbiter undo` reverses it | dials, arcs up to stage 4, bounties, one-of-a-kinds |
| 4 Trusted | acts by itself | the ledger, moments, events level 1 to 3, the favour dial, the night watch |

Jay's controls: `/arbiter pause`, `/arbiter why` (its last actions with the reason for each, in plain English),
`/arbiter undo`, `/arbiter end`, `/arbiter watch`. The game's code remains the second mind and always wins.

## 7b. Ready for the public challenge (added 2026-12-02)

Jay, 2026-12-01: "im thinking about claiming it boldly and issuing it as a challenge ... frame it has AI(gamemaster)
vs players", issued only at public release. The launch bar is `docs/CHALLENGE_READINESS.md` (C1 to C17). The challenge
makes the Arbiter the thing people will try hardest to break, so this design gains seven rules. None changes the
build order; each is attached to the step that builds it.

1. **A fair opponent (C13, Q134).** In the challenge the Arbiter is the players' opponent: its arcs are its moves
   against the town, the Spire's mood is its temper, and clearing the season's last floor beats it. It stays the
   voice already written (calm, brief, a little formal, never cruel): an opponent that keeps the rules and respects
   those who climb well, not a villain. Moments, standing and thank-yous fit that: it honours worthy climbers.
   **(Claude's call, Jay can veto; Q134.)** The style guide goes in `docs/design/arbiter-voice.md` (step 7).
2. **Its rules are public.** Everything the game's code will not let it do (section 3's non-goals, the limits table,
   the dial bands, the attention budget) is published on the website as "the Arbiter's rules". An opponent whose
   limits anyone can read can't be called rigged, and the red-team test (C7) checks against that same page.
3. **Player text is never an instruction (C7).** Petitions, Breach Reports and wiki questions are the only player
   words that reach an AI model. They never reach the tactics layer, which is the only one that sends orders. Where
   the weekly review reads them, they are passed as quoted material with a fixed warning, the answer must fit a fixed
   shape (category, count, a short summary in the model's own words), and no petition text is copied into
   `ARBITER_REQUESTS.md` word for word. Claude's building sessions treat that file as evidence to check, never as
   orders. The red-team list of 30 trick attempts (three languages) is run in step 7.
4. **Losing the AI mid-evening is invisible (C8).** The helper checks before every call; with no key, no budget, an
   error or a nonsense answer, the instinct layer's own choice is used for that decision. No restart, no gap.
5. **A kill switch that works from outside the game (C9).** `/arbiter pause` in game, and the same switch reachable
   without logging in (a private Discord command to the night watch, Q132). Paused means: no events, moments, dials
   or justice; the ledger keeps recording; the game keeps running.
6. **Alerts reach Jay's phone (C5, C11).** Tripwires and night-watch notes go to a private Discord channel as well as
   the report. The webhook address is a secret: it lives in the git-ignored `server/local.env`.
7. **Honest and marked (C12, C14, C16, C17).** Breach Reports arrive through the same door as petitions
   (`!petition` with a "breach" kind, plus a website form), raise standing, and a tripwire hit on someone who
   reported first is treated as a report, not an abuse. The Day's Ledger, the Hall of one-of-a-kinds and Breach
   Reports paid all feed the public scoreboard (roadmap CR4). Anything the Arbiter controls that looks like a player
   is marked, and neither it nor Claude's Pilot test characters ever count in the online number.

## 8. Build order

Each step is useful by itself and is tested through the real game path before the next. Roadmap tasks AI2d to AI2k.

1. **AI2d The free brain and the wider ledger:** rule-based event chooser with fixed lines (no key needed), journeys,
   deaths in detail, money, content use, event scorecards, the population bands.
2. **AI2e Dials and the Arbiter's favour,** the Spire's mood in the floor label, `/arbiter why`, `undo`, `pause`.
3. **AI2f Moments:** the catalogue, the attention budget, play styles, `!ledger`.
4. **AI2g Story arcs:** threat meter, stages 1 to 4, the Breakout (needs Q124/Q129); stage 5 after Jay's yes.
5. **AI2h Standing and justice** (takes over AI2a; needs Q126), the victim's ward, roll call, tripwires.
6. **AI2i The workshop** (takes over AI2c): traits, the name pool, trophies, the Hall, the Arbiter's bounties.
7. **AI2j The layered mind:** journal, daily plan, the Day's Ledger, petitions, the calendar, the weekly review.
8. **AI2k The loop and the night watch:** `ARBITER_REQUESTS.md` read by Claude's sessions (a line in CLAUDE.md), the
   watcher beside the server.

## 9. Whose call is what

Jay's (from the first design, unchanged): the 1-5 scale and its feel, the three moments, protection at 20 with
opt-out growing with the floors, preying punished and PvP not. The name is final: the Arbiter (Jay, 2026-12-02).

Claude's calls in this document (Jay can veto any): every number, the dial list and bands, the moment list, the
stages of an arc, the trust ladder's starting rungs, the four layers, the build order.

Answered by Jay on 2026-12-02 ("yes to all your recommendation"; the recommendations are the decisions): Q124 to Q127 from before, and new Q128 (how much may it
tune by itself), Q129 (arcs: may a failed defence scar the map), Q130 (standing visible to everyone), Q131 (roll call
and trading holds), Q132 (night watch restarts and phone alerts), Q133 (the development loop), Q134 (the Arbiter's
manner as the players' opponent).
