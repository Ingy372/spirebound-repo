# Weekly report, 2026-12-24: the week since 21 December

(The 2026-12-21 report is in git history. Details per task: `PROGRESS.md`, `PROGRESS_ARCHIVE.md`, `ROADMAP_DONE.md`. Everything left on Floors 1 and 2, task by task: `FLOORS_1_2_LEFT.md`.)

## The short version

- **Floors 1 and 2 are nearly built.** The list of everything left is in `FLOORS_1_2_LEFT.md`: 9 things need you, 11 need a boss or tester run, 16 are art and 4 are building.
- **Bosses have real mechanics.** You asked for "things to dodge, times to move in closer to the boss, times to move away". Every boss of Floors 1 and 2 now warns before its big moves:
  - red fangs on a tile mean leave it;
  - a patch of pale mint light means stand on it.
- **The spells changed as you asked.**
  - Challenge is its own Vanguard spell, `exeta res`, with Tibia's look.
  - Rally Cry is a party buff.
  - The war banner is a team damage buff.
  - Your approved hand-drawn effects are in the game, and the ones you sent back were redrawn.
- **The people of Floors 1 and 2 wear our own looks.** All 63, plus the three hired companions.
- **Floor 3's design is written** (paper only): its land and town, monsters and bosses, pets, quests, people and rewards, and its twelve secrets.
- **You playtest Floors 1 and 2 this morning** with `PLAYTEST_MORNING.md` (below).

## 1. What's new

**Fights and bosses**
- Boss mechanics on every Floor 1 and 2 boss (FB21's design and build, five steps). The Axe-Lord's numbers stay: six players in about five minutes, as you said.
- Hidden mini-bosses heal to full when nobody has fought them for a minute.
- Floor 1's four hidden bosses were fought by real characters at their posted levels, before and after the new warned attacks (PL2).
- First-kill rewards (FB8):
  - the Last Blow Shard;
  - the First Fall Trophy, an engraved trophy for everyone credited in a floor boss's first kill (your Q191);
  - the weapon glow, which you turned down, was taken out.
- Bullrun Canyon was hunted by a party of three without a death, so Floor 2's last ground passes (R13b done).
- A party carries on when its leader is dead and gone, and party kills count again after the leader leaves.

**Spells**
- Challenge (`exeta res`, level 20, 30 mana) pulls every monster next to the Vanguard, with Tibia's red shimmer.
- Rally Cry gives the party 25% more speed for 8 seconds and shakes off slows.
- The Standard of Defiance gives the party 12% less damage within 4 tiles for 8 seconds.
- Your approved effects and the 24 rank looks are drawn by hand and installed. A new "effect filmer" makes GIFs of spells playing in the real game, so you can judge them as they really look.

**The world**
- Every Floor 1 cave that isn't meant to be dark is lit, and so are Floor 2's. The map build now fails if a cave is left dark.
- A new player's first night is easier: lit roads and trails round Hearthgate, the first two grounds lit, a toad near Toad Pond's gate.
- Floor 2 was walked through the game by day and at night, and every fault seen was put right.
- Floor 1's party caves each have their own plan.
- Ten town houses in Hearthgate got a wing (N3, which you approved).
- Gardens and planters are in the better houses (your Q186).
- The ten new house pieces stand in the estates and manors (HB12).

**Systems**
- Hunting tasks pay experience as well as gold, and there are daily tasks whose pay rises with level (your Q170).
- Ten-minute events (J9).
- Blood Marks and Mentor mode (FB9, FB10).
- Floor 2's shops are filled out (FB5).
- The wiki and website keep a floor hidden until it is unlocked (FB17).
- An inn room costs four weeks' rent to take: 600 gold, not 13,000 (your Q189).
- A companion hire ends one day after you pay, used or not.
- Two more loopholes from the exploit review closed (your Q192).
- "Ask the Arbiter" was pushed for weaknesses and fixed (AI5).
- Our item icons install for every item, not only the Armoury. The approved icons are in the game, including Floor 2's seventeen and nineteen more.
- The climb past level 60 pays (Floor 3 build step 1, your Q178).

**Behind the scenes**
- The night testers fight back when shot from a distance, and their client's art is brought up to date before every run. Old art froze a Vanguard mid-fight.
- The traffic board: a record file held more than 10 minutes can be taken over, so one session can no longer block the others.

## 2. Playtest checklist (under an hour)

Use `PLAYTEST_MORNING.md`: it has the exact commands, places and what to look for. The server is restarted on the latest version first; a session does that, not you. Write notes in `PLAYTEST.md`, or tell Claude in chat, in any words.

- [ ] **A fresh character's first hour** (15 minutes). The Arrival Yard, Registrar Maelis, the Proving with Bramblejaw's fangs, then Hearthgate's letter, `!hunt` and a hunting task. *Look at:* is it always clear where to go? Do the people look right in their new clothes?
- [ ] **The Gate Hound with his new marks** (10 minutes, Test Vanguard): the Howl, the Lunge, the Scorch Circle and the pack. *Look at:* can you read the fangs and the mint light at a glance, and is there time to move?
- [ ] **The spells** (12 minutes, all four test characters on the rat field). *Look at:* is each one clear and pleasant to watch? Does a warning ever look like a heal? Do Challenge and Rally Cry feel like two different spells?
- [ ] **The pony and the Ember Gauntlets** (6 minutes). *Look at:* the pony's throat and neck standing and walking, and the gauntlets' flame upright in every direction.
- [ ] **An inn room** (4 minutes): rent room 1 at The Lantern and Lark for 600 gold. *Look at:* was the price clear before you paid?
- [ ] **The upgrade ladder** (2 minutes): `!upgrade` at level 120 names Floor 2's class armour.

## 3. Waiting on you

From `python tools/check_records.py --waiting` and the approvals page, not from memory.

**Questions: none open.** You answered Q168 to Q194 this week.

**On the approvals page** (`python tools/approvals.py serve`, then open it in your browser): 44 items have no answer yet.
- Art:
  - the Chime Hart's standing set;
  - the Fell Pony beside a Tibia horse in the game;
  - three sheets of Floor 1's rare creatures redrawn;
  - five batches of NPCs already in the game.
- One design: the Axe-Lord's four boss mechanics.
- Two things seen in the real client: an inn room, a Floor 2 house, the manor's banners and chimney smoke.
- 31 maps to look at: Floor 2's finishing pass and caves, Highrest and its outskirts, Floor 1's caves, edges, first night and finishing sweep, the Gate Hound's pit, the rock tops, Toad Pond, the house pieces and the wall fixes.
- Most map items need only a look, not a decision.

**Roadmap tasks only you can do** (12, the ones that matter soonest first):
- the Phase 1 first-hour sign-off (R0), which today's playtest can be;
- choosing the Vanguard's face (WB2);
- the Phase 2 and 4 checklists (2.13, 4.7);
- the hero weapons design (HW1);
- the friends weekend (9.1, 9.3), not urgent while you play alone;
- before launch: the Windows one-click setup check (1.5), the challenge announcement text (CR3), the Android build (6.5b), shop prices (7.3) and a host (10.1).

## 4. Art and map requests

**Art** (`ART_REQUESTS.md`; Claude makes all of it, you only judge):
- **New this week:** Batch FB12 lists the 20 Floors 1 and 2 looks nobody had asked for, the gate before Floor 3's art.
- **Being drawn:**
  - Floor 1's creatures still in Tibia looks: the Keep Warden's mace goes straight up and down;
  - Floor 2's own looks: the Hornguard is redrawn on sketch C;
  - the Dun Fell Pony's neck and head, only where your picture points;
  - the robed riders made to read as seated;
  - the hand finish and a real walk on the eight class looks.
- **Still open from before, all with placeholders that work:**
  - RW (boss rewards and keepsakes);
  - HL10 (the other mounts);
  - WA9 (ascended weapon icons);
  - the once-a-season monsters;
  - the money monsters' banner;
  - SH1 to SH3 (the Spire Shop, off until launch).

**Maps** (`MAP_REQUESTS.md`): nothing new for you. The map sessions did all the map work above. The pictures are on the approvals page.
