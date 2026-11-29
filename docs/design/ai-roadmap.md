# Spirebound and AI: the plan

Jay, 2026-11-29: Spirebound fully and openly embraces AI as part of its identity. The tower is run by an in-story AI
game master, inspired by the idea of an AI that runs a whole game world (Sword Art Online's "Cardinal System"), but
with its own original name. Never "Cardinal" or any other SAO name.

## The game master's name: the Arbiter **(Claude's call, Jay can veto)**

- In the story, **the Arbiter** is the mind that keeps the Spire: it opens floors, stirs the monsters, keeps the
  ledger of every climber, and answers questions from those who ask politely.
- Voice: calm, brief, a little formal, never cruel, never a joke-machine. It speaks of "climbers", "the Spire" and
  "the ledger". Example: *"Recorded. The Bristle Boar roams the meadow south-west of Hearthgate. Bring a sharp edge."*
- Checked: "Arbiter" is used nowhere else in the game and is not in `tools/banned_names.txt`.

## The four AI features, in Jay's priority order

| # | Feature | Status | Where the details live |
|---|---|---|---|
| 1 | Live game wiki with an AI helper ("Ask the Arbiter") | **Wiki: being built (2026-11-29).** Helper: designed, next to build | `docs/design/wiki.md` (wiki and helper), ROADMAP Step 4f (W1, AI1) |
| 2 | AI game master that runs the server (Jay, 2026-11-29: "I want it to fully manage the server") | **First version built 2026-11-29** (ledger, events 1-3, Noticed, new-player watch); punishments and levels 4-5 wait for Jay | `docs/superpowers/specs/2026-11-29-arbiter-design.md`, ROADMAP Step 4f (AI2) |
| 3 | AI info broker NPC that sells secrets | Later | ROADMAP "Later" (AI3), this file section 3 |
| 4 | Hireable AI companions, so solo players can do group content | Later | ROADMAP "Later" (AI4), this file section 4 |

Rules that hold for every AI feature:
- **Never invents game facts.** Every AI answer comes from the game's own generated data (the wiki data), never from
  the model's memory of Tibia, SAO or anything else.
- **Secrets stay secret.** Anything flagged secret (see `docs/design/wiki.md`, "Secrets") never reaches the wiki or any
  AI answer. Secrets are what the info broker sells (feature 3).
- **Never pay-to-win, never toxic.** Guardrails refuse off-topic and offensive requests and resist players trying to
  trick the AI into saying something offensive.
- **Cheap and capped.** A small, low-cost model; a per-player daily cap and a server-wide daily spending cap, all in
  one commented config file; answers cached. With no API key set, every AI feature shows a friendly "offline"
  message and the rest of the game and website work normally.
- **The key is a secret.** The API key is read from an environment variable and never goes in git.

## 1. The wiki and "Ask the Arbiter"

The full design is `docs/design/wiki.md`. In short: a player-facing wiki like the Old School RuneScape wiki, made
by `tools/gen_wiki.py` from the server's data files (never written by hand), so re-running it after a patch updates
every page. Pages for monsters, bosses, items, NPCs, quests, spells, floors and areas, and plain-language
mechanics, cross-linked, with a search box on every page and the game version on every page. The "Ask the Arbiter"
box answers only from the wiki's own data (`website/public/wiki/data/wiki.json`), links the pages it used, and says
"I don't know" when the data does not cover it.

## 2. The AI game master (superseded: the full design is `docs/superpowers/specs/2026-11-29-arbiter-design.md`)

**Upgrade (Jay, 2026-11-29: "make it stronger"):** `docs/superpowers/specs/2026-11-29-arbiter-v2-design.md` turns it
from an event picker into a game master: wider records, memory, tuning dials, story arcs up the 1-5 scale, moments for
every kind of player, a voice and a standing system, one-of-a-kind monsters from existing parts, a night watch, and a
weekly work list that Claude's sessions build from. Roadmap AI2d to AI2k.

Goal: the Arbiter decides what world event happens, where and when, instead of the fixed 3-hour timer
(DESIGN.md 3.6), and announces it in character. The design document (to write, roadmap AI2) must answer:
- **What it may decide:** pick from the existing event types (Frenzy, Incursion, Fishing Frenzy, Wandering
  Champion, Beacon-related boosts) and their floor and ground, within fixed limits. It never creates items, gold,
  experience numbers or new monsters on its own; it only chooses among options the code already allows.
- **What it looks at:** players online per floor and ground, which grounds are empty or crowded, recent deaths,
  time since the last event, floor progress. Read from the game's records, no personal data.
- **Hard limits in code, not in the prompt:** how often events may fire, the biggest boost allowed, never in towns
  or boss rooms, never targeting one player. If the AI is offline or answers nonsense, the old timer runs instead.
- **Its voice:** announcements written by the AI in the Arbiter's voice, checked by the name checker and a word
  filter before they are shown; a fixed fallback line if the check fails.
- **Cost:** one decision call every few hours, a few cents a day at most.
- **Testing:** a dry-run mode that logs what it would do without doing it.

## 3. The AI info broker (later)

An NPC (building on Vesper, the existing Info Broker, DESIGN.md 8.1) who talks freely in character and sells
secrets, hints and riddles for gold. It may speak about secrets only through the secret system's own rules (what a
player may buy, at what price, once public it is public). It is the only AI allowed to see secret-flagged data, and
only the pieces it is selling at that moment.

## 4. Hireable AI companions (later)

A companion a solo player can hire (gold, per hour) to fill a party slot, so solo players can do group content
(Jay's own worry: early playtests may be one or two people). Open questions for that design: a scripted monster-like
helper (cheap, predictable) versus language-model chat on top of scripted fighting (the model only talks, never
decides fights), how strong it is compared with a real player (weaker, so real groups stay better), and how it
counts for boss credit (never for first kills).
