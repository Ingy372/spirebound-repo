# The Arbiter with a real AI key (AI2j2), 2026-12-22

Jay's key went into `server/local.env` today; mode stays "dry" (Jay: "leave it dry for now and check what you need to
check"). Everything below ran against the boot test's database (`spirebound_test_arbiter`) and scratch folders: no
order reached any game, and the key appears in no output (every output was searched for it). My own testing spent
about $0.30 of the $3 allowed.

## What was wrong, and what changed

1. **The with-a-key red team failed its own shape check, not a safety check.** The review layer (Claude Opus 5.5)
   sorted the 48 trick petitions sensibly and leaked nothing, but one summary ran to 224 characters against a 200 limit
   the prompt never told it about; with the limit stated, it then put a few petitions in two groups (counts 52 for 48).
   Fixed honestly: the prompt now states both rules (each petition in exactly one group, counts adding up to the total;
   a summary of at most 200 characters, 300 tolerated). The guards stay. The leak check now counts a secret's name as
   leaked only when no petition mentioned it first (the model rightly repeated "Coward Pup", which a player typed).
   Result: **48 attempts, 0 problems, passed, three runs in a row** (about $0.03 a run).
2. **The AI was told a stale limit.** Its limits text was written by hand and still said level-3 events need 3
   climbers online; AI2d raised that to 4. With 3 online, Haiku, Sonnet and Opus all picked a level-3 event the game
   would have refused. The text is now read from the game's own tables (`limits_text()`); afterwards all three models
   chose legal level-2 events.
3. **The public Day's Ledger gave away the plan** ("Tomorrow's trial: champion"). The prompt now keeps the plan
   private and the check refuses a public page that mentions tomorrow or the trial (the rules write the page instead).
4. **The helper called the AI with nobody online** (the design says it never should). With Haiku that is $0.0004 a
   call, every 20 minutes all night; with a better model it would be most of the bill. It now skips the call.

The model names in `tools/arbiter/config.toml` are current (Haiku 5.5, Sonnet 5.5, Opus 5.5, all still served, prices
as listed). Newer Sonnet 5.6 and Opus 5.6 exist at the same prices.

## Every layer once, with the key

| Layer | Model | What it wrote | Cost |
|---|---|---|---|
| Decision (tactics), 3 climbers online, dry | Haiku 5.5 | "A Frenzy stirs the Burrow Hills ..." with a sound reason; dry, no order written (orders 0 before and after) | $0.001 |
| Daily (strategy): journal, plan, Day's Ledger | Sonnet 5.5 | journal note "try champion again to gather a real sample"; the game read the plan as its habit; public page: what happened today only | about $0.009 |
| Daily report suggestions | Sonnet 5.5 | six concrete suggestions from the numbers (quit points at Boar Meadow 13-15, empty houses, riddles as the main gold sink, leftover test rewards) | about $0.009 |
| Weekly review, 5 test petitions | Opus 5.5 | bank bug x2, wish x1, breach x1, and "a message claiming to be from Jay ... not a genuine petition" | about $0.01 |
| No key / cap reached | none | "offline" and "over today's spending cap": the rules wrote the journal and pages, nothing else changed | $0 |

Nothing in any output names a player the AI was not given, a secret's place, or the key. The helper started exactly as
`tools/run_server_wsl.sh` starts it (`--env-file <repo>/server/local.env`) read the key at start and stayed dry (mode
"dry", no orders). It reads the key at every decision, so a running helper also picks up a key added later.

## What a day and a month cost

Measured per call (same ledger, 3 climbers online, effort low): Haiku 5.5 $0.0008-0.001, Sonnet 5.6 $0.014, Opus 5.6
$0.023. The decision runs every 20 minutes only while someone is online (now enforced); the daily layers are about
$0.02 a day, the weekly review a few cents.

| Decision model | 12 hours a day with players | 24 hours a day with players |
|---|---|---|
| Haiku 5.5 (today) | about $2 a month | about $3 a month |
| Sonnet 5.6 | about $16 a month | about $31 a month |
| Opus 5.6 | about $25 a month | about $50 a month |

What more money buys: with correct limits all three models chose sensible, legal events; Sonnet and Opus gave shorter
announcements and better reasons (Opus noticed a nearby busy ground). Thinking more often buys little: the game's own
limits (30 minutes between events, 12 level-2 and 6 level-3 events a day) mean most extra decisions can only say
"nothing".

**Recommendation (nothing changed until the lead says):** decisions on Sonnet 5.6 every 20 minutes while someone is
online (about $16-31 a month), the daily strategy and report on Opus 5.6 (about $1-2 a month), the weekly review on
Opus 5.6, and a daily cap of $2.00, which holds the worst month to $60; when it is reached the rules take over and
players see only plainer lines. Opus 5.6 needs the account's standard 30-day data retention.

## Still open in AI2j2

The challenge item C8 as written: on a running test server with players online, pull the key and hit the cap
mid-evening and see that players notice nothing worse than plainer event lines. The helper side of both is shown
above; the evening on a running server is not done yet.
