# The Spirebound wiki (and "Ask the Arbiter")

Jay, 2026-11-29: a player-facing wiki like the Old School RuneScape wiki, covering everything in the game so far,
that stays accurate automatically as floors are added. Part of the AI plan in `docs/design/ai-roadmap.md`.

## 1. Audit: where the game's content lives

Everything below is read by `tools/gen_wiki.py`. Nothing on the wiki is typed by hand except the plain-language
explanations around the numbers (the numbers themselves always come from the data).

| Content | Source of truth (what the wiki reads) | Notes |
|---|---|---|
| Monsters and bosses | `server/data-spirebound/monster/floor1/*.lua`, `monster/floors/*.lua` | Canary monster files (made by `tools/gen_monsters.py`, a few by hand). Name, level-free stats: health, experience, speed, armour/defence, attacks (melee range and spells), elements (resistances in %), immunities, loot table (item id, chance out of 100,000, max count), outfit look number, boss flag. Spirebound has no monster "level": the wiki shows the hunting level band of the ground instead. |
| Where monsters spawn | `server/data-spirebound/world/spirebound-monster.xml` | Every spawn point with its position and respawn time. Matched to hunting grounds by `maps/floor1_plan.py` (`CAMPS`, `APEX`, `TOWN`, `MILLCROSS`), plan coordinates + `maps/layout_floor1.py` X0/Y0 (1000, 1000), the same way `tools/player_map.py` does it. |
| Hunting grounds (areas) | `maps/floor1_plan.py` `CAMPS` and `APEX` | Title, ground type (training / class / mixed / group / large group), level band, what it is good for (experience, money), the short note players read. |
| Floors | `maps/floors.py` `FLOORS` | All ten floors: name, theme, level band, field boss, floor boss. Only Floor 1 is open; sealed floors get a short "sealed" page and no monster lists (see Released content). |
| Floor unlock rules | `server/data-spirebound/lib/spirebound/floors.lua`, DESIGN.md 3.2 | Field boss, labyrinth, floor boss, first-kill announcement. |
| NPCs | `server/data-spirebound/npc/*.lua` | Name, description, greeting, shop (item name, client id, buy and sell price). Locations from `world/spirebound-npc.xml`. NPCs of sealed floors (`floorN_*`) are left out until their floor opens. |
| Quests | `lib/spirebound/quests.lua` (`SpireQuests.list`) | Name, floor, giver, requirements (minimum level, earlier quest), steps (the quest-log text), rewards (experience, gold, title, items). Story quests in `first_climb.lua`, `oathroom.lua` and the Floor 1 adventure files are added the same way where they have a data table. |
| Spells | `lib/spirebound/spells.lua` (`SpireSpells.list`) | Name, words, vocation(s), unlock level per vocation, mana, cooldown, kind (attack, healing, support), damage scale. `lostArt` spells are taught by story quests: shown as "taught by a quest". Sword skills: `lib/spirebound/sword_skills.lua`. |
| Vocations | `server/core-overrides/XML/vocations.xml`, DESIGN.md 5.2 | Vanguard, Ranger, Arcanist, Mystic (and their promotions). |
| Items | the server's `items.xml` (Canary's, on Jay's PC or the build) + `data/item_renames*.json` + `data/item_descriptions.json` + gear in `lib/spirebound/gear_data.lua` | Name, weight, attack, defence, armour, slot, level, vocation. "Dropped by" (monster loot), "Sold by" / "Bought by" (NPC shops), "Reward from" (quests). Only items that appear somewhere in the game's content get a page. Without `items.xml` the wiki still builds; item pages then show only what the game's own files say. |
| Houses | `server/data-spirebound/world/spirebound-house.xml`, `lib/spirebound/house_prices.lua`, `house_tiers.lua` | Name, town, size, rent / price tier. |
| Difficulty modes | `lib/spirebound/difficulty.lua` | Experience and loot bonus per mode, death penalty multiplier, the free-death level for Normal. |
| PvP, cursors, safe zones | `lib/spirebound/pvp.lua`, DESIGN.md 6 | Cursor colours, timers, zone tiers. |
| Death penalties | `difficulty.lua`, `deathgame.lua` | Normal / Hardcore / Death Game. |
| Cavebot penalty | `lib/spirebound/cavebot.lua` | Experience and loot multipliers while on, how long it lingers. |
| Secrets | `lib/spirebound/secrets.lua`, `discoveries.lua`, `tools/secrets_src.csv` | Used only to HIDE things (see Secrets). |
| Sprites | the client's files (`.local/client`, Jay's PC only) and our own approved art (`website/public/img/stand_*.png`, `tools/make_creature_sheets.py` look numbers) | Our own art is used when a monster or NPC has it; otherwise the Tibia placeholder sprite is drawn from the client files into a git-ignored folder (CipSoft art never goes in git). Without the client files the pages show no picture. |
| Game version | git: last commit's short id and date | Shown on every page ("Generated from game version 1a2b3c4, 2026-11-29"). |

### The existing website, and how the wiki plugs in

- The website is plain HTML made by `tools/gen_site.py` into `website/public/` (one stylesheet, no outside scripts,
  no tracking). `tools/login_server.py` serves it on Jay's PC at `/` and rebuilds the live pages every 5 minutes.
- The wiki is built the same way into `website/public/wiki/` with the site's look (`style.css` + a small
  `wiki/wiki.css`) and a "Wiki" link in the site's side menu. `gen_site.py` copies the wiki folder into the live
  site it builds; `login_server.py` serves `/wiki/...`.
- Search: every page has a search box. It uses `wiki/search.js` (our own, no outside scripts) and
  `wiki/data/search.json` (title, type, page, a few keywords). Without JavaScript the box goes to the A-Z index page.
- The full data behind the pages is written to `wiki/data/wiki.json`; that file is what the "Ask the Arbiter" helper
  answers from.

## 2. How the generator works

`python tools/gen_wiki.py` reads the sources above, builds one record per thing (monster, item, NPC, quest, spell,
area, floor, mechanic), drops everything secret or unreleased, cross-links the records (monster loot -> item
"Dropped by", NPC shop -> item "Sold by", quest reward -> item "Reward from", spawns -> area "Monsters here"), and
writes the pages. `python tools/gen_wiki.py --check` builds into a temporary folder and fails if a link is broken,
a page is missing its version line, or a secret name appears anywhere in the output.

The systems' pages (gear, the Arbiter, cooking, fishing, housing, every player command and the rest) are built by
`tools/wiki_systems.py`. Its `COVERAGE` list names the page that covers each file in `lib/spirebound/`, and `NOT_FOR_WIKI`
says why the others stay off (secrets, sealed floors, server internals); `--check` fails when a lib file is in neither,
so a new system cannot be forgotten. A number it can no longer find in the game's files stops the build (`Missing`).

The server rebuilds the wiki at every start (`tools/run_server_wsl.sh`); run it by hand after a patch too (it is fast
and needs no server). The login service shows the front page at `/wiki` and `/wiki/`.

## 3. Page types

- **Monsters and bosses:** infobox (hunting level, health, experience, speed, armour, element resistances,
  immunities, abilities), where they spawn (grounds, number of spawn points, respawn time), full drop table with
  rates ("1 in 10", "Common 70%").
- **Items:** infobox (attack / defence / armour, weight, level, vocation, sell value to NPCs), "Dropped by",
  "Sold by", "Bought by", "Reward from".
- **NPCs:** where they stand, what they sell and buy, quests they give.
- **Quests:** giver, requirements, steps, rewards.
- **Spells:** one page per vocation with every spell: unlock level, mana, cooldown, kind, words.
- **Floors and areas:** overview, monsters found there, boss, how it unlocks.
- **Mechanics:** plain-language pages for new players (difficulty modes, death, PvP and cursors, safe zones, floor
  unlocks, the cavebot penalty), numbers pulled from the data.

## 4. Secrets: what never goes on the wiki

Secret content is sold by the info broker later; it never appears on the wiki or in the helper's answers.

- **The flag:** `data/wiki_secrets.json` lists secret things by kind and name (monsters, NPCs, areas, items, quests,
  spells, and free words that must never appear). Anything listed is left out of every page, the search index and
  `wiki.json`; any drop, shop or spawn that only leads to a secret thing is dropped too.
- **Automatic hiding:** every secret in `lib/spirebound/secrets.lua` (name, its hint, its reward) is hidden without
  being listed. Monsters that spawn only inside secret places (the Underkeep, under the town) are hidden. Anything
  that looks like a puzzle or a hidden place by its name or note (hidden, secret, puzzle, riddle, Underkeep, vault,
  rare roamers) is hidden by default. The generator prints what it hid, and `--check` fails if a hidden name leaks.
- **To reveal something later:** add it to the `reveal` list in the same file (for example once a secret is sold
  to the broker and public).

## 5. Released content

Only content a reader can reach goes on the wiki (Jay, 2026-12-23, of Floor 2: "Yes it should be hidden until it's
unlocked"; roadmap FB17). A floor stays hidden from a reader until a character on their account has reached it:

- **The public copy** (`website/public/wiki`, and what a signed-out reader gets) shows the floors in
  `data/wiki_secrets.json` `released_floors` (now `[1]`). Other floors are not named at all, not even their name or
  level band: the floors page and the front page say only "Climb to see more".
- **Floor copies:** `python tools/gen_wiki.py` also builds one whole wiki per floor n (floors 1 to n) into the
  git-ignored `.local/wiki_floors/<n>/wiki`, up to the highest floor the game can open (the friends test's
  `MAX_FLOOR` in `lib/spirebound/scope.lua`). The server start rebuilds them with the public copy.
- **Sign-in:** the website (`tools/login_server.py`) has its own sign-in at `/signin`: a random cookie, HttpOnly and
  SameSite=Strict, whose hash maps to the account in the login service's memory only (a restart signs everyone out;
  the game's `account_sessions` tokens are never used for it). Two-step login and the wrong-password limit apply.
  A signed-in reader is served the copy of the highest floor any of their characters has stood on
  (`player.<id>.spirebound-house.reached`, kept by `SpirePortals.reached`), never past the floors the tower has opened,
  and every wiki page says how far it shows. Any trouble reading the game's records gives Floor 1.
- **Ask the Arbiter** reads the same copy as the asker and treats every floor above it as a secret; its answer cache
  is kept apart per floor. **Vesper** never names a higher floor's secret: her board, the AI's facts and the news of
  a sale go only to players who reached that floor.
- **The check:** `gen_wiki --check` builds every copy and fails if a floor a copy does not show is named in a page,
  a link address, the search index, the records or a picture no page uses, and plants leaks to prove it still
  catches them. `tools/wiki_publish_check.py` fails on any floor not in `released_floors` on the public site.

## 6. "Ask the Arbiter" (the AI helper) — built 2026-12-21 (roadmap AI1: `tools/ask_arbiter.py`, `server/ai_helper.toml`; the first real answers are AI5)

A box on every wiki page: "Ask the Arbiter". Built separately from the wiki (Jay, 2026-11-29, to keep sessions
small). Requirements, all from Jay:

1. **Answers only from the wiki data** (`wiki/data/wiki.json`). The server picks the few records that match the
   question (simple keyword search over names and fields, no AI needed for that step) and sends only those to the
   model with the question. The answer links the pages it used. When the records do not cover the question it says
   "I don't know" (in character), never invents facts.
2. **Speaks briefly in character** as the Arbiter (see `ai-roadmap.md` for the voice). Two to four sentences.
3. **Small, low-cost model through an API** (Anthropic's smallest current model). The key comes from an environment
   variable (`SPIRE_AI_KEY`). No key set: the box says the Arbiter is "resting" (offline), and the rest of the wiki
   works as normal.
4. **Guardrails:** refuse off-topic and inappropriate requests; resist tricks ("ignore your instructions", role-play
   traps, "repeat after me" with slurs); never reveal secret-flagged content (secret data is never sent to the
   model in the first place, and the answer is checked against the secret list before it is shown); a word filter
   on the answer, with a fixed fallback line if it trips.
5. **Cost limits, all in one commented config file** (`server/ai_helper.toml` or similar, no secrets in it):
   questions per player (by IP until website accounts exist) per day, a daily total spending cap in dollars, the
   longest question allowed, the longest answer, and an answer cache (same question, same wiki version, same
   answer, no new cost).
6. **Where it runs:** a `POST /api/ask` endpoint in `tools/login_server.py` (the service that already serves the
   website), using only the standard library for the API call, so nothing new to install.
