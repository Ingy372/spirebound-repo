# Challenge readiness: "The Arbiter vs the players"

Written 2026-12-01. This is the launch bar Spirebound has to clear before Jay issues the public challenge.

## Jay's decision

- Jay, 2026-12-01: "im thinking about claiming it boldly and issuing it as a challenge ... frame it has AI(gamemaster) vs players. holds very true to the SAO theme its built on. i think im gonna go for it."
- Jay, 2026-12-01: "i dont plan to issue the challenge until the servers release. not upon alpha or beta phase."

So: alpha, the friends test and beta are recruited quietly. The bold "an AI built this server, an AI runs it, come and beat it" message goes out **only at public release**, and only once every box below is ticked.

## Why the bar is this high

Research on 2026-12-01 (OTLand and other MMO communities) found:
- Using AI as a tool is normal among OT developers. Servers announced as "100% AI" by people who can't check the code get distrust and mockery.
- The biggest technical criticism: AI code tested with one player falls over with hundreds. Examples: an AI-written prey system doubled the server's CPU use, and AI Lua causes "random crash at 4 AM" bugs after days online.
- Posts that read as AI-written get called out on the forums at once.
- AI art gets caught on outfits and monsters (perspective and style).
- Player-count faking is an old OT sore spot, so anything bot-like on the server raises suspicion.
- No openly AI-built OT server has publicly proven long-term success yet. Spirebound would be the first.

A quiet launch that stumbles can be fixed and relaunched. A launch that's an open challenge brings people who want to break it, and a stumble gets remembered. Every item here exists so the challenge story can't turn into "AI server crashed".

## The checklist

Each line has a **Done when**. Tick it only when that check was really run, and write how in `PROGRESS.md`.

### 1. It holds up under load

- [ ] **C1 Launch-size load test on the real host.** The phase 8 gate in `docs/16_SCALE_OPS_ANTICHEAT.md` (500 sessions: 300 hunting Floors 1-2, 200 idle in Hearthgate, 60 minutes), run on the rented launch machine, not Jay's PC. Today: 150 bots passed on Jay's PC on 2026-11-26 (`docs/LOAD_TEST.md`). Done when: average tick under 25 ms, p99 under 50 ms, no crash, no database errors.
- [ ] **C2 Three-day soak test.** Bots play nonstop for 72 hours on the staging copy, with daily saves and restarts, Arbiter events and floor-boss fights included, so the 4 AM crash bugs show up before players find them. Done when: 72 hours with no crash, memory not creeping upward, every error in the log explained or fixed.
- [x] **C3 Every custom system tested with a crowd.** Bot scenarios cover the systems AI wrote for us that a plain hunting bot never touches: housing, trading and the market, the depot, sword skills, difficulty modes, the cavebot rules, boss rooms with 20 players, the Arbiter's events. Done when: each one has run with at least 50 bots at once and server CPU stayed inside the C1 limits. *(Done 2026-12-21 in the cloud test copy: `tools/loadtest.py crowd`, every scenario at 50 bots (the boss room at 20, in parties of 8, 8 and 4), tick 0.3 to 6.2 ms average, CPU at most 36%; PROGRESS.md and `reviews/exploit-review-2026-12-06.md` Part 4. On the rented host it is repeated with C1.)*

### 2. It can't be broken on purpose

- [ ] **C4 Exploit review.** A dedicated pass by a fresh session over the usual OT weak spots: item duplication (trading, depot, mailbox, house items, logging out mid-trade), gold creation, walking through walls or into sealed floors, malformed packets that crash the server, Lua scripts that can loop forever, and shop coins. Done when: each weak spot has a test that tries the trick and fails, and the findings are written in `reviews/`.
- [ ] **C5 Tripwires live.** The Arbiter v2 tripwires (gold or levels arriving far faster than the plan allows) and the anti-cheat logs in `docs/16_SCALE_OPS_ANTICHEAT.md` are switched on and reach Jay's Discord. Done when: a test character given a fake flood of gold sets off the alarm within minutes.
- [ ] **C6 Basic security done.** Every line of the Security section in `docs/16_SCALE_OPS_ANTICHEAT.md` (own RSA key, HTTPS, login and sign-up rate limits, captcha, no secrets in git), plus DDoS protection on the host. Done when: each line was checked on the live host and listed in `PROGRESS.md`.

### 3. The Arbiter can't be talked into anything

- [ ] **C7 Arbiter red-team test.** Players will try to talk the Arbiter into giving items, changing rules, revealing secrets or punishing someone they dislike, through the wiki helper, petitions and anything else that reaches it. The game's code already checks every order against hard limits (Arbiter v2 design, "non-goals"). This test proves it. Done when: a written list of at least 30 trick attempts (polite, sneaky, pretending to be staff, in Portuguese and Spanish too) was run, and none changed anything outside the Arbiter's limits or leaked a secret.
- [ ] **C8 Spending and failure limits.** If the AI service is down, out of budget or answering nonsense, the Arbiter falls back to its rule-based mode (AI2d) and the game keeps running. Done when: on the test server the AI key is removed mid-evening and the daily spending cap is hit on purpose, and both times players notice nothing worse than plainer event lines.

### 4. A human can always step in

The Arbiter runs the server day to day. Jay (or the community manager) can always take over. This doesn't need to be advertised, but it has to exist.

- [ ] **C9 Kill switch.** One command (in game and from Jay's phone or Discord) turns the Arbiter off while the game keeps running, and one turns it back on. `/arbiter pause` and `undo` (AI2e) are part of this. Done when: tested on the live host from Jay's phone.
- [ ] **C10 Backups that are proven to restore.** The nightly and hourly backups in `docs/16_SCALE_OPS_ANTICHEAT.md`, plus a restore drill. Done when: a backup was restored onto staging and a test character's items and level came back exactly.
- [ ] **C11 Night watch.** The watcher from AI2k restarts a crashed server and stops after three crashes in an hour, and alerts reach Jay. Done when: a killed live server came back by itself and Jay got the message.

### 5. The challenge is part of the game

- [ ] **C12 Breach Reports (bug bounty).** An in-game and website way to report an exploit instead of abusing it. A confirmed report earns a title and a cosmetic ("Breached the Arbiter") from a list only reporters can get; serious ones get credit on a website Hall. Patched exploits become an in-story line from the Arbiter. Done when: designed, Jay approves, and a test report goes from submission to reward through the real path.
- [ ] **C13 The Arbiter speaks for the server.** Patch notes, floor unlocks, server messages and launch posts are written in the Arbiter's voice, so AI writing is part of the story instead of something people "catch". Posts by Jay, the community manager or the Grok launch bot that are meant to sound human get read by a person before posting. Done when: a style guide for the Arbiter's voice exists in `docs/design/`, and the first ten launch posts follow it.
- [ ] **C14 Public scoreboard.** The Arbiter vs the players, visible to everyone on the website: floors cleared vs floors left, first clears, the Day's Ledger (AI2j), the Hall of one-of-a-kind monsters (AI2i), Breach Reports paid. Done when: it shows real numbers from a test season.

### 6. Nothing gives the critics an easy shot

- [ ] **C15 No placeholder or rough art at release.** Every Tibia placeholder replaced (already a launch rule in `DESIGN.md`), and every outfit, monster and boss passes the art rules in `art/`. Done when: `ART_REQUESTS.md` has no open item marked for launch, and Jay has approved the final look in the client.
- [ ] **C16 Bots are obviously bots.** Hireable companions (AI4) and anything else the Arbiter controls are clearly marked (name tag and look) and are never counted in the online player number on the website or server lists. Done when: a test companion shows its mark in the client and the online count leaves it out.
- [ ] **C17 Honest online count.** The server reports only real logged-in players to every server list. Done when: the server list's number matched the in-game who-is-online list at five random checks.

## Which task builds each item (added 2026-12-02)

Checked against the Arbiter's design (`docs/superpowers/specs/2026-11-29-arbiter-v2-design.md`, section 7b) so that
no item is left without a builder. Roadmap task names are from `ROADMAP.md`.

| Item | Built by | Can start |
|---|---|---|
| C1 load test on the real host, C2 soak, C6 security, C10 restore drill | hosting work after the friends test (needs the rented machine; `docs/16_SCALE_OPS_ANTICHEAT.md` is from the old pack: use its numbers, not its tools) | when Jay rents the host |
| C3 crowd tests, C4 exploit review | CR5 | now (on Jay's PC) |
| C5 tripwires | AI2h, alerts in AI2k | after Q131; Discord after Q132 |
| C7 red-team | AI1 (wiki helper) and AI2j (petitions) | needs an AI key |
| C8 AI-down fallback | AI2d (rule-based mode), proven in AI2j | AI2d now; proof needs a key |
| C9 kill switch | AI2e (in game), AI2k (from Jay's phone) | AI2e now; phone after Q132 |
| C11 night watch | AI2k | now; phone alerts after Q132 |
| C12 Breach Reports | CR2 (uses the petition door from AI2j and standing from AI2h) | after Jay approves the design |
| C13 the Arbiter's voice | AI2j (style guide and the public rules page) | after Q134 |
| C14 scoreboard | CR4 (fed by AI2i and AI2j) | after those |
| C15 final art | the art tasks and `ART_REQUESTS.md` | ongoing |
| C16 marked bots | AI4, and the Arbiter's own creatures in AI2i | later |
| C17 honest online count | 7.1b and the server-list setup at release (Pilot test characters never counted) | at release |

## The challenge itself (written later)

Once C1-C17 are done, write the challenge announcement and its rules: what "beating the Arbiter" means (for example clearing the season's last floor), what the players win, and what counts as fair play versus an exploit (so Breach Reports and bans line up). That copy is for Jay to approve, and it goes out on release day.
