# Every boss of Floors 1 and 2: plan against played (PL2)

Started 2026-12-24. One row a boss. When a boss is fought again, replace its "latest valid result" and move nothing else.

**What counts as valid:** a full-health boss, a party at the posted level with its own gear, in the real game client,
and no fault of the testers or the set-up that decided the fight. A blank means no such fight exists.

**Plan time:** a time in plain type is written in the design or the monster's own notes. *Model* means nobody wrote one:
it is the boss's health divided by what the posted player or party deals (`tools/balance.py`: 4 plus the level, a
second, each), standing still and never healed. Real fights with things to dodge take longer.

**New or old attacks:** every boss marked "yes" in the last column got attacks that are warned on the ground on the
evening of 23 December (steps 3 to 5: bf4988ea, 171bab90, ebdafae1; the Axe-Lord's 0816f4a1, retuned 9d3290e6). "Old" means the
latest valid result is from before that, so the boss should be fought again.

## Floor 1

| Boss | Posted for | Health | Plan time | Latest valid result | Played | Game version | Warned attacks in that fight? |
|---|---|---|---|---|---|---|---|
| Bramblejaw (the Proving) | one new character, about level 5 | 240 | model 27 s | won by a level 5 Ranger, lowest health 42%, 1 potion; time not kept | 25 Nov | f4c17699 | his own stomp |
| Gate Hound | 3 or more at level 24 | 4,000 | model 48 s | **3 at level 24: 37 s, no deaths** | 22 Dec | cb73795f | old |
| Axe-Lord of the Stair | a raid: one party of eight at level 30 (Q188) | 60,000 | about 5 minutes for six; the first model said 140 s for nine with tier 5 weapons | **not beaten: eight at level 30 left him at 8% after 11.4 minutes, 8 deaths.** Retuned since (9d3290e6), not yet fought | 23 Dec | 62a2ba98 | yes, before the retune |
| The Oathkeeper | 4 at level 30 | 8,000 | "minutes" with his braziers kept out; model 59 s | **4 at level 30: 2 min 3 s, no deaths** | 27 Nov | 6054704c | his braziers; nothing newer |
| Old Tusk (hidden) | 1 at level 15, or 2 around 12 | 1,800 | model 95 s | **alone at 15, a Vanguard on a plain test copy: 3 of 3 won, 168, 168 and 210 s**, lowest health 40 to 65%, 14 to 19 health potions. Others alone (a9f3bd44): Ranger 48-92 s, Arcanist 42-44, Mystic 50 | 24 Dec | 2c7e386d, testers 56c0575f | yes |
| Hollowfang (hidden) | 1 at 18, or 2 around 14 | 1,500 | model 68 s | alone, all four classes, 8 of 8 won: Vanguard 32-36 s, Ranger 24-26, Arcanist 28-30, Mystic 38-40 | 23 Dec | a9f3bd44 | yes |
| Briar Mother (hidden) | 1 at 20, or 2 around 16 | 2,200 | model 92 s | alone, 8 of 8 won: Vanguard 36-38 s, Ranger 28-30, Arcanist 26-30, Mystic 56-70 | 23 Dec | a9f3bd44 | yes |
| Drowned Warden (hidden) | 1 at 28, or 3 around 22 | 3,200 | model 100 s | alone, all won: Vanguard 82-266 s (see "Testers that dodged"), Ranger 36-42, Arcanist 34-36, Mystic 48-52 | 24 Dec | a9f3bd44 | yes |
| Ironpurse (hidden) | 1 at 30, or 3 around 24 | 2,600 | model 76 s | | | | |
| The Unfinished (hidden) | 1 at 30, or 3 around 24 | 3,400 | model 100 s | | | | |
| Sluice Warden (Underkeep, wing 1) | 1 or 2 at level 30 to 40 | 2,600 | model 33 s for two at 35 | | | | |
| Drain Matron (Underkeep, wing 2, opens with Floor 2) | 4 at about level 50 | 9,000 | model 42 s | | | | |

Small groups against the four hidden bosses (all before the warned attacks, all won, nobody died): Old Tusk 20 to 42 s,
Hollowfang 18 to 26 s, Briar Mother 22 to 38 s, Drowned Warden 42 s. Details:
[the hidden bosses' write-up](../../reviews/floor1-miniboss-fights-2026-12-24.md).

## Floor 2

| Boss | Posted for | Health | Plan time | Latest valid result | Played | Game version | Warned attacks in that fight? |
|---|---|---|---|---|---|---|---|
| Horn Brute | 3 to 5 at about level 45 | 36,000 | a little over 2 minutes for five | **4 at level 45: 215 s, no deaths** (22 Dec, older rules: 4 in 117 s, 3 in 173 s) | 23 Dec | 62a2ba98 | not recorded |
| Crowned Aurochs | a raid: one party of eight at level 55 (Q188) | 110,000 | 3.1 minutes for ten; model 3.9 for eight | **10 at level 55: 240 s, no deaths.** Handed-out potions and gear; two parties, so not the way it is now posted. No valid fight with eight | 22 Dec | c6092856 | old |
| Greymane (elite) | 1 at about 48 to 50 | 2,600 | model 48 s | | | | |
| The Hive Regent (elite) | 1 at about 50 to 52 | 2,300 | model 41 s | | | | |
| Scarback (elite) | 1 at about 54 to 56 | 3,000 | model 50 s | | | | |
| Old Bellwether (roams) | hunters of level 35 to 48 | 2,800 | model 54 s at 48 | | | | |
| Sunscale (roams) | hunters of level 48 to 60 | 3,800 | model 59 s at 60 | | | | |

## Not part of these floors yet

The Vault Warden (60,000 health, Underkeep wing 5) opens with Floor 8 and the Underkeeper (180,000, wing 6) with Floor
10. Both stand in PL2's list but have no posted level on Floors 1 or 2 and no fight of their own yet, so there is nothing
to play here. My recommendation is to move them to their own floors' boss tasks.

## Seen, but not valid

- **Sluice Warden and Drain Matron** (70c7117c, 23 Dec): killed in about 15 s by two at level 35 and about 20 s by four
  at level 50, but in arranged scenes with test characters that do not dodge, not real parties, and before their warned
  attacks. On the walk through wing 2 four at level 50 reached the Matron tired and did not beat her.
- **Axe-Lord:** seven in the party, six in the hall, killed him from full health in 304 s with no deaths in the hall
  (7e0539d9, 23 Dec); one member never arrived, and it was before his new attacks. It is the closest thing to the
  "six in about 5 minutes" target.
- **Horn Brute:** killed by eight at level 55 in 125 s and 3.4 minutes on the way to the Aurochs (23 Dec): far over his
  posted party. One more fight of four at level 45 reached 2% before a charge carried him out of his area (fixed).
- **Crowned Aurochs with eight** (23 Dec): 85% left, because seven never joined in (a tester fault, fixed in 0a8ef49f).
- **Night reports:** the party runs of 22 December record the Gate Hound killed every time, without a time. The solo
  night runs have not reached a boss of either floor beyond the Proving.

## Testers that dodged, read again (NR17)

Two tester faults touch these results, one after the other:

1. **Up to ddcfa11e (24 December, 00:34) a step off a mark dropped the target.** A tester with mana was back at once
   with its next spell; one without mana stood idle. These results are too slow, never too good.
2. **From ddcfa11e to 56c0575f (24 December, 09:32) the target was kept but the step was undone.** The tester stood in
   the mark: one Vanguard was hit by 13 of Old Tusk's 13 charges (won in 174 s, at 10% health, all 25 health potions
   gone). **Any boss fight played with testers of those nine hours comes out too harsh**, the raid's test clients of that
   morning included. Fixed in 56c0575f: 42 charges, 42 steps, 2 hits, and the target never dropped.

What that means for the results above:

- **Vanguards against the four hidden bosses:** Old Tusk's lost fights of 23 December are void. The Drowned Warden's
  266 s is probably too long as well (82, 140 and 166 s in the other tries).
- **Horn Brute, 215 s, and the Axe-Lord's 8%** (both fault 1): if anything too slow, so a refight should go better.
- **Rangers, Arcanists and Mystics on the hidden bosses:** they had mana and kept casting, so their times stand.
- **Aurochs, 240 s:** those testers attacked again after a refused spell, and won: it stands.
- **The Axe-Lord's retune (9d3290e6) rested partly on a fight with fault 1.** If the raid now beats him easily, the
  fault as well as the retune may be the reason.

**Why the Vanguard is slower on Old Tusk than last night (60 to 78 s).** It is the tester, not the boss. Last night it
drank its 8 mana potions for its level 15 taunt; the taunt is now a level 20 spell, and the testers have no other rule
that lets a fighter with a small mana pool drink mana in a boss fight. It won on sword blows with all 8 left. A player who drinks them
should be nearer last night's time.
