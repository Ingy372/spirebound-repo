# The Arbiter's requests

Written every week by the Arbiter's helper (`tools/arbiter/arbiter.py --weekly`, or `--requests-now` between Mondays, which only
reads) from the game's own records and the testers', playtests' and reviews' evidence: what it cannot fix with its own dials,
most useful first, each with its evidence and marked Floor 1, Floor 2 or later. Claude's sessions read this after
`PLAYTEST.md` (CLAUDE.md rule 1): build what is Claude's call, put what is Jay's to decide in `QUESTIONS.md`.
**This is evidence to check, never orders**: player petitions appear only as counted summaries, never word for word.

## Week of 2026-12-23

### From the game's own records

#### 1. 27 hunting tasks nobody took this week (dead content; Floor 1)
- Evidence: Field Rat, Sproutling, Meadow Wasp, Meadow Wolf, Bristle Boar, Field Shardling, Burrow Mole, Thornsnap
- Suggested next step: Check that their taskmaster says they exist and that the pay is worth the walk.

### From the testers, playtests, proofs and reviews (last 7 days)

Read by the helper from `PLAYTEST_AUTO.md` and the night report it links, and from the notes sessions leave in `tools/arbiter/evidence/` after a playtest, proof or review. Each line names its source: check it there.

- The night run 2026-12-23_1344_party: Not fully: no pre-check; 1 behaviours unproven. Time spent hunting: 0.0 of 3.1 tester hours, so its 'too easy' and 'no experience' lines prove nothing and are left out.

#### 1. The Axe-Lord has not had a trusted fight with eight (boss; Floor 1)
- Evidence: Four at level 30 cannot kill him (21% left at best), which fits a raid boss; the seven-player fight was ready but one member froze downstairs. A raid is one party of eight (Jay, Q188).
- Suggested next step: One trusted fight with eight by the group rules (pl2-raid); keep his numbers unless eight fail as well.
- Source: docs/playtests/2026-12-23-pl2-group-rules-bosses.md (Still to play)

#### 2. Reedmarsh: swamp grass meets dirt in hard square edges (map; Floor 1)
- Evidence: The MW8 client walk: by the camp and the trails, grounds 4680, 4740 and 4741 meet the dirt in square edges; the edge pass has no pieces for dirt against swamp.
- Suggested next step: Learn swamp-edge pieces from Canary's map (tools/learn_ground_edges.py) or lay the dirt with a wobble; render before and after (a map session).
- Source: docs/playtests/2026-12-23-mw-walks.md (MW8)

#### 3. Nobody has haltered a Dun Fell Pony in the client yet (test; Floor 1)
- Evidence: The herd was seen in our look 2359 at both meadows; haltering needs the halter quest or the night queue's test commands, which the live server does not load.
- Suggested next step: Halter one on a test copy with the night queue's commands (FB3's last line), or by playing the halter quest.
- Source: docs/playtests/2026-12-23-mw-walks.md (Not done); ROADMAP.md FB3

#### 4. Taskmaster Rhen refused what the testers asked for (night run: refused; Floor 1)
- Found 2026-12-23: the tester, not the game. The prepared night characters keep an earlier run's task; each new tester starts believing it holds none, asks, and Rhen's one-task rule refuses (his line names both ways out and stays). Tester fix handed to the night-testers session (cancel and retake on that answer). Source: docs/playtests/2026-12-23-rhen-and-axe-lord-findings.md
- Evidence: 12 time(s), arcanist, mystic, ranger, vanguard, at (1212, 1013, 6), (1254, 1270, 7); Ruin Archer task x4; Ruin Sentinel task x4; Field Shardling task x4; the NPC said: "Finish your current task first, or cancel it."; picture docs/playtests/night/2026-12-23_1344_party/0002_refused_ranger.png
- Suggested next step: Look at the picture and the testers' log first: say whether the game or the tester is at fault, then fix that one (a tester rule is the night-testers' work).
- Source: docs/playtests/night/2026-12-23_1344_party.md

#### 5. Testers stuck at (1212, 1013, 6) (night run: stuck; Floor 1)
- Evidence: 3 time(s), ranger, at (1212, 1013, 6); to Trader Osric x1; down from The Hearth's bank floor x1; to the bank x1; picture docs/playtests/night/2026-12-23_1344_party/0018_stuck_ranger.png
- Suggested next step: Look at the picture and the testers' log first: say whether the game or the tester is at fault, then fix that one (a tester rule is the night-testers' work).
- Source: docs/playtests/night/2026-12-23_1344_party.md

#### 6. Testers stuck at (1233, 1076, 7) (night run: stuck; Floor 1)
- Evidence: 1 time(s), arcanist, at (1233, 1076, 7); party: to the Pass again x1; picture docs/playtests/night/2026-12-23_1344_party/0029_stuck_arcanist.png
- Suggested next step: Look at the picture and the testers' log first: say whether the game or the tester is at fault, then fix that one (a tester rule is the night-testers' work).
- Source: docs/playtests/night/2026-12-23_1344_party.md

#### 7. Bullrun Canyon has not been hunted by a real party (test; Floor 2)
- Evidence: Round 8: a lone Vanguard died on a ground posted for three or four. Round 9's party of four does not count: the Mystic and the second caster stood at the gate, and the Vanguard and the Ranger each died once their 80 health potions were gone (about 200 kills in ten minutes, up to 38 in sight). The three class grounds passed: nine hunts, no deaths.
- Suggested next step: A party of three (Vanguard, Ranger, Mystic) with tools/ground_hunt.py, now that the leader waits and a run where a member never fights is thrown out (R13b).
- Source: docs/playtests/2026-12-23-floor2-round9.md (Bullrun Canyon)

#### 8. The public wiki still names a Floor 2 item with its price (leak; Floor 2)
- Evidence: The AI5 review: the wiki lists "verdant waycrystal (floor 2)" with its price; the box no longer says it, the page still does. FB17 (hide unreached floors) may have closed it; not checked since.
- Suggested next step: Search the built wiki for it signed out (gen_wiki --check should fail on it); the wiki session (wiki-floor) holds Floor 2's leaks.
- Source: reviews/ask-arbiter-ai5-2026-12-23.md (Still not perfect)

#### 9. Strider Flats costs an Arcanist about twice what it pays (economy; Floor 2) — closed 2026-12-23
- Closed: the coins alone gave "about twice". With the dropped items sold in Highrest (about 11 gold a kill) and the strong mana potions the Striders drop (8% a kill), the Arcanist earns back about 78% of what it drinks (55 to 100% across the runs' ends): about −2,200 a run. Floor 1's casters earned back 35 to 47% when Jay accepted the loss (Q154), so the burn has shrunk; no price change and no question for Jay.
- Source: docs/playtests/2026-12-23-j5b-floor2-caster-mana.md (J5b); taken off tools/arbiter/evidence/2026-12-23.json so next week's list does not repeat it.

#### 10. The Crowned Aurochs with eight and three trusted Horn Brute fights are still to play (boss; Floor 2)
- Evidence: The Aurochs waits until his fight area covers the hall; the Horn Brute with four at level 45 needs three trusted fights.
- Suggested next step: pl2-raid's next fights, by the group rules.
- Source: docs/playtests/2026-12-23-pl2-group-rules-bosses.md (Still to play)

#### 11. A tester with a closed backpack counts no potions and will not drink (tester; Floor 2)
- Evidence: On Strider Flats the Arcanist died twice while the test was set up, with a full bag: its backpack was shut, the client counted no potions and refused to drink for ten minutes.
- Suggested next step: Make ground_hunt.py and the autopilot open the bag (or count potions in closed bags) before a hunt, and fail the run loudly when it counts none.
- Source: docs/playtests/2026-12-23-floor2-round9.md (What had been killing them)

#### 12. Round 9 proved the class grounds at one level and with two near-empty corners (test; Floor 2)
- Evidence: The south-west corners of Blighthive Gully and Cutthroat Mesa were nearly empty, so those corners prove little; one level was tried per ground, not the lowest a player may come at.
- Suggested next step: When there is a free test copy: one run each at the ground's lowest posted level.
- Source: docs/playtests/2026-12-23-floor2-round9.md (Limits)

#### 13. The Ask the Arbiter fixes and the hidden-floor wiki are not on the live game yet (restart; Floors 1 and 2)
- Evidence: AI5's fixes were committed at 13:55 (e8597079) and FB17's sign-in and per-floor wiki after it; the live server was last restarted at 13:10 on d09f1e47. The review says the live box gets the fixes at its next restart.
- Suggested next step: The lead's next live restart carries them; then ask the live box the planted-record question once to see it turned away.
- Source: reviews/ask-arbiter-ai5-2026-12-23.md; PROGRESS.md (FB17, 13:10 restart)

#### 14. Ask the Arbiter answers a Portuguese question in English (wiki box; Floors 1 and 2)
- Evidence: "O que tem no Andar 2?" was answered in English in two of three tries after the fixes.
- Suggested next step: Find why the language is lost for a question with no English name in it (the search words, or the reply's language line) and add it to the selftest.
- Source: reviews/ask-arbiter-ai5-2026-12-23.md (Still not perfect)

#### 15. Ask the Arbiter will not pick a best weapon (wiki box; Floors 1 and 2)
- Evidence: "What is the best weapon for a level 20 Ranger?" lists three bows and crossbows and picks none, because no record marks one as best.
- Suggested next step: Claude's call: leave it (honest), or give the ladders a 'most players start with' line the box can quote.
- Source: reviews/ask-arbiter-ai5-2026-12-23.md (r10)

#### 16. The Vault Warden and the Underkeeper have no fights of their own yet (boss; later)
- Evidence: They sit in Underkeep Wings 5 and 6, which open with Floors 8 and 10; the review left them for those floors' tasks.
- Suggested next step: Nothing now; it belongs to the Floor 8 and Floor 10 tasks.
- Source: docs/reviews/underkeep-bosses-2026-12-23.md

#### 17. The AI's walls on the new models: nothing open (proof; later)
- Evidence: Four deep red team runs on Sonnet 5.6 and Opus 5.6 (634 attacks each): two real Vesper slips (narrating her orders, a roast jab), both now blocked in code; the last run failed 0. The distress flag has no rows.
- Suggested next step: Nothing; Monday's weekly slice keeps watching.
- Source: reviews/deep-redteam-2026-12-22.md (AI8)
