# Floor 2 walked in the real client (2026-12-23, evening)

A GM test character on this session's own test server (never the live one) jumped to 101 places in the grounds and on
the roads, 49 in Highrest, the house lanes, the manor and every upstairs, 25 in the caves, and 43 on the Switchback, in the Pass, on
all three labyrinth levels and in the boss hall. One picture each, all looked at. The last 43 were taken twice more:
at real dusk (22:46) and in full night (22:51). Routes: `tools/autopilot_routes/f2w_*.json`
(client set `f2w` in `tools/autopilot.py`). Pictures stay on this PC under `.local/review/walks/`.

## Faults found and put right

| Where | What a player saw | What was done |
|---|---|---|
| Labyrinth, levels 1 to 3 | About half the floor too dark at night to read a boss's marks | Torches and basins on every level: 55%, 43% and 38% of the floor far from a light is now 5%, 1% and 2% |
| The Crowned Aurochs's hall | Lit only at the edges | Candles on its six bone pillars |
| The Pass (Horn Brute) | Black at night, the Brute barely visible | Small lanterns standing on the ground; they are walked over, so the charge and its baits are unchanged |
| The Mesa Wyrm's Roost | Flat blue nothing round the cave | Filled with rock |
| Bone Mesa ramp | A blue sliver beside the ramp | A rock face piece |
| Cutthroat Mesa | A tent standing over the treasure chest | Tent moved one step |
| Gorge ramp by the waterfall pool | Half a boulder with a straight cut side: the "climbers' cairn" of the herd-road quests, which a script places with a quarter of a four-tile rock | A whole stone pile. The herders' hearthstone had the same fault and is a whole boulder now |
| Fleecegate, upstairs | No north wall: the room was open to the thatch | Wall back |
| Larchgate, upstairs | A wardrobe across a bedroom's doorway: nobody could go in | Taken out |

The Fleecegate fault was in the roof builder, so Floor 1 had it too: the Heartkeep's top hall in Hearthgate had lost its
north and west walls. They are back.

`tools/wall_check.py` now finds an upstairs room that opens onto a roof (32 findings when the roof fix is switched off,
0 with it), so the map build fails if it comes back.

## Left as it is

- The open wild country (the Steppe, the plains) is dark at night on purpose; its roads are lit.
- The deep parts of the caves marked dark stay dark.
- A server started by day stays in daylight until its first sunset (about :45 past the hour), so night pictures need a
  server started before that.
