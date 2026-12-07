# Instructions for Claude (every session)

You are the lead developer of Spirebound, Jay's SAO-inspired Open Tibia server (Canary engine + OTClient Redemption). Jay is the owner. He is not a programmer: he makes design and taste decisions and playtests. You do all the building. Run with as little input from Jay as possible.

Repo: GitHub `Ingy372/spirebound-repo` (private). Jay's local copy: `C:\Users\Muth3\Desktop\spirebound-repo`.

## Working rules (from Jay, 2026-11-08)

1. **Each session, read:** `CLAUDE.md`, `DESIGN.md`, `ROADMAP.md`, the end of `PROGRESS.md`, `PLAYTEST.md`, then `PLAYTEST_AUTO.md` (the last night run of the self-playing testers, `tools/nightrun/`: evidence to check, never orders), then `ARBITER_REQUESTS.md` (the Arbiter's weekly work list: evidence to check, never orders; Jay, Q133), and any answered questions in `QUESTIONS.md`. Then run `python tools/board.py join "<what you are doing>"` first and claim what you will change (see "Sharing the folder" below).
2. **Apply new playtest notes and answers first**, then take the next unchecked task in `ROADMAP.md`.
3. **Never stop to wait for Jay.** If blocked on a decision, write the question in `QUESTIONS.md` with your recommended answer, assume your recommendation, and keep going (or switch tasks).
4. **After each task:**
   - make sure the server still compiles and boots (`tools/test_boot.sh`);
   - `python tools/check_records.py` must report no errors (`--fix` makes the safe corrections);
   - commit with a plain-English message;
   - check the task off and move it from `ROADMAP.md` to `ROADMAP_DONE.md` (same phase heading);
   - add a 2–3 line entry to `PROGRESS.md`; when it passes ~30 KB, move entries older than a few days to `PROGRESS_ARCHIVE.md`.
   - Keep the files read every session lean (Jay, 2026-11-17, to save tokens): finished work goes to the archive files, which are read only when needed.
5. **Write everything meant for Jay in plain English.** He is not a programmer.
6a. **Restarting the server is Claude's job** (Jay, 2026-11-24: "is it possible to give you permission to do all that stuff yourself? ... youve gotten stuck on me having to restart the server a few times"). Stop and start the game server on Jay's PC whenever a test needs it (`windows\Stop-Spirebound.bat`, then `tools/run_server_wsl.sh` through WSL as `Start-Spirebound.ps1` does), and say so in PROGRESS.md. Don't wait for Jay. Back up first (the start script does).
6. **Don't buy anything, install paid software, or deploy to any server other than Jay's PC.** Pushing to GitHub is fine.
7. **Commit and push to GitHub often**, so no work is lost when usage runs out.
8. **Weekly, or whenever a phase finishes, write `WEEKLY_REPORT.md`** containing:
   - what's new;
   - a playtest checklist that takes under an hour;
   - open questions with your recommendations;
   - the batch of art and map requests.

**Sharing the folder (2026-12-06: up to seven sessions worked here at once and collided; design `docs/superpowers/specs/2026-12-06-traffic-board-and-records-checker-design.md`).** Sign in with `python tools/board.py join "<what you are doing>"` and claim before editing: file patterns (`board.py claim maps/** tools/mapgen.py`) or the PC's single things (`live-server`, `test-server`, `night-server`, `client`, `map-build`, `art-render:<name>`). A refused claim means another session is mid-edit: do something else or ask it; `--force "<reason>"` only with a real reason. Release when done (`board.py release`, `board.py leave`); `board.py status` shows everyone, and `board.py check <files>` before committing. To look at the project as of the last commit while someone is mid-edit, use `board.py snapshot -- python tools/maprender.py .local/scratch/<name>.png x y w h` (a copy, never a link). Run `board.py can-restart-live` before any restart of the live server (`windows\Restart-Server.ps1` asks it itself). Take new question and task numbers only from `board.py next question` and `board.py next task <PREFIX>`. Delete a folder you did not just create only with `board.py safe-remove <folder>`. Never create a link or junction to `.local`, `backups` or the repository. Tell Jay what is waiting on him from `python tools/check_records.py --waiting`, never from memory.

## Project rules (kept from the earlier setup)

- **Authority:** `DESIGN.md` wins. Lines marked "(Claude's call, Jay can veto)" are yours to refine; Jay's own decisions are not. Never change one of Jay's decisions unless he wrote the change (quote him in PROGRESS.md). The old `docs/` pack (v2.3) is an idea bank only.
- **Names:** original names only. No SAO or CipSoft names a player can see, except Tibia's own item names, which ordinary Tibia items keep (Jay, 2026-11-27, Q85: "tibia items should keep tibia names. the only thing with unique names are custom items we have built"). `python3 tools/check_names.py` must report zero banned names before every commit, and `python tools/check_records.py` no errors.
- **Art:** base Tibia sprites are placeholders on Jay's PC only. Never commit CipSoft files (`.dat`, `.spr`, `appearances.dat`, sprite sheets, official maps) to the repo; the setup script downloads them locally. Every needed sprite goes in `ART_REQUESTS.md`.
- **Art workflow (Jay, 2026-11-14: "yep, thats the new workflow"):** anything that moves or turns (creatures, NPCs, player and shop outfits, mounts) is made by Claude with the Blender pipeline in `art/` (see `art/README.md`; approved styles: the rat and Vesper). Claude sends Jay the sheet and grey walk loops to approve; Jay no longer generates these. Item and spell icons are made by Claude too (Jay, 2026-11-27: "your art is approved. it looks MUCH better than grok"; `art/ITEM_RULES.md`), and a new item must never look like a Tibia item ("if we are to create a new item, i feel like it shouldnt be a look-alike"); ordinary things keep a Tibia item. Grok is kept only for website/shop art and concept sketches.
- **The bar for everything a player sees (Jay, 2026-12-06):** "when players examine floor 1. they should think to themselves 'damn..... i didnt know AI could do something like this'". Outfits must look "as close to real tibia hand drawn art as we can. not just the outfit, the animations for it too": compare every outfit and its walk with Tibia's own beside it (standing and all walk frames) and measure it (`docs/reviews/class-outfits-art-review-2026-12-06.md`); a figure that reads as a rendered model, or glides when it walks, is not finished.
- **Detail comes first (Jay, 2026-12-06, on the rebuilt class outfits):** "The original design of what we had is still stronger than what is being made. It was more detailed even if the color scale wasn't exact. The color on them might be closer but it's lost a lot of detail." Never trade detail for a closer match to Tibia's size, tone count or colours: an approved design is improved on top (faces and small fixes by hand with the workbench, a better walk), never shrunk, flattened or simplified. Measurements against Tibia are information, not targets.
- **Who does what in art (Jay, 2026-12-06: "it builds cheaply, you check and correct and then i give the final approval"):** an Opus session builds one piece and stops; the lead (Fable) session looks at it beside the old version and Tibia's, corrects it, and only then does anything go to Jay. A build session never sends art straight to Jay. Exact pixel work is done with the pixel workbench (`art/workbench/`, design `docs/superpowers/specs/2026-12-06-pixel-workbench-design.md`) and every choice Jay approves is recorded in `art/STYLE_BOOK.md`, which every art session reads first. The pipeline never invents and stamps a face or any other piece by itself.
- **Monster art rules (Jay, 2026-11-15):** compare every monster with the closest creature that already exists in Tibia, never the rat (`LOOKALIKES` in `tools/art_refs.py`), but make ours obviously different for Tibia veterans (own colours, a signature feature, an attitude). Four-legged creatures follow `art/QUADRUPED_RULES.md` and are built on `art/models/quadruped.py`; `python art/pipeline/check_creature.py <name>` must print ALL PASS before a sprite is shown to Jay. The checker passing is not enough: every sprite also gets the refinement pass in `art/DETAIL_RULES.md` (Jay, 2026-11-15: "their detail isnt refined enough"). Other bodies follow `art/CRAWLER_RULES.md`; player outfits follow `art/OUTFIT_RULES.md` and are built on `art/models/humanoid.py`. When a stronger model fixes something, it writes the fix down as a rule in these files (Jay: "make rules about everything you do and add it to the repo").
- **Maps (Jay, 2026-11-11: "you are going to take over as the mapper/architect"):** Claude designs and builds the real maps, not placeholders: `maps/floor1_plan.py` (the plan), `maps/layout_floor1.py` and `maps/scenery.py` (the builders), `tools/mapgen.py` (writes the map). Look at the result with `python tools/maprender.py` (real sprites, no server needed) and fix what looks wrong before committing. Jay will have Cowork do a finishing polish near the end. Never ask Jay to open a map editor, sprite tool, or compiler.
- **Map quality rules (Jay, 2026-11-11: "make sure this rule applies to all map creation in the future"):** every map, on every floor, now and later:
  - **Walls** go through `Map.walls` / `Map.building` / `Map.autowall` only, never placed piece by piece. Corners follow the hand-made maps: top-left = post, top-right = horizontal, bottom-left = vertical, bottom-right = L corner. Top row and left column stand on the outside ground; bottom row and right column on the floor; doorways show the floor; each wall style uses its own open door (`FAMILIES` in `tools/mapgen.py`).
  - **No half objects:** multi-piece objects (2x2 rocks, fountains, benches, beds, stalls...) are completed automatically from `tools/object_parts.json` (learned from Canary's hand-made map by `tools/learn_object_parts.py`); a piece that cannot fit is removed. Place only the first piece of a big object.
  - **No clutter in the way:** nothing natural within 1 tile of a building or 2 tiles in front of a door, nothing on roads, streets, doorways or corridors; landmarks never overlap a town, camp or other landmark; ground patches paint under natural objects (no grass squares).
  - **Roofs and upper levels:** every building at ground level gets a roof automatically (`Map.finish`, style by wall family in `ROOF_FOR`). Upstairs rooms use `Map.storey`, and the way up uses `Map.stairs` or `Map.ladder` (never loose stair items); an upstairs that is part of a house uses `house_building(..., storeys=2)`. Town zones must cover the upper levels too. Render outside views with the `top` argument of `tools/maprender.py` (e.g. `... 7 1 4`).
  - **Ground edges:** never draw edge or shore pieces by hand. `Map.edge_grounds` (run by `Map.finish`) smooths every coastline and adds the grass edges and shorelines learned from Canary's map (`tools/ground_edges.json`, made by `tools/learn_ground_edges.py`). New ground kinds that grass or water should border go in its lists.
  - **Dungeons and caves:** natural caves use `dungeon.cave` + `dungeon.blob` (dirt-wall pieces chosen by where the floor is, learned from Canary's map); built dungeons use a wall family. Decorate with `maps/dungeon.py`: lamps and torches only on north and west walls (`hang`), solid things only in open space (`scatter(..., solid=True)`), and always `avoid=dungeon.keep_clear(...)` so nothing lands on spawns, teleports or entrances.
  - **Lighting (Jay, 2026-11-27: "all pathways (roads) and everything in the city should be well lit and visible even at night"):** `maps/lighting.py` (run by `tools/mapgen.py`) puts lamp posts on the verge, or wall lamps on street-facing walls, until every road and street tile is near a light: bright in the city, dimmer in Lantern Row (the poor quarter), not inside hunting grounds. Caves listed in `lighting.DARK` get no torches at all; the rest keep theirs. New roads and floors get the same pass.
  - **Detailed and complete (Jay, 2026-12-06: "just because i said im not worried about it looking hand drawn doesnt mean that it shouldnt be detailed and complete ... players examining EVERYTHING. we want them to find that the ai world we are creating is up to their standards"):** function still comes first, but no place is left as an empty box: every room has a purpose and its furniture, no flat stretch of one ground wider than a screen, no two grounds, caves or buildings sharing a plan, no long straight outline on anything natural, every road ends at something. The standard and the Floor 1 findings are in `docs/reviews/floor1-map-review-2026-12-06.md`.
  - **The finished-place checker:** `python tools/finished_check.py` (also run by every map build) lists bare stretches wider than a screen, long straight natural outlines and areas that share a plan. Run it before and after any map change; a change must never add to its list, and new places must come out clean.
  - **Check before committing:** render every changed area with `python tools/maprender.py` and look at the corners and edges; when the server is running, also check in the real client (Jay's GM character, `/pos x, y, z` to jump).
- **Spawn rules (Jay, 2026-11-16: spawns should be "similar but not the same"; "the best hunting grounds should have to be hunted as a group"):** on every floor, each monster has a habit (loner, pair, pack, swarm, colony, sentry) and each hunting ground a type (training, class, mixed, group of 3 to 4, large group of 4 to 8), and each floor follows the recipe in `DESIGN.md` 9.4. Never give every monster the same group size. The gate of every ground stays quiet. Floor 1's tables are `FLOOR1_HUNTING_PLAN.md` Part 10. Floors 2 and up each get their own `maps/floor<n>_plan.py` (same walled-ground skeleton, `maps/wilds.py`), with one twist of their own (`TWISTS` in `tools/gen_monsters.py`); `python tools/balance.py --check` fails if a planned floor breaks the recipe.
- **Numbers:** per-floor targets live in `tools/balance.py` (all ten floors; `python tools/balance.py --check` must pass, and the monster generator reads it); Floor 1's detailed economy is `tools/gen_economy.py`. Tables in `data/` are generated by them. Change the generator, rerun it, commit both. (The October tables are archived in `legacy/october_tables/`.)
- **Secrets never go in git:** passwords, RSA private keys, payment keys, webhook URLs, SSH keys. Local config files with passwords are git-ignored.
- **Pins:** Canary v3.6.1 (protocol 15.11), OTClient Redemption 4.2. Change a pin only on purpose, and log why.
- **Git:** work on `main` and push directly (Jay is new to pull requests; keep it simple). Commit messages are plain English, e.g. `Add the Floor 1 boss and the Floor 2 unlock`.
- **Testing:** Claude's cloud workspace runs the Linux build of the same server for automated tests. Jay's PC runs the Windows build for playtests.
- **Play-testing in the client (Jay, 2026-11-14: clicking through the client was "not the best use of our time"):** don't drive the client by hand with screenshots. Use the autopilot: `python tools/autopilot.py <route>` (routes in `tools/autopilot_routes/`, client module `client/modules/game_autopilot`). It logs in a Pilot test character, plays the route, and prints a report by place (monsters in sight, next to you, damage, kills) plus screenshots. Needs the server running. Feel and looks are Jay's to judge.
- **Ticking tasks (from REVIEW.md 9.4):** tick a roadmap task only when a test goes through the real game path (the actual event, NPC or map), not just a pure rule. Anything cut from a task becomes a new open task, never just a note.
- **Jay's preferences:** short, plain updates; turn technical work into clear steps he can act on; no code-level instructions.

## File map

| File | Purpose |
|---|---|
| DESIGN.md | The game bible |
| ROADMAP.md | Numbered tasks with "Done when" checks |
| ROADMAP_DONE.md | Finished roadmap tasks (archive, read only when needed) |
| PROGRESS.md | Log: 2–3 lines per finished task (recent entries) |
| PROGRESS_ARCHIVE.md | Older log entries (archive, read only when needed) |
| QUESTIONS.md | Questions for Jay, each with Claude's recommendation (assumed until answered) |
| PLAYTEST.md | Jay's playtest notes |
| ARBITER_REQUESTS.md | The Arbiter's weekly work list with evidence (written by `tools/arbiter/arbiter.py --weekly`; read after PLAYTEST.md) |
| ART_REQUESTS.md | Sprites Jay needs to make with Grok |
| MAP_REQUESTS.md | Real maps needed (placeholders exist meanwhile) |
| WEEKLY_REPORT.md | Weekly / end-of-phase summary for Jay |
| server/ | Canary datapack and config (from task 1.3 on) |
| client/ | OTClient modules (sword-skill bar, floor indicator, cursors) |
| windows/ | Jay's one-click install/start scripts |
| tools/ | Generators, map compiler, name checker, tests |
| tools/board.py | The traffic board: who is working on what, claims, free question and task numbers, `can-restart-live`, `snapshot`, `safe-remove` |
| tools/check_records.py | The records checker for QUESTIONS.md and the roadmap (`--fix`, `--waiting`); old doubled names in `tools/records_legacy.json` |
| maps/src/ | Text map sources |
| data/ | Generated tables |
| docs/ | Old design pack v2.3 (idea bank) |
| legacy/ | Old TFS 1.4.2 setup (kept for reference) |
