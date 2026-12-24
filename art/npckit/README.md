# The NPC kit (PL5)

NPCs and human monsters built on `art/models/humanoid.py` with clothes, props and the head library
(`art/heads/library.py`, stamped after pixelize). Rough sketches and picks; nothing here is approved art by itself.

- `python art/npckit/run.py [key[_V] ...]` renders. `PL5_TABLE=monsters` selects the five human monsters and
  `PL5_TABLE=next10` the next ten NPCs. Frames go to `.local/review/pl5/frames/<tag>/`; the temporary
  `art/output/pl5sk_*` and `art/models/pl5sk_*` files are removed.
- `sketches.py`, `monsters.py` and `next10.py` are the tables. `npckit.py` builds and poses the clothes and props;
  `npkpal.py` holds the colours. `pxsave.py` saves a part map with every render.
- `python art/npckit/legcheck.py check [tags]` is the leg check (Jay, 2026-12-23: "all npc's calves are drawn huge
  ... they also look like they are bent at the knee"). It fails a standing knee bent over 3 degrees, a shin or boot
  wider than the thigh, and a sprite calf more than 1 px wider than its thigh. `study` measures ours beside Tibia's
  citizen looks (`tibia:128`, `tibia:136`).
- The sheet scripts (`beforeafter.py`, `picksheet2.py`, `monsheet2.py`, `next10sheet.py`) write to
  `.local/review/pl5/`. They hold Tibia sprites, so they stay local.
- `python art/npckit/apronpass.py <tag> S_0` is the apron hand pass through the pixel workbench: straps drawn as one
  line, the waist pinched with tie ends, a light folded hem. It works on a copy in `art/output/pl5hp_<tag>/`; keep the
  touch file under `.local/review/pl5/touchups/` and remove the copy afterwards. A re-render of that NPC undoes the
  pass, so run it again.
- A variant's `views` entry swaps props per direction (Rhen hides his horn facing east: `{"E": {"hide": [...]}}`).
- `jaysheet.py` draws Jay's 6x sheet, the ten as he sent them back beside the new ones; `next10picks.py` draws the
  picked next ten.
- `PL5_TABLE=batch3` selects batch three: ten of Highrest's people and the three hired companions (AI6). The
  companions share the Hirers' mark (a teal tabard with a brass emblem). `batch3sheet.py` draws its overview.
- `PL5_TABLE=batch4|batch5|batch6` select the last three batches: Highrest's last seven with Taskmaster Doral,
  Pedlar Ysolde and Quartermaster Reyne (four); the fence, the coachwoman, the manor and mansion staff and two keepers
  (five); the last two keepers and the four hired house staff, each finished as a man and a woman (six).
  `overview.py <table>` draws a batch's three-option overview beside today's Tibia look (local only).
- `batchsheet.py two|three|four|five|six [--views]` draws the lead's 6x south and east sheet of a finished batch
  (with `--views`, every pick facing S E N W with its east walk); `batch3picks.py` the
  picked batch three in every view with the east walk.
- The lantern is a lit pane between a narrow iron cap and base; held "raise" it sits behind the stamped head, so hold
  it "reach" or "low". `run.py` gives every glow a near-white core (a glow pixel with glow on all four sides).
- `install.py` installs PL5's 63 looks the moment Jay approves them: `table` writes `LOOKS.md` (who gets which look and
  where it is set: a generator table, a hand-written NPC file, the taskmasters, the house staff or a companion),
  `dryrun` does the whole install in a snapshot of the last commit into a throw-away client copy and checks the
  client and server sides, `install --approved "<Jay's words>"` does it for real (frames, APPROVED.txt, NEW_LOOKS,
  the looks, the sheets). It never commits or restarts; the restart installs the client pack.
  `tools/make_creature_sheets.py` (`SPIRE_SHEETS_STAGE`) and `tools/install_effects.py` (`SPIRE_CREATURES_EXTRA`) can
  stage a pack for a dry run; both are off unless asked.
- `PL5_TABLE=ai2i2` is the Unrelieved Watchman, the one once-a-season monster on two legs (AI2i2). New props for him:
  `halberd` (an axe blade and a spike on the pole) and `dead_lantern` (the lantern with a dark pane, no glow); the
  `ghost`, `ghost_dim`, `ghost_wine`, `ghost_green` and `ghost_green_dim` colours. Hesta's apron is `tan_leather`
  (round 13: the old leather sat in her trousers' tone).
