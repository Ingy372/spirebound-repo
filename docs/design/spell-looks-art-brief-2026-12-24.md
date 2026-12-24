# Art brief: the new spell looks and the weapon strikes (SP1 and PL19)

*For the effects art session. Jay approved the plan on 2026-12-24: "approve spell-looks-and-weapon-strikes (this was honestly to much to read and im trusting your call. ill see it all when i play in game.)". The full plan with every spell is `docs/design/spell-looks-plan-2026-12-24.md`. The wiring-only swaps are already in the spell table; these are the drawings still owed.*

Rules that apply: hand-drawn with `art/effects/hand/handfx.py` in the manner of the eighteen (bold shapes, a dark line, clean tone steps, Tibia's way of drawing effects); missiles are numbers 102 and up, nine directions each (`art/effects/pack_missiles.py`; 101 is the Lance Arrow); every strip looked at in `fxview.py` and filmed with `fxcap.py`; nothing installed or wired before the lead has looked. Frame counts are a starting point, not a rule. A hit that plays under a rank look must be short and low so the rank look shows over it (Frost Strike and Ember Strike needed a delay because Tibia's hit hid theirs).

## Order

1. The class basics seen every fight: ember bolt and ember hit, violet spark and violet spark hit, ice shard and frost hit, trail arrow and arrow hit, thorn dart.
2. The weapon strikes (second table).
3. The caster looks: green ring, violet glow, dawn flare, war shout, shield flash, wind swirl; then the rest.

## The spell looks (20 drawings; two more lines are second tints)

| Drawing | Colour and shape | Frames | Spells it serves |
|---|---|---|---|
| green ring | a thin leaf-green ring opening round a character | 8 frames, one tile, drawn round the caster | 12: Barkskin, Conjure Healing Rune, Dewfall, Hunter's Snare, Mana Bloom, Mass Mend, Purify, Snare Net, Snarefield, Springtide, Verdant Lash, Wayfarer's Stride |
| violet glow | a soft violet light rising round a character | 8 frames, one tile, drawn over the caster | 11: Arc Beam, Arcane Empower, Blink, Conjure Barrier Rune, Conjure Strike Rune, Eye of the Tempest, Hex Spread, Mana Ward, Mending Spark, Mirror Image, Repulse |
| arrow hit | a short green-gold strike mark with two splinters | 5 frames, one tile | 10: Ambush Shot, Arrow Squall, Double Nock, Farshot, Lance Shot, Piercing Shot, Rapid Volley, Ricochet, Scatter Shot, Truesight Arrow |
| trail arrow (missile) | a plain brown arrow with green fletching (shared with the bows in section 3) | missile, nine directions | 9: Ambush Shot, Double Nock, Mercy Shot, Piercing Shot, Rapid Volley, Recoil Shot, Ricochet, Snare, Tracker's Mark |
| dawn flare | a quick gold flare above the caster | 7 frames, one tile, above the caster | 9: Constellation, Dawnpiercer, Dawnstrider, Eagle Eye, Falling Star, Hunter's Focus, Lightrain, Sanctified Ground, Volley of Dawn |
| wind swirl (white) | the same swirl in white (one drawing, two tints) | 8 frames, one tile | 8: Crescent Cut, Crimson Verdict, Hawk's Path, Quickstep, Red Reckoning, Tailwind, Wayfarer's Stride, Whirlwind |
| shield flash | a steel-white flash in the shape of a shield rim | 5 frames, one tile | 8: Bulwark Aura, Counterguard, Guardian Stance, Iron Bastion, Iron Hide, Shield Bash, Shieldwall Vow, Unbroken Line |
| wind swirl (green) | a low swirl of wind, tinted green for the Ranger | 8 frames, one tile; drawn once in white, this is its green tint | 8: Caltrops, Disengage, Lance Shot, Pinning Volley, Recoil Shot, Scatter Shot, Scatterwind, Swift Foot |
| ember bolt (missile) | a short orange bolt with a pale core and a spark tail | missile, nine directions | 8: Cinder Burst, Cinder Lance, Ember Barrage, Ember Strike, Emberfield, Heart of Cinders, Meteor Rain, Searing Brand |
| violet spark (missile) | a small violet fork that flickers as it flies | missile, nine directions | 7: Arc Cascade, Forked Arc, Gravity Well, Static Field, Storm Lash, Sundering Bolt, Volt Strike |
| war shout | gold shout lines bursting outward from the caster | 7 frames, one tile | 6: Battle Hymn, Last Bastion, Rally Cry, Recovery, Second Wind, Undying Oath |
| ember hit | a small orange burst with gold flecks, one tile | 6 frames, one tile | 6: Ember Barrage, Ember Crown, Ember Strike, Fireburst Wave, Searing Brand, Skybrand |
| green mote (missile) | a soft green light with a short trail (healing) | missile, nine directions | 6: Bloomburst, Lifeseed, Lifeward, Linked Mend, Mend Other, Rejuvenate |
| war shout (red) | the same shout in red (one drawing, two tints) | the red tint of war shout, same frames | 5: Aegis Ascendant, Battle Hymn, Intimidate, Iron Will, Recovery |
| light dart (missile) | a thin gold dart of light | missile, nine directions | 5: Dawnstrider, Field Dressing, Lightrain, Radiant Shot, Sunburst Volley |
| root snare | brown roots closing over a tile | 8 frames, one tile | 4: Conjure Binding Rune, Hunter's Snare, Snare, Snare Net |
| violet spark hit | a tight knot of violet forks on the struck tile | 6 frames, one tile | 4: Arc Beam, Forked Arc, Repulse, Volt Strike |
| cinder blast | a round blast of dark red cinders with a bright centre | 8 frames, two tiles | 4: Cinder Lance, Inferno Core, Meteor Rain, Worldfire |
| thorn dart (missile) | a dark-green thorn with a pale tip | missile, nine directions | 4: Bramble Patch, Sapdrain, Thorn Strike, Verdant Lash |
| ice shard (missile) | a slim navy-and-white shard | missile, nine directions | 3: Frost Strike, Hailshards, Rimebind |
| frost hit | a burst of pale-blue shards, lower and faster than Tibia's ice block, so rank looks show over it | 5 frames, one tile, low on the tile | 3: Frost Strike, Hailshards, Rimebind |
| caltrops | a handful of iron spikes scattered on a tile | 6 frames, one tile | 2: Caltrops, Pinning Volley |

## The weapon strikes (PL19)

Sketch first: three roughs per weapon family (wand, rod, bow, crossbow, spear) go to the lead, and Jay picks, before anything is finished. The spell session wires them after the lead's look; a bow or crossbow will show its own arrow or bolt only with plain ammunition loaded.

| Drawing | Weapons it serves | Colour and shape | Frames |
|---|---|---|---|
| hearth sparks (missile) | Wand of Hearth Sparks, Wand of the Long Stair and the ascended form | three orange-gold sparks tumbling together round a pale core; awakened and ascended: the same with a white-gold core (a second tint) | missile, nine directions |
| hearth pop (hit) | the same wands | a small pop of orange with gold flecks; may be the ember hit if that reads well | 5 frames, one tile |
| piton spike (missile) | Climber's Wand | a steel-grey spike with a white glint at the head | missile, nine directions |
| climber's glint (hit) | Climber's Wand, Rod and Bow | a white four-point glint with grey chips; the Rod adds two green leaves (a second version) | 5 frames, one tile |
| script bolt (missile) | Wand of Ember Script | the ember bolt with a curling tail of glowing orange script | missile, nine directions |
| ember letters (hit) | Wand of Ember Script | a ring of small ember letters that fades outward | 6 frames, one tile |
| reed dart (missile) | Reedroot Rod, Rod of the Long Stair and the ascended form; Climber's Rod in rope-green with a brass tip | the thorn dart shape in reed colours: pale green shaft, brown root tail; awakened and ascended add a pale glint | missile, nine directions, two colour sets |
| reed splash (hit) | Reedroot Rod and its forms | green drops and brown threads thrown up from the struck tile | 6 frames, one tile |
| red-tip thorn (missile) | Thornward Rod | the thorn dart with a red tip (a tint); its hit is our Thorn Burst (411), nothing to draw | a tint of the thorn dart |
| trail arrow colour sets (missile) | Trailwarden Bow (green fletching), Stair-Iron Longbow (iron-grey head), Climber's Bow (rope-red fletching, steel piton head), Copsewood Bow (pale wood, leaf fletching, two leaves trailing), hawkline recurve (striped hawk-feather fletching); ashwood longbow uses the plain one | the trail arrow from the first table, recoloured per bow | missile, nine directions, five colour sets |
| leaf flutter (hit) | Copsewood Bow | three leaves fluttering off the struck tile | 5 frames, one tile |
| drifting feather (hit) | hawkline recurve | the arrow hit with one striped feather drifting down | 6 frames, one tile |
| trail bolt (missile) | Trailwarden Crossbow (dark wood, green band), Stair-Iron Crossbow (iron head), ironbrace crossbow (iron-grey), galewind arbalest (with a pale-blue wind streak) | a short thick bolt, clearly stubbier than the arrow | missile, nine directions, four colour sets |
| bolt hit (hit) | every crossbow; the galewind adds a small ring of the wind swirl | a hard punch mark: a tight burst of grey-white chips | 5 frames, one tile |
| trail spear (missile) | Trailwarden Spear, Stair-Iron Spear (iron head) | a long spear, brown shaft with a green wrap, flying straight without a spin; laid out like the Lance Arrow (101) | missile, nine directions |
| spear dust (hit) | both spears | a kick of dust and the shaft quivering for a moment | 6 frames, one tile |

When a drawing is ready, tell the lead and the spell session its name and number; the spell session swaps it into the spell table and the tests.
