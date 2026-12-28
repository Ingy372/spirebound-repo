-- Spirebound spells. The design (why each spell exists, unlock curves, visuals) is docs/design/spells.md;
-- this file is the data. scripts/spirebound/spells.lua turns each row into a castable spell.
-- Spells unlock automatically at their level (no trainer, no gold; Jay, 2026-11-08).
--
-- Row fields
--   voc    "all" or a list of base vocation ids (1 Arcanist, 2 Mystic, 3 Ranger, 4 Vanguard); promotions inherit
--   level  a number, or for shared spells a table { [voc] = level } (each vocation learns them at its own pace)
--   cd     own cooldown in seconds; the group cooldown comes from the spell's group (see GROUP_COOLDOWN)
--   scale  what the numbers grow with: "magic" (default), "melee", "distance" or "level"
--   min/max/base  damage or healing = level/5 + scale*min + base  ..  level/5 + scale*max + base*2
--   cast / shoot / effect  the three visual layers: on the caster, the projectile, the impact on each tile/target
--   lostArt  floor whose story quests teach it (never level-unlocked)
-- Extra mechanics (2026-11-16 pass, docs/design/spells.md section 3.5):
--   anim     how an area spell plays out: "burst" (rings outward), "sweep" (rows away from you), "spiral" (around you),
--            "rain" (random tiles over a second); step = milliseconds between stages
--   delay / warn   the spell lands `delay` ms after the cast; `warn` is the marker shown on the tiles meanwhile
--   hits / hitGap  several projectiles in a row at one target
--   chain    { jumps, range, falloff }: the hit jumps on to nearby monsters
--   fork     { share, looks }: the hit waits for the shot to land, then forks strike the eight tiles around it for that
--            share of the hit (Jay, 2026-12-27: "strike an area around the dart"); looks: one picture per tile, in the
--            order of SpireSpells.FORK_TILES (none: the row's effect on all of them)
--   push / root / leech / vuln / execute / opener   riders on a hit (knock back, pin, heal the caster, armour break,
--            more damage on wounded / untouched targets)
--   dashTo   leap next to the target first
--   evolve   { { level, ...visual fields } }: the spell looks bigger once the caster reaches that level
-- SP2 (2026-12-21):
--   gains    { { level, name, text, set = { fields } } }: the spell learns something at that level (no new button)
--   finale   { mult, shoot, effect }: the last of several hits is a heavier one; extraMana: more mana from then on
--   untilLevel / becomes   the spell stops at that level, replaced by the named one
--   big      true: a big moment of its class (the unlock gets one more beat)
--   ranks    true: a signature spell that grows by being cast; "ward": a mana shield that does (lib/spirebound/spell_ranks.lua)
-- SP3 (2026-12-25): looks of their own
--   elements { type, type, ... }: every hit is dealt in these elements, an equal share each (Elemental Chaos); `effects`
--            and `warns` list one look per element, dealt out over the tiles in turn
--   lead     the tile look starts this many ms before the hit, so a falling thing lands as the damage does (needs delay)
--   hitOnce  a spell of several hits shows its look on the first only (the drawing holds them all)
--   show     { { fx =, at = "caster" | "centre", ms =, area = } ... }: further looks played once per cast; area = the
--            shape of tiles round that spot it stands on
--   retired  "Other Spell": folded into that spell; the row stays in the list so the ids after it do not move

SpireSpells = {}

-- The creatures within rx tiles across and ry tiles up and down of pos, on its floor, read tile by tile (ry defaults to
-- rx; playersOnly keeps players). Every spell, heal and aura finds its targets here. Played 2026-12-22: Game.getSpectators
-- missed a monster that had just appeared and not yet moved (a first Rally Cry turned nothing) and named creatures
-- outside the radius asked for; the tiles themselves are always right.
function SpireSpells.around(pos, rx, ry, playersOnly)
	ry = ry or rx
	local list = {}
	for dx = -rx, rx do
		for dy = -ry, ry do
			local t = Tile(Position(pos.x + dx, pos.y + dy, pos.z))
			for _, c in ipairs(t and t:getCreatures() or {}) do
				if not playersOnly or c:isPlayer() then
					table.insert(list, c)
				end
			end
		end
	end
	return list
end

-- Group cooldowns in milliseconds (Tibia's standard: attack 2 s, healing 1 s, support 2 s).
SpireSpells.GROUP_COOLDOWN = { attack = 2000, healing = 1000, support = 2000 }

SpireSpells.BLANK_RUNE = 3147

local A, M, R, V = 1, 2, 3, 4

-- Spirebound's own spell effects, made with the Blender pipeline (art/effects, installed by tools/install_effects.py).
-- Ids start above the engine's own (which end at 309).
SpireFx = {
	STEEL_ARC = 401, -- crimson-edged steel slash
	SKYREND = 402, -- tall golden sword falling from above
	OATH_HALO = 403, -- golden ring around a character
	GROUND_CRACK = 404, -- stone bursting out of the ground
	WAR_BANNER = 405, -- a planted crimson banner
	LIGHT_NEEDLES = 406, -- needles of light falling
	SUN_SIGIL = 407, -- a sun breaking out of the ground, one tile: healing ground and Dawnstrider's aura only, never a warning
	VIOLET_BOLT = 408, -- lightning striking from above
	METEOR = 409, -- a meteor landing
	EMBER_PILLAR = 410, -- a column of fire
	THORN_BURST = 411, -- thorns bursting out of the ground
	LEAF_WARD = 412, -- a leaf-green bubble around a character
	ICE_SPIRES = 413, -- ice crystals erupting
	BLOOM = 414, -- a flower of light opening
	CLASH = 415, -- the starburst of an elemental clash
	VOID_PULL = 416, -- violet swirl pulling inward
	EMBER_SIGIL = 417, -- orange warning circle
	FROST_SIGIL = 418, -- teal warning circle
	-- 419 to 423 are SpireFxNext. The signature spells' rank looks, hand-drawn (rank 2 one tile, rank 3 two tiles; a
	-- rank 3 look plays instead of the rank 2 one).
	HEAVY_FALL = 424, HEAVY_FALL3 = 425, -- Heavy Strike: on the struck tile
	WHIRL_RING = 426, WHIRL_RING3 = 427, -- Whirlwind: on the caster's tile
	SPLIT_TEETH = 428, SPLIT_TEETH3 = 429, -- Earthsplitter: on each tile of the split
	EMBER_BURST = 430, EMBER_BURST3 = 431, -- Ember Strike: on the target
	FIRE_LICK = 432, FIRE_LICK3 = 433, -- Fireburst Wave: on each tile of the wave
	ARC_NODE = 434, ARC_NODE3 = 435, -- Arc Beam: on each tile of the beam
	PIERCE_BURST = 436, PIERCE_BURST3 = 437, -- Piercing Shot: on the target
	SCATTER_RAIN = 438, SCATTER_RAIN3 = 439, -- Scatter Shot: on each struck tile
	GLANCE_SPARK = 440, GLANCE_SPARK3 = 441, -- Ricochet: on each creature the shot jumps to
	FROST_BURST = 442, FROST_BURST3 = 443, -- Frost Strike: on the target
	MEND_RISE = 444, MEND_RISE3 = 445, -- Mend Other: on the healed character
	RIME_TEETH = 446, RIME_TEETH3 = 447, -- Frost Wave: on each tile of the wave
	BOSS_DANGER = 448, -- a boss's "leave this tile" mark (read by lib/spirebound/bosses.lua)
	BOSS_SAFE = 449, -- a boss's "stand here" mark
	STAR_WARNING = 450, -- gold light spreading as a star comes down: the Ranger's "this tile is about to be hit" (0.72 s)
	VIOLET_HIT = 452, -- Volt Strike's hit
	ARROW_HIT = 454, -- Piercing Shot's green-gold strike
	-- 455 to 475: drawn by Fable, Jay's yes on 2026-12-26
	HEARTH_POP = 455, -- the Wand of Hearth Sparks' hit (455 to 457: scripts/spirebound/weapon_strikes.lua)
	BOLT_PUNCH = 456, -- the Trailwarden Crossbow's hit
	SPEAR_DUST = 457, -- the Trailwarden Spear's hit
	TWIN_THUNK = 458, -- Double Nock: two arrows side by side in the target
	SUNDER_BREAK = 459, -- Sundering Bolt: a shell of violet glass round the target splits
	SUNDER_GATHER = 460, -- Sundering Bolt: sparks gather on the caster
	GREEN_BLOOM = 461, -- Bloomburst: small green flowers at the friend's feet
	RED_BURST_A = 462, RED_BURST_B = 463, RED_BURST_C = 464, -- Bloomburst: red flowers that burst, three arrangements
	LEAFWINGS = 465, -- Rejuvenate: leaf-winged moths winding up round the friend
	ROOT_CLASP = 466, -- Worldroot: thin roots round the feet of each person healed
	-- Winter's Breath: one storm in nine pieces, row then column, two tiles apart round the caster
	WINTER_STORM_00 = 467, WINTER_STORM_01 = 468, WINTER_STORM_02 = 469,
	WINTER_STORM_10 = 470, WINTER_STORM_11 = 471, WINTER_STORM_12 = 472,
	WINTER_STORM_20 = 473, WINTER_STORM_21 = 474, WINTER_STORM_22 = 475,
	-- 476 to 489: drawn by Fable, Jay's yes on 2026-12-26 (evening)
	SCATTER_STICK_A = 476, SCATTER_STICK_B = 477, -- Scatter Shot: short arrows stand in the ground on each tile (two arrangements)
	SCATTER_MORE = 478, SCATTER_MOST = 479, -- Scatter Shot at rank 2 and rank 3: more arrows over those; gold feathers at rank 3
	VINE_SHOOTS = 480, -- Vinewall: bright shoots and leaves burst out of the game's own vine wall
	NEEDLE_THORNS_A = 481, NEEDLE_THORNS_B = 482, -- Thornfield: long needle thorns out of a knot of vine (two arrangements)
	MEND_CROSS = 483, -- Mass Mend: a green health cross pops up on each person healed
	BRIAR_A = 484, BRIAR_B = 485, BRIAR_C = 486, -- Bramble Patch: three low thickets, each a loop of one second
	CINDER_HEART = 487, CINDER_BURST = 488, -- Heart of Cinders: the coal that builds through the charge, and its explosion
	TEMPEST_BOLT = 489, -- Eye of the Tempest: lightning in the stock storm cloud's own colours
	-- 490 to 496: drawn by Fable, Jay's plain "approve" on each (2026-12-26)
	RENDING_TEAR = 490, -- Rending Blow: a serrated edge dragged across the target and a ragged wound that drips
	SNARE_NOOSE = 491, -- not worn now (Snare became Pinning Shot, Jay 2026-12-27): a rope noose jerks shut round the legs on a line to a stake
	MARK_RIBBON = 492, -- Tracker's Mark: a marking arrow with a long red ribbon streaming beside the quarry
	SAP_DRAW = 493, -- Sapdrain: amber sap wells out of the target in beads and is drawn up and away
	SPRING_LAP = 494, -- Springtide (small): spring water wells round the feet of each person healed
	BARK_PLATES = 495, -- Barkskin (small): plates of bark clap on at the sides, hold, flake away
	FERN_CURL = 496, -- Verdant Surge (small): a fiddlehead uncurls into one fern frond beside the feet
	-- 497 to 505: drawn by Fable, Jay's plain "approve" on each (2026-12-26, late evening)
	SECOND_BREATH = 497, -- Second Wind (small): three green chevrons of light climb the body, a small pale cross above
	CRESCENT_EDGE = 498, -- Crescent Cut: a pale moon-blade sweeps across each of the three tiles in front
	KEEN_EYE = 499, -- Keen Sight (small): a small gold eye opens beside the shoulder, glints, closes
	FIELD_BANDAGE = 500, -- Field Dressing (small): a strip of linen whips round the body, a green cross stamped on it
	PURIFY_WASH = 501, -- Purify (small): a clear drop and a ring of clean water washing down the body
	HAIL_SHARDS = 502, -- Hailshards: three shards of ice stab in from three sides and burst into chips
	DEW_CROSS = 503, -- Dewfall (small): two drops of dew slide onto the shoulders and open as a small green cross
	MEND_SPARK = 504, -- Mending Spark (small): a white spark draws a thin green cross of light, violet motes off its ends
	CINDER_POP = 505, -- Cinder Burst: live coals burst out of the ground on tails of flame and drop back as cinders
	-- 506 to 522: drawn by Fable, Jay's plain "approve" on each (2026-12-27)
	SEED_BURST = 506, -- the Reedroot Rod's hit: the thorn seed's husk splits into splinters and dark spores (weapon_strikes.lua)
	SHIELD_SLAM = 507, -- Shield Bash: the shield slammed flat on the target, a ring of steel light, daze stars
	BLINK_FOLD = 508, -- Blink (small): a seam of violet light opens into a narrow lens and snaps shut
	HAWK_FEATHERS = 509, -- Hawk's Path (small): four barred hawk feathers hang turning and drift down
	TRUESIGHT_PIERCE = 510, -- Truesight Arrow: a gold glint, a white needle through it, two gold wedges
	FORCE_POP = 511, -- Repulse: one round ring of force on the Arcanist's own tile
	FORCE_SHARDS_A = 512, FORCE_SHARDS_B = 513, FORCE_SHARDS_C = 514, -- Repulse: shards thrown outward, three pictures so no two neighbours match
	CALTROPS_A = 515, CALTROPS_B = 516, CALTROPS_C = 517, -- Caltrops: two dark iron caltrops a tile, three layouts, each a loop of one second
	WAR_SHOUT = 518, -- Intimidate: red arcs of sound thrown out at waist height
	TAIL_GUST = 519, -- Tailwind (small): pale curls of air sweep past the feet
	LANCE_WAKE = 520, -- Lance Shot: a white slit torn across each tile the lance passes
	HYMN_NOTES = 521, -- Battle Hymn (small): red notes rise beside the shoulder
	EMPOWER_FLARE = 522, -- Arcane Empower (small): motes drawn into the hand, a flare that beats twice
	-- 523 to 538: Jay's "approve" on 2026-12-27, second set
	RALLY_PENNANT = 523, -- Rally Cry (small): a red pennant on a short pole, planted and flying
	-- Hawk's Retreat: a wing-beat of five barred hawk feathers sweeping the way the Ranger goes, one drawing for each way
	HAWK_SHOVE_E = 524, HAWK_SHOVE_NE = 525, HAWK_SHOVE_N = 526, HAWK_SHOVE_NW = 527, HAWK_SHOVE_W = 528, HAWK_SHOVE_SW = 529, HAWK_SHOVE_S = 530, HAWK_SHOVE_SE = 531,
	RECOIL_BLAST = 532, -- Recoil Shot: a hard white knock and driven air
	MERCY_SEAL = 533, -- Mercy Shot: a pale gold flash
	VOLLEY_PINS = 534, -- Rapid Volley: five stings of steel light
	FIN_BOLT_A = 535, FIN_BOLT_B = 536, FIN_BOLT_C = 537, FIN_BOLT_D = 538, -- the shop's lightning bolt finisher, four tile pieces (finisher.lua)
	-- 539 to 552: Jay's "approve" on 2026-12-27, third set
	PIN_STAND = 539, -- Pinning Shot: the arrow stands in the ground at the target's feet, a kick of earth
	FORK_STRIKE = 540, -- Arc Bolt where it lands: a white knot of lightning with eight arms
	-- Arc Bolt's forks, one drawing for the tile on each side of the target
	FORK_TINE_E = 541, FORK_TINE_NE = 542, FORK_TINE_N = 543, FORK_TINE_NW = 544, FORK_TINE_W = 545, FORK_TINE_SW = 546, FORK_TINE_S = 547, FORK_TINE_SE = 548,
	FIN_STAR_A = 549, FIN_STAR_B = 550, FIN_STAR_C = 551, FIN_STAR_D = 552, -- the falling star finisher, four tile pieces (finisher.lua)
	-- 553 to 573: the shop pieces Jay approved on 2026-12-28 (art/shopfx/stage.py). Only the two finishers are played yet.
	FIN_SCYTHE_A = 553, FIN_SCYTHE_B = 554, FIN_SCYTHE_C = 555, FIN_SCYTHE_D = 556, -- the scythe finisher, four tile pieces (finisher.lua)
	FIN_ANVIL_A = 557, FIN_ANVIL_B = 558, FIN_ANVIL_C = 559, FIN_ANVIL_D = 560, -- the falling anvil finisher, four tile pieces
	AURA_CRYSTALS = 561, -- the aura of snow crystals: on the wearer's own tile, 24 frames of 110 ms, played again as it ends
	-- footprints and the comet's tail: once on the tile the wearer has just left, by the way he stepped (east, west, south, north)
	TRAIL_FLOWERS_E = 562, TRAIL_FLOWERS_W = 563, TRAIL_FLOWERS_S = 564, TRAIL_FLOWERS_N = 565,
	TRAIL_MOLTEN_E = 566, TRAIL_MOLTEN_W = 567, TRAIL_MOLTEN_S = 568, TRAIL_MOLTEN_N = 569,
	TRAIL_COMET_E = 570, TRAIL_COMET_W = 571, TRAIL_COMET_S = 572, TRAIL_COMET_N = 573,
}

-- 574 to 591: the level-up ring of banners (Jay, 2026-12-28: "approve"), cut tile by tile. Each row: effect, tiles east,
-- tiles south of the player; all are sent in the same instant (26 frames of 90 ms). Nothing plays it yet: the shop is off.
SpireFxBanners = {
	{ 574, -2, -3 }, { 575, -1, -3 }, { 576, 0, -3 }, { 577, 1, -3 }, { 578, -2, -2 }, { 579, -1, -2 }, { 580, 0,
	-2 }, { 581, 1, -2 }, { 582, -2, -1 }, { 583, -1, -1 }, { 584, 0, -1 }, { 585, 1, -1 }, { 586, -2, 0 }, { 587,
	-1, 0 }, { 588, 0, 0 }, { 589, 1, 0 }, { 590, -1, 1 }, { 591, 0, 1 },
}

-- Hand-drawn looks Jay approved on 2026-12-23 (installed by art/effects/hand/handfx.py install). ON = false puts
-- every spell below back to its older look; Lance Shot's long arrow (SpireMissile) follows the same switch.
SpireFxNext = {
	ON = true,
	HEW_FINISH = 419, -- a red finishing cut with a red spray (Heavy Strike with Hew, on a monster below a third)
	STATIC_GROUND = 420, -- forks of charge crawling over the tile, a loop of one second (Static Field's ground)
	SPRING_RING = 421, -- a ring of water rising round the caster (Springtide)
	BANNER_PLANT = 422, -- the war banner driven into the ground (the first second of Standard of Defiance)
	BANNER_FALL = 423, -- the war banner torn away (after its last second)
}

-- Our own missiles (the thing that flies from caster to target): tools/install_effects.py writes them, 101 and up.
-- A spell shoots one only while SpireFxNext.ON is true (its pictures must be in the game's files).
SpireMissile = {
	LANCE_ARROW = 101, -- a long golden-green arrow (drawn for Lance Shot)
	VIOLET_SPARK = 103, -- Volt Strike's spark (103, 105 and 106: Jay's yes to their films, 2026-12-25)
	TRAIL_ARROW = 105, -- Piercing Shot's plain arrow with a short trail
	THORN_DART = 106, -- Thorn Strike's bramble thorn
	-- 107 to 113: Jay's yes on 2026-12-26 (112 is Recoil Shot's arrow now)
	HEARTH_SPARKS = 107, -- the Wand of Hearth Sparks (weapon_strikes.lua)
	WARDEN_ARROW = 109, -- the Trailwarden Bow's plain arrow, and Double Nock
	WARDEN_BOLT = 110, -- the Trailwarden Crossbow's plain bolt
	WARDEN_SPEAR = 111, -- the Trailwarden Spear
	SUNDER_BOLT = 113, -- Sundering Bolt's jagged bolt
	-- Jay's yes on 2026-12-27
	THORN_SEED = 108, -- the Reedroot Rod's barbed thorn seed (weapon_strikes.lua)
	SHIELD_RUSH = 114, -- Shield Bash: the shield itself, thrown forward
	-- the Ranger's arrow family (Jay, 2026-12-27: "should be either a full arrow set or full bolt set"; "approve")
	RECOIL_ARROW = 112, -- Recoil Shot: heavy, a wedge of iron for a head
	VOLLEY_ARROW = 116, -- Rapid Volley: light and quick
	MERCY_ARROW = 117, -- Mercy Shot: pale, a gold head
	MARK_ARROW = 120, -- Tracker's Mark: red feathers and a ribbon
	RICOCHET_ARROW = 121, RICOCHET_ARROW3 = 122, -- Ricochet: steel; gold-banded at rank 3
	PIERCE_ARROW2 = 123, PIERCE_ARROW3 = 124, -- Piercing Shot's arrow at rank 2 (a steel head) and rank 3 (a gold one)
	ARC_BOLT = 115, -- Arc Bolt: a tight jagged streak of lightning, no head
	PIN_ARROW = 118, -- Pinning Shot: a stake of an arrow, a black-iron spike with a stop bar
}

SpireSpells.list = {
	-- Shared utilities: every vocation gets them, each at its own level -----------------------------------------
	{ name = "Kindle", words = "kindle", voc = "all", level = { [A] = 8, [M] = 8, [R] = 9, [V] = 10 }, mana = 20, cd = 2, kind = "light", lightLevel = 7, duration = 600, effect = CONST_ME_FIRE_SPARKLES },
	{ name = "Wayfinder", words = "wayfinder", voc = "all", level = { [A] = 10, [M] = 10, [R] = 8, [V] = 8 }, mana = 20, cd = 2, kind = "find_person", effect = CONST_ME_MAGIC_BLUE },
	{ name = "Cleanse", words = "cleanse", voc = "all", level = { [A] = 12, [M] = 10, [R] = 11, [V] = 12 }, mana = 30, cd = 6, kind = "cleanse", effect = CONST_ME_WHITE_SMOKES },
	{ name = "Skystep", words = "skystep", voc = "all", level = { [A] = 12, [M] = 12, [R] = 12, [V] = 14 }, mana = 50, cd = 2, kind = "levitate", effect = CONST_ME_TELEPORT },
	{ name = "Hearth Ration", words = "hearth ration", voc = "all", level = { [A] = 14, [M] = 11, [R] = 14, [V] = 14 }, mana = 120, cd = 2, kind = "food", effect = CONST_ME_MAGIC_GREEN },
	{ name = "Quickstep", words = "quickstep", voc = "all", level = { [A] = 14, [M] = 14, [R] = 10, [V] = 16 }, mana = 60, cd = 2, kind = "haste", speed = 0.3, duration = 30, effect = CONST_ME_WHIRLWIND_BLOW_WHITE },

	-- Vanguard: crimson and gold, steel impacts. Slow burn: sparse early, defensive milestones, late power. ---------
	{ name = "Heavy Strike", ranks = true, words = "heavy strike", voc = { V }, level = 1, mana = 20, cd = 2, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.8, max = 1.5, range = 1, effect = SpireFx.STEEL_ARC, evolve = { { level = 50, impact2 = SpireFx.HEAVY_FALL }, { level = 120, effect = SpireFx.STEEL_ARC, impact2 = SpireFx.HEAVY_FALL3 } }, gains = { { level = 53, name = "Hew", text = "it hits a third harder on a monster below a third of its health", set = { execute = { below = 0.33, bonus = 0.33, effect = SpireFxNext.HEW_FINISH } } } } },
	{ name = "Second Wind", words = "second wind", voc = { V }, level = 3, mana = 30, cd = 1, kind = "heal_self", scale = "level", min = 1.0, max = 1.6, base = 20, effect = SpireFx.SECOND_BREATH },
	{ name = "Shield Bash", words = "shield bash", voc = { V }, level = 5, mana = 25, cd = 8, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.5, max = 0.9, range = 1, push = 1, root = 2, pvpMove = true, shoot = SpireMissile.SHIELD_RUSH, effect = SpireFx.SHIELD_SLAM },
	{ name = "Rending Blow", words = "rending blow", voc = { V }, level = 9, mana = 35, cd = 6, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.9, max = 1.6, range = 1, effect = SpireFx.RENDING_TEAR, dot = { type = CONDITION_BLEEDING, ticks = 5, interval = 2000, pct = 0.12 } },
	-- Jay, 2026-12-24: "let rally cry be a buff and either exeta res or the spell 'challenge me'": Rally Cry challenges
	-- nothing; the party within 4 tiles moves a quarter faster for 8 s and is freed from slows (numbers Claude's call)
	{ name = "Rally Cry", words = "rally cry", voc = { V }, level = 15, mana = 40, cd = 25, kind = "party_haste", speed = 0.25, duration = 8, radius = 4, effect = SpireFx.RALLY_PENNANT },
	-- PvP (DESIGN 6.7, Jay 2026-11-17): the Vanguard is the one class whose spells move players (pvpMove)
	{ name = "Iron Reach", words = "iron reach", voc = { V }, level = 21, mana = 50, cd = 14, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.2, max = 0.4, range = 5, pull = true, pvpMove = true, shoot = CONST_ANI_WHIRLWINDCLUB, effect = SpireFx.GROUND_CRACK },
	{ name = "Charge", words = "charge", voc = { V }, level = 23, mana = 70, cd = 12, kind = "dash", tiles = 3, cast = CONST_ME_BLOODYSTEPS, effect = SpireFx.GROUND_CRACK },
	{ name = "Bloodoath Strike", words = "bloodoath strike", voc = { V }, level = 26, mana = 45, cd = 8, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.9, max = 1.5, range = 1, leech = 0.4, effect = SpireFx.STEEL_ARC, impact2 = CONST_ME_DRAWBLOOD },
	{ name = "Iron Hide", words = "iron hide", voc = { V }, level = 29, mana = 80, cd = 20, kind = "dr_self", pct = 30, duration = 6, cast = SpireFx.OATH_HALO, effect = CONST_ME_BLOCKHIT },
	-- the Vanguard's only damaging area spell: adjacent tiles only, about half the damage and half the rate of the others' (docs/design/spells.md)
	{ name = "Whirlwind", ranks = true, big = true, evolve = { { impact2 = SpireFx.WHIRL_RING }, { impact2 = SpireFx.WHIRL_RING3 } }, rankAt = "caster", words = "whirlwind", voc = { V }, level = 18, mana = 60, cd = 8, kind = "attack_area", area = "ring1", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.4, max = 0.7, cast = CONST_ME_WHIRLWIND_BLOW_WHITE, effect = SpireFx.STEEL_ARC, anim = "spiral", step = 45 },
	{ name = "Counterguard", words = "counterguard", voc = { V }, level = 41, mana = 70, cd = 20, kind = "reflect", pct = 35, duration = 6, cast = SpireFx.OATH_HALO, effect = CONST_ME_BLOCKHIT },
	{ name = "Intimidate", words = "intimidate", voc = { V }, level = 34, mana = 90, cd = 16, kind = "slow_area", radius = 2, duration = 4, cast = SpireFx.WAR_SHOUT, effect = CONST_ME_STUN },
	{ name = "Sunder", words = "sunder", voc = { V }, level = 38, mana = 60, cd = 15, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.8, max = 1.3, range = 1, vuln = { pct = 10, duration = 10 }, effect = SpireFx.STEEL_ARC, impact2 = SpireFx.GROUND_CRACK },
	{ name = "Battle Hymn", words = "battle hymn", voc = { V }, level = 49, mana = 150, cd = 30, kind = "party_buff", buff = "melee", amount = 10, duration = 120, effect = SpireFx.HYMN_NOTES },
	{ name = "Standard of Defiance", words = "standard of defiance", voc = { V }, level = 56, mana = 110, cd = 30, kind = "banner", duration = 8, radius = 4, pct = 12, cast = SpireFx.OATH_HALO, effect = SpireFx.WAR_BANNER, plant = SpireFxNext.BANNER_PLANT, fall = SpireFxNext.BANNER_FALL },
	{ name = "Guardian Stance", words = "guardian stance", voc = { V }, level = 60, mana = 120, cd = 24, kind = "dr_adjacent", pct = 20, duration = 8, cast = SpireFx.OATH_HALO, effect = CONST_ME_BLOCKHIT },
	{ name = "Recovery", words = "recovery", voc = { V }, level = 70, mana = 120, cd = 2, kind = "heal_self", scale = "level", min = 2.0, max = 3.0, base = 60, cast = CONST_ME_MAGIC_RED, effect = CONST_ME_OUTBURST_YELLOW },
	{ name = "Vault Strike", words = "vault strike", voc = { V }, level = 80, mana = 100, cd = 14, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 1.2, max = 2.0, base = 10, range = 4, dashTo = true, effect = SpireFx.GROUND_CRACK, impact2 = SpireFx.STEEL_ARC },
	{ name = "Skyrend", words = "skyrend", voc = { V }, level = 90, mana = 160, cd = 12, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 2.2, max = 3.4, base = 20, range = 1, cast = SpireFx.STEEL_ARC, effect = SpireFx.SKYREND, impact2 = CONST_ME_CRITICAL_DAMAGE },
	{ name = "Iron Will", words = "iron will", voc = { V }, level = 110, mana = 80, cd = 12, kind = "break_free", effect = CONST_ME_MAGIC_RED },
	{ name = "Final Verdict", words = "final verdict", voc = { V }, level = 125, mana = 150, cd = 16, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 1.6, max = 2.4, base = 15, range = 1, execute = { below = 0.3, bonus = 0.6 }, cast = SpireFx.STEEL_ARC, effect = CONST_ME_FATAL, impact2 = CONST_ME_CRITICAL_DAMAGE },
	{ name = "Bulwark Aura", words = "bulwark aura", voc = { V }, level = 140, mana = 200, cd = 60, kind = "dr_party", pct = 8, duration = 120, radius = 4, cast = SpireFx.OATH_HALO, effect = CONST_ME_BLOCKHIT },
	-- a second, late area attack (a line, still weak for its level), like the old knights' late sweep
	{ name = "Faultline", words = "faultline", voc = { V }, level = 170, mana = 180, cd = 14, kind = "attack_area", area = "beam", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.9, max = 1.4, base = 10, root = 1, anim = "sweep", step = 90, cast = SpireFx.GROUND_CRACK, effect = SpireFx.GROUND_CRACK },
	{ name = "Undying Oath", words = "undying oath", voc = { V }, level = 200, mana = 250, cd = 120, kind = "undying", duration = 4, cast = SpireFx.OATH_HALO, effect = CONST_ME_OUTBURST_YELLOW },
	{ name = "Aegis Ascendant", words = "aegis ascendant", voc = { V }, level = 230, mana = 300, cd = 180, kind = "form", duration = 15, dr = 25, buff = "melee", amount = 15, aura = SpireFx.OATH_HALO, pulse = { kind = "taunt", radius = 3, effect = CONST_ME_SOUND_RED }, cast = SpireFx.OATH_HALO },
	{ name = "Mountainbreaker", words = "mountainbreaker", voc = { V }, level = 300, mana = 350, cd = 45, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 3.0, max = 4.6, base = 30, range = 5, dashTo = true, root = 3, effect = SpireFx.SKYREND, impact2 = SpireFx.GROUND_CRACK, ringFx = CONST_ME_GROUNDSHAKER },
	{ name = "Last Bastion", words = "last bastion", voc = { V }, level = 120, mana = 250, cd = 60, kind = "heal_last_stand", scale = "level", min = 1.6, max = 2.4, base = 100, cast = SpireFx.OATH_HALO, effect = CONST_ME_OUTBURST_YELLOW, lostArt = 5 },
	{ name = "Unbroken Line", words = "unbroken line", voc = { V }, level = 250, mana = 400, cd = 90, kind = "dr_party", pct = 15, duration = 10, radius = 4, cast = SpireFx.OATH_HALO, effect = CONST_ME_BLOCKHIT, lostArt = 8 },

	-- Ranger: daylight gold-white and forest green, arrows. Steady: something new every few levels, kiting tools early. -
	{ name = "Piercing Shot", ranks = true, words = "piercing shot", voc = { R }, level = 1, mana = 20, cd = 2, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.8, max = 1.5, shoot = SpireMissile.TRAIL_ARROW, effect = SpireFx.ARROW_HIT, evolve = { { level = 50, shoot = SpireMissile.PIERCE_ARROW2, impact2 = SpireFx.PIERCE_BURST }, { level = 120, shoot = SpireMissile.PIERCE_ARROW3, impact2 = SpireFx.PIERCE_BURST3 } }, gains = { { level = 18, name = "Ambush", text = "it hits half again as hard on a monster nothing has touched yet", set = { opener = { bonus = 0.5 } } } } },
	{ name = "Field Dressing", words = "field dressing", voc = { R }, level = 4, mana = 40, cd = 1, kind = "heal_target", min = 1.2, max = 1.9, base = 15, shoot = CONST_ANI_SMALLHOLY, effect = SpireFx.FIELD_BANDAGE },
	{ name = "Double Nock", words = "double nock", voc = { R }, level = 7, mana = 25, cd = 4, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.5, max = 0.9, hits = 2, hitGap = 180, shoot = SpireMissile.WARDEN_ARROW, effect = SpireFx.TWIN_THUNK, hitOnce = true, untilLevel = 58, becomes = "Rapid Volley" },
	{ name = "Keen Sight", words = "keen sight", voc = { R }, level = 13, mana = 40, cd = 10, kind = "reveal", radius = 6, cast = SpireFx.KEEN_EYE, effect = CONST_ME_MAGIC_BLUE },
	{ name = "Scatter Shot", ranks = true, big = true, evolve = { { impact2 = SpireFx.SCATTER_MORE }, { impact2 = SpireFx.SCATTER_MOST } }, rankAt = "tiles", words = "scatter shot", voc = { R }, level = 16, mana = 45, cd = 4, kind = "attack_area", area = "wave", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.7, max = 1.3, cast = CONST_ME_WHIRLWIND_BLOW_GREEN, effect = CONST_ME_HITAREA_GREEN, effects = { SpireFx.SCATTER_STICK_A, SpireFx.SCATTER_STICK_B }, anim = "sweep", step = 70 },
	{ name = "Recoil Shot", words = "recoil shot", voc = { R }, level = 11, mana = 40, cd = 10, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.7, max = 1.2, push = 2, shoot = SpireMissile.RECOIL_ARROW, effect = SpireFx.RECOIL_BLAST, gains = { { level = 52, name = "Hobble", text = "it also slows the monster for 4 seconds", set = { slow = { seconds = 4, strength = 0.4 } } } } },
	{ name = "Pinning Shot", words = "pinning shot", voc = { R }, level = 14, mana = 60, cd = 10, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.2, max = 0.3, range = 7, root = 3, shoot = SpireMissile.PIN_ARROW, effect = SpireFx.PIN_STAND },
	{ name = "Ambush Shot", words = "ambush shot", voc = { R }, level = 22, mana = 40, cd = 8, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 1.0, max = 1.6, opener = { bonus = 0.6 }, shoot = CONST_ANI_ONYXARROW, effect = CONST_ME_CLAW_GREEN, retired = "Piercing Shot" },
	{ name = "Hawk's Retreat", words = "hawks retreat", voc = { R }, level = 25, mana = 60, cd = 12, kind = "leap_away", tiles = 2, shoves = { SpireFx.HAWK_SHOVE_NW, SpireFx.HAWK_SHOVE_N, SpireFx.HAWK_SHOVE_NE, SpireFx.HAWK_SHOVE_W, 0, SpireFx.HAWK_SHOVE_E, SpireFx.HAWK_SHOVE_SW, SpireFx.HAWK_SHOVE_S, SpireFx.HAWK_SHOVE_SE }, effect = SpireFx.HAWK_FEATHERS },
	{ name = "Tracker's Mark", words = "trackers mark", voc = { R }, level = 22, mana = 60, cd = 15, kind = "mark", pct = 10, duration = 15, shoot = SpireMissile.MARK_ARROW, effect = SpireFx.MARK_RIBBON },
	{ name = "Caltrops", words = "caltrops", voc = { R }, level = 27, mana = 60, cd = 16, kind = "zone", at = "self", area = "square1", duration = 8, slowZone = true, effect = SpireFx.CALTROPS_A, grounds = { SpireFx.CALTROPS_A, SpireFx.CALTROPS_B, SpireFx.CALTROPS_C }, bareCentre = true },
	{ name = "Swift Foot", words = "swift foot", voc = { R }, level = 32, mana = 100, cd = 2, kind = "haste", speed = 0.7, duration = 22, effect = CONST_ME_WHIRLWIND_BLOW_GREEN },
	{ name = "Breach Arrow", words = "breach arrow", voc = { R }, level = 34, mana = 50, cd = 8, kind = "breach", tiles = 6, shoot = SpireMissile.LANCE_ARROW, effect = SpireFx.LIGHT_NEEDLES },
	{ name = "Ricochet", ranks = true, big = true, evolve = { { impact2 = SpireFx.GLANCE_SPARK }, { shoot = SpireMissile.RICOCHET_ARROW3, impact2 = SpireFx.GLANCE_SPARK3 } }, words = "ricochet", voc = { R }, level = 24, mana = 60, cd = 6, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.9, max = 1.4, chain = { jumps = 3, range = 3, falloff = 0.8 }, shoot = SpireMissile.RICOCHET_ARROW, effect = CONST_ME_HITAREA_GREEN },
	{ name = "Radiant Shot", big = true, words = "radiant shot", voc = { R }, level = 30, mana = 70, cd = 4, kind = "attack_target", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 1.1, max = 1.8, base = 10, shoot = CONST_ANI_SMALLHOLY, effect = SpireFx.LIGHT_NEEDLES },
	{ name = "Mercy Shot", words = "mercy shot", voc = { R }, level = 36, mana = 60, cd = 8, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 1.0, max = 1.6, execute = { below = 0.3, bonus = 0.75 }, shoot = SpireMissile.MERCY_ARROW, effect = SpireFx.MERCY_SEAL },
	{ name = "Sunburst Volley", big = true, words = "sunburst volley", voc = { R }, level = 44, mana = 110, cd = 6, kind = "attack_area", area = "target1", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 0.9, max = 1.5, shoot = CONST_ANI_HOLY, effect = SpireFx.LIGHT_NEEDLES, anim = "burst", step = 110 },
	{ name = "Camouflage", words = "camouflage", voc = { R }, level = 41, mana = 120, cd = 30, kind = "invisible", duration = 10, effect = CONST_ME_GREENSMOKE },
	{ name = "Eagle Eye", words = "eagle eye", voc = { R }, level = 55, mana = 180, cd = 60, kind = "party_buff", buff = "crit", amount = 10, duration = 120, effect = SpireFx.KEEN_EYE },
	{ name = "Rapid Volley", words = "rapid volley", voc = { R }, level = 58, mana = 110, cd = 10, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.45, max = 0.7, hits = 5, hitGap = 140, shoot = SpireMissile.VOLLEY_ARROW, effect = SpireFx.VOLLEY_PINS, hitOnce = true },
	{ name = "Sanctified Ground", words = "sanctified ground", voc = { R }, level = 65, mana = 220, cd = 30, kind = "heal_zone", min = 0.6, max = 1.0, base = 20, radius = 2, duration = 6, cast = CONST_ME_DIVINE_DAZZLE, effect = SpireFx.SUN_SIGIL },
	{ name = "Falling Star", words = "falling star", voc = { R }, level = 72, mana = 150, cd = 14, kind = "attack_area", area = "target1", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 1.6, max = 2.5, base = 10, delay = 1200, warn = SpireFx.STAR_WARNING, warnAt = 480, skyshot = CONST_ANI_HOLY, anim = "burst", step = 90, cast = CONST_ME_DIVINE_DAZZLE, effect = SpireFx.LIGHT_NEEDLES },
	{ name = "Dawnpiercer", words = "dawnpiercer", voc = { R }, level = 80, mana = 160, cd = 10, kind = "attack_area", area = "beam7", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 1.5, max = 2.4, base = 10, cast = CONST_ME_DIVINE_DAZZLE, effect = SpireFx.LIGHT_NEEDLES, anim = "sweep", step = 40 },
	{ name = "Scatterwind", words = "scatterwind", voc = { R }, level = 90, mana = 100, cd = 20, kind = "attack_area", area = "ring1", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.3, max = 0.5, push = 3, anim = "burst", cast = CONST_ME_WHIRLWIND_BLOW_GREEN, effect = CONST_ME_BLOW_GREEN },
	{ name = "Hunter's Focus", words = "hunters focus", voc = { R }, level = 100, mana = 150, cd = 60, kind = "party_buff", buff = "distance", amount = 15, duration = 20, radius = 0, cast = CONST_ME_DIVINE_EMPOWERMENT, effect = CONST_ME_SPARKLING },
	{ name = "Pinning Volley", words = "pinning volley", voc = { R }, level = 130, mana = 200, cd = 14, kind = "attack_area", area = "wave", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 1.2, max = 1.9, base = 10, root = 2, anim = "sweep", step = 70, cast = CONST_ME_WHIRLWIND_BLOW_GREEN, effect = CONST_ME_WOODEN_STAKES },
	{ name = "Lightrain", words = "lightrain", voc = { R }, level = 160, mana = 300, cd = 15, kind = "attack_area", area = "target2", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 1.6, max = 2.6, base = 20, shoot = CONST_ANI_HOLY, cast = CONST_ME_DIVINE_DAZZLE, effect = SpireFx.LIGHT_NEEDLES, anim = "rain" },
	{ name = "Dawnstrider", words = "dawnstrider", voc = { R }, level = 230, mana = 300, cd = 180, kind = "form", duration = 15, buff = "distance", amount = 15, speed = 0.5, aura = SpireFx.SUN_SIGIL, pulse = { kind = "strike", count = 1, radius = 5, element = COMBAT_HOLYDAMAGE, min = 0.8, max = 1.2, shoot = CONST_ANI_HOLY, effect = SpireFx.LIGHT_NEEDLES }, scale = "distance", cast = CONST_ME_DIVINE_EMPOWERMENT },
	{ name = "Constellation", words = "constellation", voc = { R }, level = 300, mana = 600, cd = 45, kind = "attack_area", area = "target3", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 2.4, max = 3.6, base = 30, delay = 800, warn = SpireFx.STAR_WARNING, warnAt = 80, anim = "rain", cast = CONST_ME_DIVINE_DAZZLE, effect = SpireFx.LIGHT_NEEDLES },
	{ name = "Hawk's Path", words = "hawks path", voc = { R }, level = 120, mana = 150, cd = 20, kind = "blink", tiles = 6, cast = SpireFx.HAWK_FEATHERS, effect = SpireFx.HAWK_FEATHERS, lostArt = 5 },
	{ name = "Volley of Dawn", words = "volley of dawn", voc = { R }, level = 250, mana = 500, cd = 40, kind = "attack_area", area = "ring2", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 2.6, max = 4.0, base = 30, cast = CONST_ME_DIVINE_DAZZLE, effect = SpireFx.LIGHT_NEEDLES, lostArt = 8, anim = "burst", step = 130 },

	-- Arcanist: ember orange and storm violet. Front-loaded glass cannon: most attacks by 30, big spikes at 55, 80, 100. --
	{ name = "Ember Strike", ranks = true, words = "ember strike", voc = { A }, level = 1, mana = 20, cd = 2, kind = "attack_target", element = COMBAT_FIREDAMAGE, min = 1.2, max = 2.0, shoot = CONST_ANI_FIRE, effect = CONST_ME_FIREATTACK, evolve = { { level = 50, impact2 = SpireFx.EMBER_BURST, rankDelay = 650 }, { level = 120, effect = SpireFx.EMBER_PILLAR, impact2 = SpireFx.EMBER_BURST3 } }, gains = { { level = 31, name = "Brand", text = "it leaves the monster burning", set = { dot = { type = CONDITION_FIRE, ticks = 4, interval = 2000, pct = 0.1 } } } } },
	{ name = "Mending Spark", words = "mending spark", voc = { A }, level = 4, mana = 25, cd = 1, kind = "heal_self", min = 1.0, max = 1.6, base = 10, effect = SpireFx.MEND_SPARK },
	{ name = "Volt Strike", words = "volt strike", voc = { A }, level = 9, mana = 20, cd = 2, kind = "attack_target", element = COMBAT_ENERGYDAMAGE, min = 1.2, max = 2.0, shoot = SpireMissile.VIOLET_SPARK, effect = SpireFx.VIOLET_HIT, evolve = { { level = 50, impact2 = CONST_ME_ENERGYHIT }, { level = 120, effect = SpireFx.VIOLET_BOLT, impact2 = false } } }, -- the violet bolt is the hit: the cyan after it read as a second spell (seen 2026-12-23)
	{ name = "Mana Ward", words = "mana ward", voc = { A }, level = 7, mana = 20, cd = 14, kind = "manashield", duration = 180, effect = CONST_ME_PURPLETELEPORT, ranks = "ward" },
	{ name = "Arc Bolt", words = "arc bolt", voc = { A }, level = 12, mana = 45, cd = 6, kind = "attack_target", element = COMBAT_ENERGYDAMAGE, min = 0.9, max = 1.5, fork = { share = 0.6, looks = { SpireFx.FORK_TINE_NW, SpireFx.FORK_TINE_N, SpireFx.FORK_TINE_NE, SpireFx.FORK_TINE_W, SpireFx.FORK_TINE_E, SpireFx.FORK_TINE_SW, SpireFx.FORK_TINE_S, SpireFx.FORK_TINE_SE } }, shoot = SpireMissile.ARC_BOLT, effect = SpireFx.FORK_STRIKE },
	{ name = "Fireburst Wave", ranks = true, big = true, evolve = { { impact2 = SpireFx.FIRE_LICK }, { impact2 = SpireFx.FIRE_LICK3, cast = CONST_ME_FIREAREA } }, rankAt = "tiles", rankDelay = 650, words = "fireburst wave", voc = { A }, level = 14, mana = 80, cd = 4, kind = "attack_area", area = "wave", element = COMBAT_FIREDAMAGE, min = 1.3, max = 2.1, cast = CONST_ME_ORANGE_ENERGY_SPARK, effect = CONST_ME_FIREAREA, anim = "sweep", step = 80 },
	{ name = "Ember Barrage", words = "ember barrage", voc = { A }, level = 17, mana = 50, cd = 6, kind = "attack_target", element = COMBAT_FIREDAMAGE, min = 0.5, max = 0.8, hits = 4, hitGap = 150, shoot = CONST_ANI_FIRE, effect = CONST_ME_FIREATTACK, gains = { { level = 52, name = "Comet", big = true, text = "its last bolt is a comet", set = { finale = { mult = 2.5, shoot = CONST_ANI_FIRE, effect = SpireFx.METEOR }, extraMana = 40 } } } },
	{ name = "Arc Beam", ranks = true, big = true, evolve = { { impact2 = SpireFx.ARC_NODE }, { impact2 = SpireFx.ARC_NODE3, cast = CONST_ME_PURPLEENERGY } }, rankAt = "tiles", words = "arc beam", voc = { A }, level = 22, mana = 110, cd = 4, kind = "attack_area", area = "beam", element = COMBAT_ENERGYDAMAGE, min = 1.6, max = 2.6, cast = CONST_ME_PURPLE_ELECTRIC_SPARK, effect = CONST_ME_ENERGYHIT, anim = "sweep", step = 45 },
	{ name = "Gale Step", words = "gale step", voc = { A }, level = 26, mana = 100, cd = 2, kind = "haste", speed = 0.7, duration = 22, effect = CONST_ME_PURPLESMOKE },
	{ name = "Conjure Fire Rune", words = "conjure fire rune", voc = { A }, level = 27, mana = 300, cd = 2, kind = "conjure", item = 3191, count = 4, effect = CONST_ME_FIRE_SPARKLES },
	{ name = "Blink", words = "blink", voc = { A }, level = 29, mana = 80, cd = 14, kind = "blink", tiles = 3, cast = SpireFx.BLINK_FOLD, effect = SpireFx.BLINK_FOLD },
	{ name = "Emberfield", words = "emberfield", voc = { A }, level = 24, mana = 120, cd = 14, kind = "zone", at = "target", area = "target1", duration = 6, element = COMBAT_FIREDAMAGE, min = 0.35, max = 0.6, base = 2, shoot = CONST_ANI_FIRE, effect = SpireFx.EMBER_PILLAR },
	{ name = "Searing Brand", words = "searing brand", voc = { A }, level = 35, mana = 60, cd = 8, kind = "attack_target", element = COMBAT_FIREDAMAGE, min = 1.0, max = 1.6, shoot = CONST_ANI_FIRE, effect = CONST_ME_HITBYFIRE, dot = { type = CONDITION_FIRE, ticks = 6, interval = 2000, pct = 0.12 }, retired = "Ember Strike" },
	{ name = "Conjure Barrier Rune", words = "conjure barrier rune", voc = { A }, level = 34, mana = 500, cd = 2, kind = "conjure", item = 3180, count = 3, effect = CONST_ME_PURPLEENERGY },
	{ name = "Repulse", words = "repulse", voc = { A }, level = 21, mana = 90, cd = 12, kind = "attack_area", area = "ring1", element = COMBAT_ENERGYDAMAGE, min = 0.8, max = 1.3, push = 2, anim = "burst", cast = SpireFx.FORCE_POP, effect = SpireFx.FORCE_SHARDS_A, effects = { SpireFx.FORCE_SHARDS_A, SpireFx.FORCE_SHARDS_B, SpireFx.FORCE_SHARDS_C } },
	{ name = "Gravity Well", words = "gravity well", voc = { A }, level = 37, mana = 120, cd = 20, kind = "gravity", radius = 3, tiles = 2, duration = 2, shoot = CONST_ANI_ENERGYBALL, effect = SpireFx.VOID_PULL },
	{ name = "Tailwind", words = "tailwind", voc = { A }, level = 40, mana = 150, cd = 20, kind = "party_haste", speed = 0.4, duration = 10, radius = 5, effect = SpireFx.TAIL_GUST },
	{ name = "Conjure Strike Rune", words = "conjure strike rune", voc = { A }, level = 43, mana = 600, cd = 2, kind = "conjure", item = 3155, count = 3, effect = CONST_ME_PURPLEENERGY },
	{ name = "Summon Ember Sprite", words = "summon ember sprite", voc = { A }, level = 46, mana = 300, cd = 30, kind = "summon", monster = "Ember Sprite", effect = CONST_ME_ORANGETELEPORT },
	{ name = "Stormcall", big = true, words = "stormcall", voc = { A }, level = 55, mana = 300, cd = 16, kind = "attack_area", area = "ring2", element = COMBAT_ENERGYDAMAGE, min = 2.2, max = 3.4, base = 10, cast = SpireFx.VIOLET_BOLT, effect = SpireFx.VIOLET_BOLT, anim = "rain" },
	{ name = "Arcane Empower", words = "arcane empower", voc = { A }, level = 58, mana = 220, cd = 60, kind = "party_buff", buff = "magic", amount = 10, duration = 120, effect = SpireFx.EMPOWER_FLARE },
	{ name = "Skybrand", words = "skybrand", voc = { A }, level = 70, mana = 220, cd = 14, kind = "attack_area", area = "target1", element = COMBAT_FIREDAMAGE, min = 2.4, max = 3.6, base = 15, delay = 1200, warn = SpireFx.EMBER_SIGIL, anim = "burst", step = 90, cast = CONST_ME_ORANGE_ENERGY_SPARK, effect = SpireFx.METEOR },
	{ name = "Inferno Core", words = "inferno core", voc = { A }, level = 80, mana = 400, cd = 20, kind = "attack_area", area = "ring2", element = COMBAT_FIREDAMAGE, min = 2.6, max = 4.0, base = 20, cast = CONST_ME_EXPLOSIONAREA, effect = SpireFx.EMBER_PILLAR, anim = "burst", step = 130 },
	{ name = "Firewake", words = "firewake", voc = { A }, level = 90, mana = 150, cd = 16, kind = "trail_dash", tiles = 4, duration = 4, element = COMBAT_FIREDAMAGE, min = 0.4, max = 0.7, base = 2, cast = CONST_ME_ORANGETELEPORT, effect = SpireFx.EMBER_PILLAR },
	{ name = "Cinder Lance", words = "cinder lance", voc = { A }, level = 100, mana = 250, cd = 30, kind = "attack_target", element = COMBAT_FIREDAMAGE, min = 3.2, max = 4.8, base = 30, shoot = CONST_ANI_EXPLOSION, effect = CONST_ME_EXPLOSIONHIT, impact2 = CONST_ME_FIRE_SPARKLES },
	{ name = "Arc Cataclysm", words = "arc cataclysm", voc = { A }, level = 130, mana = 500, cd = 12, kind = "attack_area", area = "bigbeam", element = COMBAT_ENERGYDAMAGE, min = 2.4, max = 3.6, base = 20, cast = SpireFx.VIOLET_BOLT, effect = SpireFx.VIOLET_BOLT, anim = "sweep", step = 60 },
	{ name = "Storm Lash", words = "storm lash", voc = { A }, level = 160, mana = 350, cd = 16, kind = "attack_target", element = COMBAT_ENERGYDAMAGE, min = 2.0, max = 3.0, base = 20, chain = { jumps = 6, range = 4, falloff = 1.0 }, shoot = CONST_ANI_ENERGYBALL, effect = SpireFx.VIOLET_BOLT },
	{ name = "Stormheart", words = "stormheart", voc = { A }, level = 230, mana = 400, cd = 180, kind = "form", duration = 15, buff = "magic", amount = 15, aura = CONST_ME_PURPLEENERGY, pulse = { kind = "strike", count = 2, radius = 4, element = COMBAT_ENERGYDAMAGE, min = 0.9, max = 1.4, effect = SpireFx.VIOLET_BOLT }, cast = SpireFx.VIOLET_BOLT },
	-- Jay, 2026-12-25: "i think worldfire should be replaced with elemental chaos, and have fire, ice, and lighting going off in one
	-- spell": the same row (its id), mana, reach and total damage, a third in each element
	{ name = "Elemental Chaos", words = "elemental chaos", voc = { A }, level = 300, mana = 800, cd = 45, kind = "attack_area", area = "target3", element = COMBAT_FIREDAMAGE, elements = { COMBAT_FIREDAMAGE, COMBAT_ICEDAMAGE, COMBAT_ENERGYDAMAGE }, min = 3.4, max = 5.2, base = 40, delay = 1000, warns = { SpireFx.EMBER_SIGIL, SpireFx.FROST_SIGIL, SpireFxNext.STATIC_GROUND }, anim = "rain", cast = CONST_ME_EXPLOSIONAREA, effect = SpireFx.EMBER_PILLAR, effects = { SpireFx.EMBER_PILLAR, SpireFx.ICE_SPIRES, SpireFx.VIOLET_BOLT } },
	{ name = "Meteor Rain", words = "meteor rain", voc = { A }, level = 120, mana = 600, cd = 40, kind = "attack_area", area = "target2", element = COMBAT_FIREDAMAGE, min = 3.2, max = 5.0, base = 30, shoot = CONST_ANI_FIRE, cast = CONST_ME_EXPLOSIONAREA, effect = SpireFx.METEOR, lostArt = 5, anim = "rain", delay = 900, warn = SpireFx.EMBER_SIGIL },
	{ name = "Mirror Image", words = "mirror image", voc = { A }, level = 250, mana = 300, cd = 60, kind = "decoy", monster = "Mirror Image", duration = 5, effect = CONST_ME_PURPLETELEPORT, lostArt = 8 },

	-- Mystic: frost teal and living green. Healer's rhythm: heals first, party tools mid-game, damage a step behind the Arcanist. -
	{ name = "Frost Strike", ranks = true, rankDelay = 900, words = "frost strike", voc = { M }, level = 1, mana = 20, cd = 2, kind = "attack_target", element = COMBAT_ICEDAMAGE, min = 1.2, max = 2.0, shoot = CONST_ANI_ICE, effect = CONST_ME_ICEATTACK, evolve = { { level = 50, impact2 = SpireFx.FROST_BURST }, { level = 120, impact2 = SpireFx.FROST_BURST3 } } }, -- rank 3: a tall crystal stands out of the burst (it took the ice spires' place)
	{ name = "Dewfall", words = "dewfall", voc = { M }, level = 2, mana = 25, cd = 1, kind = "heal_self", min = 1.1, max = 1.8, base = 12, effect = SpireFx.DEW_CROSS },
	-- Jay, 2026-12-14 (Q155): the mana shield is "the core mechanic of what they use to fight": both casters at level 7, cheap to cast
	{ name = "Mist Veil", words = "mist veil", voc = { M }, level = 7, mana = 20, cd = 14, kind = "manashield", duration = 180, effect = SpireFx.LEAF_WARD, ranks = "ward" },
	{ name = "Sapdrain", words = "sapdrain", voc = { M }, level = 11, mana = 25, cd = 6, kind = "attack_target", element = COMBAT_EARTHDAMAGE, min = 0.7, max = 1.2, leech = 0.5, shoot = CONST_ANI_SMALLEARTH, effect = SpireFx.SAP_DRAW },
	{ name = "Thorn Strike", words = "thorn strike", voc = { M }, level = 8, mana = 20, cd = 2, kind = "attack_target", element = COMBAT_EARTHDAMAGE, min = 1.2, max = 2.0, shoot = SpireMissile.THORN_DART, effect = SpireFx.THORN_BURST, evolve = { { level = 50, impact2 = SpireFx.THORN_BURST }, { level = 120, effect = SpireFx.THORN_BURST } } },
	{ name = "Mend Other", ranks = true, evolve = { { cast = SpireFx.BLOOM, impact2 = SpireFx.MEND_RISE }, { cast = SpireFx.BLOOM, impact2 = SpireFx.MEND_RISE3 } }, words = "mend other", voc = { M }, level = 5, mana = 70, cd = 1, kind = "heal_target", min = 1.6, max = 2.6, base = 20, shoot = CONST_ANI_GREENSTAR, effect = SpireFx.BLOOM },
	{ name = "Hailshards", words = "hailshards", voc = { M }, level = 16, mana = 45, cd = 6, kind = "attack_target", element = COMBAT_ICEDAMAGE, min = 0.55, max = 0.9, hits = 3, hitGap = 160, shoot = CONST_ANI_SMALLICE, effect = SpireFx.HAIL_SHARDS, hitOnce = true, gains = { { level = 52, name = "Spike", text = "its last shard is a great spike of ice", set = { finale = { mult = 2.0, shoot = CONST_ANI_ICE, effect = SpireFx.ICE_SPIRES }, extraMana = 35 } } } },
	{ name = "Frost Wave", ranks = true, big = true, evolve = { { impact2 = SpireFx.RIME_TEETH }, { impact2 = SpireFx.RIME_TEETH3 } }, rankAt = "tiles", rankDelay = 650, words = "frost wave", voc = { M }, level = 21, mana = 70, cd = 4, kind = "attack_area", area = "wave", element = COMBAT_ICEDAMAGE, min = 1.0, max = 1.7, slow = true, cast = SpireFx.ICE_SPIRES, effect = CONST_ME_ICEAREA, anim = "sweep", step = 80 },
	{ name = "Conjure Healing Rune", words = "conjure healing rune", voc = { M }, level = 28, mana = 400, cd = 2, kind = "conjure", item = 3160, count = 1, effect = CONST_ME_GREEN_RINGS },
	{ name = "Bramble Patch", words = "bramble patch", voc = { M }, level = 25, mana = 100, cd = 14, kind = "zone", at = "target", area = "target1", duration = 8, element = COMBAT_EARTHDAMAGE, min = 0.3, max = 0.5, base = 2, slowZone = true, shoot = CONST_ANI_EARTH, effect = SpireFx.BRIAR_A, grounds = { SpireFx.BRIAR_A, SpireFx.BRIAR_B, SpireFx.BRIAR_C } },
	{ name = "Purify", words = "purify", voc = { M }, level = 13, mana = 90, cd = 6, kind = "purify", radius = 4, effect = SpireFx.PURIFY_WASH },
	{ name = "Bloomburst", words = "bloomburst", voc = { M }, level = 31, mana = 90, cd = 8, kind = "heal_burst", min = 1.2, max = 2.0, base = 15, element = COMBAT_EARTHDAMAGE, burst = 0.5, shoot = CONST_ANI_GREENSTAR, effect = SpireFx.GREEN_BLOOM, burstEffects = { SpireFx.RED_BURST_A, SpireFx.RED_BURST_B, SpireFx.RED_BURST_C }, burstDelay = 400 },
	{ name = "Vinewall", words = "vinewall", voc = { M }, level = 34, mana = 120, cd = 16, kind = "vine_wall", width = 3, ahead = 2, effect = SpireFx.VINE_SHOOTS },
	{ name = "Barkskin", words = "barkskin", voc = { M }, level = 32, mana = 150, cd = 30, kind = "dr_party", pct = 10, duration = 120, radius = 4, cast = CONST_ME_GREEN_RINGS, effect = SpireFx.BARK_PLATES },
	{ name = "Mass Mend", big = true, words = "mass mend", voc = { M }, level = 36, mana = 160, cd = 2, kind = "heal_party", min = 1.0, max = 1.6, base = 20, radius = 4, effect = SpireFx.MEND_CROSS },
	{ name = "Rimebind", words = "rimebind", voc = { M }, level = 23, mana = 80, cd = 12, kind = "attack_target", element = COMBAT_ICEDAMAGE, min = 0.6, max = 1.0, root = 3, shoot = CONST_ANI_ICE, effect = CONST_ME_ICEATTACK, impact2 = SpireFx.ICE_SPIRES },
	{ name = "Rejuvenate", words = "rejuvenate", voc = { M }, level = 43, mana = 100, cd = 6, kind = "hot_target", duration = 10, shoot = CONST_ANI_GREENSTAR, effect = SpireFx.LEAFWINGS },
	{ name = "Tidecrash", words = "tidecrash", voc = { M }, level = 39, mana = 110, cd = 14, kind = "attack_area", area = "wave", element = COMBAT_ICEDAMAGE, min = 0.8, max = 1.3, push = 2, anim = "sweep", step = 90, cast = SpireFxNext.SPRING_RING, effect = SpireFxNext.SPRING_RING },
	{ name = "Conjure Binding Rune", words = "conjure binding rune", voc = { M }, level = 46, mana = 500, cd = 2, kind = "conjure", item = 3165, count = 1, effect = CONST_ME_ROOTS },
	{ name = "Summon Wolf Companion", words = "summon wolf companion", voc = { M }, level = 48, mana = 300, cd = 30, kind = "summon", monster = "Wolf Companion", effect = CONST_ME_GREENSMOKE },
	{ name = "Thornfield", big = true, words = "thornfield", voc = { M }, level = 54, mana = 300, cd = 16, kind = "attack_area", area = "ring2", element = COMBAT_EARTHDAMAGE, min = 1.8, max = 2.9, base = 10, effect = SpireFx.THORN_BURST, effects = { SpireFx.NEEDLE_THORNS_A, SpireFx.NEEDLE_THORNS_B }, anim = "burst", step = 130 },
	{ name = "Linked Mend", words = "linked mend", voc = { M }, level = 57, mana = 140, cd = 4, kind = "heal_chain", min = 1.4, max = 2.2, base = 20, jumps = 3, range = 4, falloff = 0.8, shoot = CONST_ANI_GREENSTAR, effect = SpireFx.BLOOM },
	{ name = "Lifeward", words = "lifeward", voc = { M }, level = 65, mana = 120, cd = 12, kind = "dr_target", pct = 25, duration = 6, shoot = CONST_ANI_GREENSTAR, effect = SpireFx.LEAF_WARD },
	{ name = "Lifeseed", words = "lifeseed", voc = { M }, level = 75, mana = 250, cd = 120, kind = "seed", duration = 20, pct = 35, shoot = CONST_ANI_GREENSTAR, effect = SpireFx.LEAF_WARD },
	{ name = "Glacier Core", words = "glacier core", voc = { M }, level = 80, mana = 400, cd = 20, kind = "attack_area", area = "ring2", element = COMBAT_ICEDAMAGE, min = 2.2, max = 3.4, base = 20, cast = SpireFx.ICE_SPIRES, effect = SpireFx.ICE_SPIRES, anim = "burst", step = 130 },
	{ name = "Icefall", words = "icefall", voc = { M }, level = 90, mana = 280, cd = 16, kind = "attack_area", area = "target2", element = COMBAT_ICEDAMAGE, min = 2.0, max = 3.2, base = 15, delay = 900, warn = SpireFx.FROST_SIGIL, anim = "rain", cast = SpireFx.ICE_SPIRES, effect = SpireFx.ICE_SPIRES },
	{ name = "Verdant Renewal", words = "verdant renewal", voc = { M }, level = 100, mana = 400, cd = 4, kind = "heal_party", min = 2.0, max = 3.0, base = 40, radius = 5, cast = SpireFx.THORN_BURST, effect = SpireFx.BLOOM },
	{ name = "Mana Bloom", words = "mana bloom", voc = { M }, level = 130, mana = 200, cd = 60, kind = "mana_party", duration = 30, radius = 5, cast = CONST_ME_GREEN_RINGS, effect = CONST_ME_MAGIC_BLUE },
	{ name = "Overgrowth", words = "overgrowth", voc = { M }, level = 160, mana = 450, cd = 30, kind = "attack_area", area = "ring3", element = COMBAT_EARTHDAMAGE, min = 2.4, max = 3.6, base = 20, root = 2, anim = "burst", step = 120, cast = SpireFx.THORN_BURST, effect = SpireFx.THORN_BURST },
	{ name = "Wildheart", words = "wildheart", voc = { M }, level = 230, mana = 400, cd = 180, kind = "form", duration = 16, dr = 10, aura = SpireFx.BLOOM, pulse = { kind = "heal", every = 2, radius = 4, min = 0.8, max = 1.2, base = 20, effect = SpireFx.BLOOM }, cast = SpireFx.THORN_BURST },
	{ name = "Worldroot", words = "worldroot", voc = { M }, level = 300, mana = 700, cd = 90, kind = "heal_party", min = 3.0, max = 4.4, base = 60, radius = 6, ward = { pct = 30, duration = 6 }, purify = true, effect = SpireFx.ROOT_CLASP },
	{ name = "Wellspring", words = "wellspring", voc = { M }, level = 120, mana = 400, cd = 45, kind = "heal_zone", min = 1.0, max = 1.6, base = 40, radius = 3, duration = 8, cast = SpireFxNext.SPRING_RING, effect = SpireFx.BLOOM, lostArt = 5 },
	{ name = "Winter's Breath", words = "winters breath", voc = { M }, level = 250, mana = 600, cd = 40, kind = "attack_area", area = "ring2", element = COMBAT_ICEDAMAGE, min = 3.2, max = 5.0, base = 30, lostArt = 8, anim = "burst", step = 150, show = { { fx = SpireFx.WINTER_STORM_00, at = "caster", tiles = { { -2, -2 } } }, { fx = SpireFx.WINTER_STORM_01, at = "caster", tiles = { { 0, -2 } } }, { fx = SpireFx.WINTER_STORM_02, at = "caster", tiles = { { 2, -2 } } }, { fx = SpireFx.WINTER_STORM_10, at = "caster", tiles = { { -2, 0 } } }, { fx = SpireFx.WINTER_STORM_11, at = "caster", tiles = { { 0, 0 } } }, { fx = SpireFx.WINTER_STORM_12, at = "caster", tiles = { { 2, 0 } } }, { fx = SpireFx.WINTER_STORM_20, at = "caster", tiles = { { -2, 2 } } }, { fx = SpireFx.WINTER_STORM_21, at = "caster", tiles = { { 0, 2 } } }, { fx = SpireFx.WINTER_STORM_22, at = "caster", tiles = { { 2, 2 } } } } },
	-- Style abilities (gear progression spec 4.2): learned when the class's Mastery reaches 10, never by level alone.
	{ name = "Hearthbreaker", words = "hearthbreaker", voc = { V }, level = 10, style = 1, mana = 60, cd = 12, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 1.8, max = 2.6, range = 1, vuln = { pct = 10, duration = 6 }, cast = SpireFx.GROUND_CRACK, effect = SpireFx.GROUND_CRACK },
	{ name = "Truesight Arrow", words = "truesight arrow", voc = { R }, level = 10, style = 1, mana = 50, cd = 10, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 2.0, max = 3.0, shoot = SpireMissile.LANCE_ARROW, effect = SpireFx.TRUESIGHT_PIERCE, execute = { below = 0.3, bonus = 0.5 } },
	{ name = "Ember Crown", words = "ember crown", voc = { A }, level = 10, style = 1, mana = 120, cd = 12, kind = "attack_area", area = "ring2", element = COMBAT_FIREDAMAGE, min = 1.4, max = 2.2, cast = CONST_ME_ORANGE_ENERGY_SPARK, effect = SpireFx.FIRE_LICK, anim = "burst", step = 90 },
	{ name = "Verdant Surge", words = "verdant surge", voc = { M }, level = 10, style = 1, mana = 140, cd = 12, kind = "heal_party", min = 1.4, max = 2.2, base = 30, radius = 4, effect = SpireFx.FERN_CURL },
	-- Path abilities (P1b, gear spec 4.2): one per path, learned when that path's Mastery reaches 10 (around Floors 4-5).
	-- Only climbers on that path can cast them (`path`). Built from spell kinds that already exist.
	{ name = "Shieldwall Vow", words = "shieldwall vow", voc = { V }, level = 1, style = 2, path = "bulwark", mana = 250, cd = 60, kind = "dr_party", pct = 20, duration = 8, radius = 3, cast = SpireFx.OATH_HALO, effect = CONST_ME_BLOCKHIT },
	{ name = "Red Reckoning", words = "red reckoning", voc = { V }, level = 1, style = 2, path = "reaver", mana = 200, cd = 12, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 2.6, max = 3.6, range = 1, vuln = { pct = 15, duration = 6 }, cast = CONST_ME_WHIRLWIND_BLOW_WHITE, effect = SpireFx.STEEL_ARC },
	{ name = "Farshot", words = "farshot", voc = { R }, level = 1, style = 2, path = "marksman", mana = 150, cd = 14, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 3.0, max = 4.2, range = 7, shoot = SpireMissile.LANCE_ARROW, effect = CONST_ME_HITAREA_GREEN, execute = { below = 0.3, bonus = 0.5 } },
	{ name = "Snarefield", words = "snarefield", voc = { R }, level = 1, style = 2, path = "trapper", mana = 150, cd = 20, kind = "slow_area", radius = 3, duration = 6, cast = CONST_ME_GREEN_RINGS, effect = SpireFx.THORN_BURST },
	{ name = "Cinderfall", words = "cinderfall", voc = { A }, level = 1, style = 2, path = "emberwright", mana = 300, cd = 16, kind = "attack_area", area = "target2", element = COMBAT_FIREDAMAGE, min = 2.4, max = 3.6, base = 20, delay = 900, warn = SpireFx.EMBER_SIGIL, anim = "rain", cast = SpireFx.FIRE_LICK, effect = SpireFx.EMBER_PILLAR },
	{ name = "Arc Cascade", words = "arc cascade", voc = { A }, level = 1, style = 2, path = "stormbinder", mana = 250, cd = 12, kind = "attack_target", element = COMBAT_ENERGYDAMAGE, min = 1.6, max = 2.4, base = 10, chain = { jumps = 5, range = 4, falloff = 0.9 }, shoot = CONST_ANI_ENERGYBALL, effect = SpireFx.VIOLET_BOLT },
	{ name = "Sanctuary Bloom", words = "sanctuary bloom", voc = { M }, level = 1, style = 2, path = "lifebinder", mana = 400, cd = 45, kind = "heal_zone", min = 1.4, max = 2.0, base = 50, radius = 3, duration = 10, cast = SpireFx.THORN_BURST, effect = SpireFx.BLOOM },
	{ name = "Bramble Maw", words = "bramble maw", voc = { M }, level = 1, style = 2, path = "wildcaller", mana = 300, cd = 16, kind = "attack_area", area = "ring2", element = COMBAT_EARTHDAMAGE, min = 2.0, max = 3.0, base = 15, root = 2, anim = "burst", step = 120, cast = SpireFx.THORN_BURST, effect = SpireFx.THORN_BURST },
	-- Final-style abilities (P1c, gear spec 4.2): one per final style, learned at that style's Mastery 10 (around
	-- Floor 8). Only climbers who chose that style can cast them (`final`).
	-- ST1 (style trees v2): Riposte Guard replaces Warden's Oath (Bladeward): for 6 s every melee hit you take strikes back at 60% of your weapon's damage
	{ name = "Riposte Guard", words = "riposte guard", voc = { V }, level = 1, style = 3, final = "bladeward", mana = 300, cd = 30, kind = "riposte", pct = 60, duration = 6, cast = SpireFx.OATH_HALO, effect = SpireFx.OATH_HALO },
	{ name = "Iron Bastion", words = "iron bastion", voc = { V }, level = 1, style = 3, final = "ironwall", mana = 300, cd = 45, kind = "dr_self", pct = 50, duration = 6, taunt = 3, cast = SpireFx.OATH_HALO, effect = CONST_ME_BLOCKHIT },
	{ name = "Crimson Verdict", words = "crimson verdict", voc = { V }, level = 1, style = 3, final = "bloodedge", mana = 300, cd = 14, kind = "attack_target", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 3.6, max = 4.8, range = 1, vuln = { pct = 20, duration = 6 }, cast = CONST_ME_WHIRLWIND_BLOW_WHITE, effect = SpireFx.STEEL_ARC },
	{ name = "Thunder Cleave", words = "thunder cleave", voc = { V }, level = 1, style = 3, final = "stormbreaker", mana = 300, cd = 14, kind = "attack_target", element = COMBAT_ENERGYDAMAGE, scale = "melee", min = 3.0, max = 4.2, range = 1, chain = { jumps = 2, range = 2, falloff = 0.7 }, cast = SpireFx.VIOLET_BOLT, effect = SpireFx.VIOLET_BOLT },
	{ name = "Last Light", words = "last light", voc = { R }, level = 1, style = 3, final = "deadeye", mana = 300, cd = 16, kind = "attack_target", element = COMBAT_HOLYDAMAGE, scale = "distance", min = 4.0, max = 5.5, range = 8, shoot = SpireMissile.LANCE_ARROW, effect = SpireFx.LIGHT_NEEDLES, execute = { below = 0.3, bonus = 0.6 } },
	{ name = "Arrow Squall", words = "arrow squall", voc = { R }, level = 1, style = 3, final = "volley_captain", mana = 400, cd = 18, kind = "attack_area", area = "target3", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 2.2, max = 3.2, delay = 700, anim = "rain", cast = CONST_ME_HITAREA_GREEN, effect = CONST_ME_HITAREA_GREEN },
	{ name = "Hunter's Snare", words = "hunters snare", voc = { R }, level = 1, style = 3, final = "snareweaver", mana = 300, cd = 24, kind = "snare_ring", radius = 2, duration = 12, hold = 2, cast = CONST_ME_GREEN_RINGS, effect = CONST_ME_GROUNDSHAKER },
	{ name = "Wayfarer's Stride", words = "wayfarers stride", voc = { R }, level = 1, style = 3, final = "pathfinder", mana = 250, cd = 30, kind = "party_haste", speed = 0.6, duration = 12, radius = 5, dodge = { pct = 15, duration = 6 }, cast = CONST_ME_WHIRLWIND_BLOW_WHITE, effect = CONST_ME_GREEN_RINGS },
	{ name = "Heart of Cinders", words = "heart of cinders", voc = { A }, level = 1, style = 3, final = "cinderheart", mana = 600, cd = 20, kind = "attack_target", element = COMBAT_FIREDAMAGE, min = 6.0, max = 8.4, base = 60, range = 7, charge = 2000, warn = SpireFx.CINDER_HEART, cast = SpireFx.FIRE_LICK, impact2 = SpireFx.CINDER_BURST }, -- the burst is a second look, a moment after the hit: sent in the same instant, the client never showed it,
	{ name = "Ashen Path", words = "ashen path", voc = { A }, level = 1, style = 3, final = "ashwalker", mana = 300, cd = 14, kind = "trail_dash", tiles = 5, duration = 6, element = COMBAT_FIREDAMAGE, min = 0.8, max = 1.2, base = 10, cast = CONST_ME_ORANGETELEPORT, effect = SpireFx.EMBER_PILLAR },
	{ name = "Eye of the Tempest", words = "eye of the tempest", voc = { A }, level = 1, style = 3, final = "tempest", mana = 600, cd = 20, kind = "attack_area", area = "target3", element = COMBAT_ENERGYDAMAGE, min = 3.0, max = 4.4, base = 30, delay = 900, anim = "rain", effect = SpireFx.TEMPEST_BOLT, show = { { fx = CONST_ME_STORM, tiles = { { 1, 1 } } }, { fx = CONST_ME_STORM, ms = 120, tiles = { { -1, 1 }, { 3, 1 }, { 1, -1 }, { 1, 3 } } }, { fx = CONST_ME_STORM, ms = 240, tiles = { { -1, -1 }, { 3, -1 }, { -1, 3 }, { 3, 3 } } } } }, -- the stock storm cloud nine times over the area, from the middle outward,
	{ name = "Sundering Bolt", words = "sundering bolt", voc = { A }, level = 1, style = 3, final = "spellbreaker", mana = 400, cd = 14, kind = "attack_target", element = COMBAT_ENERGYDAMAGE, min = 3.0, max = 4.4, base = 20, vuln = { pct = 20, duration = 8, jumps = true }, slow = true, drainMana = 0.5, cast = SpireFx.SUNDER_GATHER, shoot = SpireMissile.SUNDER_BOLT, effect = SpireFx.SUNDER_BREAK },
	{ name = "Second Dawn", words = "second dawn", voc = { M }, level = 1, style = 3, final = "dawnmender", mana = 700, cd = 60, kind = "heal_party", min = 3.4, max = 4.8, base = 80, radius = 6, ward = { pct = 10, duration = 10 }, might = { pct = 10, duration = 10 }, cast = SpireFx.BLOOM, effect = SpireFx.BLOOM },
	{ name = "Verdant Lash", words = "verdant lash", voc = { M }, level = 1, style = 3, final = "briarmender", mana = 350, cd = 10, kind = "attack_target", element = COMBAT_EARTHDAMAGE, min = 2.4, max = 3.4, base = 20, range = 6, healAlly = 0.6, shoot = CONST_ANI_EARTH, cast = CONST_ME_GREEN_RINGS, effect = SpireFx.LEAF_WARD },
	{ name = "Worldvine Grasp", words = "worldvine grasp", voc = { M }, level = 1, style = 3, final = "blightcaller", mana = 500, cd = 20, kind = "attack_area", area = "ring3", element = COMBAT_EARTHDAMAGE, min = 3.2, max = 4.6, base = 30, root = 1, poisonGround = { duration = 6, share = 0.15 }, anim = "burst", step = 130, cast = SpireFx.THORN_BURST, effect = SpireFx.THORN_BURST },
	{ name = "Hoarfrost Prison", words = "hoarfrost prison", voc = { M }, level = 1, style = 3, final = "frostwarden", mana = 500, cd = 18, kind = "attack_area", area = "target2", element = COMBAT_ICEDAMAGE, min = 3.0, max = 4.4, base = 25, delay = 900, warn = SpireFx.FROST_SIGIL, anim = "rain", root = 3, cast = SpireFx.ICE_SPIRES, effect = SpireFx.ICE_SPIRES },
	-- (new rows go last: a spell's id is 300 + its place in this list)
	-- ST1b: Snareweaver's net fired from the bow: a short hold on the target (monsters build resistance: style spec 8.3)
	{ name = "Snare Net", words = "snare net", voc = { R }, level = 1, style = 3, final = "snareweaver", mana = 150, cd = 14, kind = "root", duration = 2, range = 6, shoot = SpireMissile.LANCE_ARROW, cast = CONST_ME_GREEN_RINGS, effect = CONST_ME_ROOTS },
	-- ST1b: Hex Spread, the Spellbreaker's own area spell: a weaker 10% mark on up to three monsters it catches (style spec 7.5)
	{ name = "Hex Spread", words = "hex spread", voc = { A }, level = 1, style = 3, final = "spellbreaker", mana = 300, cd = 16, kind = "attack_area", area = "target2", element = COMBAT_ENERGYDAMAGE, min = 1.4, max = 2.2, base = 10, hexMark = { pct = 10, duration = 8, count = 3 }, cast = CONST_ME_PURPLEENERGY, effect = SpireFx.VIOLET_BOLT },
	-- SP2 (2026-12-21, docs/superpowers/specs/2026-12-21-spell-progression-design.md): the seven new spells of the class clocks
	{ name = "Crescent Cut", big = true, words = "crescent cut", voc = { V }, level = 12, mana = 30, cd = 6, kind = "attack_area", area = "front3", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.6, max = 1.0, effect = SpireFx.CRESCENT_EDGE },
	{ name = "Earthsplitter", ranks = true, big = true, evolve = { { impact2 = SpireFx.SPLIT_TEETH }, { impact2 = SpireFx.SPLIT_TEETH3, cast = SpireFx.GROUND_CRACK } }, rankAt = "tiles", words = "earthsplitter", voc = { V }, level = 32, mana = 70, cd = 10, kind = "attack_area", area = "beam", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.7, max = 1.1, anim = "sweep", step = 80, cast = SpireFx.GROUND_CRACK, effect = SpireFx.GROUND_CRACK },
	{ name = "Tremor Stomp", big = true, words = "tremor stomp", voc = { V }, level = 45, mana = 80, cd = 14, kind = "attack_area", area = "ring1", element = COMBAT_PHYSICALDAMAGE, scale = "melee", min = 0.5, max = 0.8, root = 1, anim = "burst", cast = SpireFx.GROUND_CRACK, effect = SpireFx.GROUND_CRACK },
	{ name = "Lance Shot", big = true, words = "lance shot", voc = { R }, level = 47, mana = 80, cd = 8, kind = "attack_area", area = "beam7", element = COMBAT_PHYSICALDAMAGE, scale = "distance", min = 0.8, max = 1.3, anim = "sweep", step = 35, effect = SpireFx.LANCE_WAKE, lance = SpireMissile.LANCE_ARROW },
	{ name = "Cinder Burst", big = true, words = "cinder burst", voc = { A }, level = 6, mana = 35, cd = 6, kind = "attack_area", area = "target1", element = COMBAT_FIREDAMAGE, min = 0.7, max = 1.2, shoot = CONST_ANI_FIRE, effect = SpireFx.CINDER_POP, anim = "burst", step = 70 },
	{ name = "Static Field", words = "static field", voc = { A }, level = 49, mana = 160, cd = 16, kind = "zone", at = "target", area = "target1", duration = 6, element = COMBAT_ENERGYDAMAGE, min = 0.4, max = 0.7, base = 2, shoot = CONST_ANI_ENERGY, effect = CONST_ME_ENERGYAREA, ground = SpireFxNext.STATIC_GROUND },
	{ name = "Springtide", big = true, words = "springtide", voc = { M }, level = 17, mana = 90, cd = 4, kind = "heal_party", min = 0.6, max = 1.0, base = 12, radius = 3, cast = CONST_ME_GREEN_RINGS, effect = SpireFx.SPRING_LAP, ring = SpireFxNext.SPRING_RING },
	-- Challenge (Jay, 2026-12-24: "it should be a totally different spell ... exeta res"; 2026-12-23: "tibia players know
	-- it, know its mechanics and how its works"): Tibia's own challenge, its words, level 20, 30 mana, 2 s, the 3x3
	-- around the caster, bosses included, its red shimmer. The 6 s hold is Jay's (2026-12-23). The words are Jay's.
	{ name = "Challenge", words = "exeta res", voc = { V }, level = 20, mana = 30, cd = 2, kind = "taunt", radius = 1, hold = 6, effect = CONST_ME_MAGIC_RED },
}

-- Retired in the 2026-11-13 overhaul (docs/design/spells.md, "Retired"): First Aid (each vocation now has its own
-- first heal), Beacon (Kindle lasts longer instead), Entangle (renamed Conjure Binding Rune).

-- Pure: the level at which this base vocation learns the row
function SpireSpells.levelFor(row, baseVocation)
	if type(row.level) == "table" then
		return row.level[baseVocation] or math.huge
	end
	return row.level
end

-- Pure: lowest level any vocation learns the row (the engine's own level gate)
function SpireSpells.minLevel(row)
	if type(row.level) ~= "table" then
		return row.level
	end
	local low = math.huge
	for _, l in pairs(row.level) do
		low = math.min(low, l)
	end
	return low
end

-- Pure: the spell group for a row
function SpireSpells.group(row)
	if row.kind == "attack_target" or row.kind == "attack_area" or row.kind == "trail_dash" or (row.kind == "zone" and row.element) then
		return "attack"
	end
	if row.kind:find("heal") then
		return "healing"
	end
	return "support"
end

-- Pure: is this an attack that needs the engine's "aggressive" rules (no casting in safe zones, PvP checks)?
function SpireSpells.aggressive(row)
	local k = row.kind
	return SpireSpells.group(row) == "attack" or k == "root" or k == "mark" or k == "pull_target" or k == "gravity" or k == "vine_wall" or k == "breach"
end

-- Area shapes, drawn facing north with the caster at the bottom (2 or 3 marks the centre; 3 = the centre is hit too).
SpireSpells.AREAS = {
	wave = { { 1, 1, 1 }, { 1, 1, 1 }, { 0, 1, 0 }, { 0, 2, 0 } },
	front3 = { { 1, 1, 1 }, { 0, 2, 0 } }, -- SP2: the three squares in front (Crescent Cut)
	beam = { { 1 }, { 1 }, { 1 }, { 1 }, { 1 }, { 2 } },
	beam7 = { { 1 }, { 1 }, { 1 }, { 1 }, { 1 }, { 1 }, { 1 }, { 2 } },
	bigbeam = { { 1, 1, 1 }, { 1, 1, 1 }, { 1, 1, 1 }, { 1, 1, 1 }, { 0, 1, 0 }, { 0, 1, 0 }, { 0, 2, 0 } },
	ring1 = { { 1, 1, 1 }, { 1, 2, 1 }, { 1, 1, 1 } },
	ring2 = { { 0, 1, 1, 1, 0 }, { 1, 1, 1, 1, 1 }, { 1, 1, 2, 1, 1 }, { 1, 1, 1, 1, 1 }, { 0, 1, 1, 1, 0 } },
	ring3 = { { 0, 0, 1, 1, 1, 0, 0 }, { 0, 1, 1, 1, 1, 1, 0 }, { 1, 1, 1, 1, 1, 1, 1 }, { 1, 1, 1, 2, 1, 1, 1 }, { 1, 1, 1, 1, 1, 1, 1 }, { 0, 1, 1, 1, 1, 1, 0 }, { 0, 0, 1, 1, 1, 0, 0 } },
	square1 = { { 1, 1, 1 }, { 1, 3, 1 }, { 1, 1, 1 } },
	-- centred on the target (needs a target)
	target1 = { { 1, 1, 1 }, { 1, 3, 1 }, { 1, 1, 1 } },
	target2 = { { 0, 1, 1, 1, 0 }, { 1, 1, 1, 1, 1 }, { 1, 1, 3, 1, 1 }, { 1, 1, 1, 1, 1 }, { 0, 1, 1, 1, 0 } },
	target3 = { { 0, 0, 1, 1, 1, 0, 0 }, { 0, 1, 1, 1, 1, 1, 0 }, { 1, 1, 1, 1, 1, 1, 1 }, { 1, 1, 1, 3, 1, 1, 1 }, { 1, 1, 1, 1, 1, 1, 1 }, { 0, 1, 1, 1, 1, 1, 0 }, { 0, 0, 1, 1, 1, 0, 0 } },
}
SpireSpells.DIRECTIONAL = { wave = true, beam = true, beam7 = true, bigbeam = true, front3 = true }
SpireSpells.ON_TARGET = { target1 = true, target2 = true, target3 = true }

-- Pure: the tiles of an area as offsets from its centre, turned to face `dir` (0 north, 1 east, 2 south, 3 west).
-- Each entry: { dx, dy, ring = distance from the centre, row = distance in front of the caster }.
function SpireSpells.areaOffsets(areaName, dir)
	local grid = SpireSpells.AREAS[areaName]
	local cx, cy
	for y, line in ipairs(grid) do
		for x, v in ipairs(line) do
			if v >= 2 then
				cx, cy = x, y
			end
		end
	end
	local out = {}
	for y, line in ipairs(grid) do
		for x, v in ipairs(line) do
			if v == 1 or v == 3 then
				local dx, dy = x - cx, y - cy
				local rx, ry = dx, dy
				if dir == 1 then
					rx, ry = -dy, dx
				elseif dir == 2 then
					rx, ry = -dx, -dy
				elseif dir == 3 then
					rx, ry = dy, -dx
				end
				table.insert(out, { dx = rx, dy = ry, ring = math.max(math.abs(dx), math.abs(dy)), row = -dy })
			end
		end
	end
	return out
end

-- Pure: split an area's tiles into the stages of its animation. Returns a list of stages (each a list of offsets)
-- and the milliseconds between stages. rnd(n) returns 1..n (math.random in the game, fixed in tests).
function SpireSpells.stages(row, dir, rnd)
	local tiles = SpireSpells.areaOffsets(row.area, dir or 0)
	local anim = row.anim
	if not anim then
		return { tiles }, 0
	end
	local stages = {}
	local function put(i, t)
		stages[i] = stages[i] or {}
		table.insert(stages[i], t)
	end
	if anim == "burst" then
		for _, t in ipairs(tiles) do
			put(t.ring + 1, t)
		end
	elseif anim == "sweep" then
		for _, t in ipairs(tiles) do
			put(math.max(1, t.row), t)
		end
	elseif anim == "spiral" then
		table.sort(tiles, function(a, b)
			return math.atan2(a.dx, -a.dy) % (2 * math.pi) < math.atan2(b.dx, -b.dy) % (2 * math.pi)
		end)
		for i, t in ipairs(tiles) do
			put(i, t)
		end
	elseif anim == "rain" then
		for i = #tiles, 2, -1 do
			local j = rnd(i)
			tiles[i], tiles[j] = tiles[j], tiles[i]
		end
		local per = math.max(1, math.ceil(#tiles / 8))
		for i, t in ipairs(tiles) do
			put(math.ceil(i / per), t)
		end
	end
	-- close gaps (a shape may have no tile on some ring or row)
	local packed = {}
	local last = 0
	for i in pairs(stages) do
		last = math.max(last, i)
	end
	for i = 1, last do
		if stages[i] then
			table.insert(packed, stages[i])
		end
	end
	return packed, row.step or (anim == "rain" and 110 or 100)
end

-- Pure: how many tiles an area covers (used by the balance test)
-- How far the line-shaped areas reach in front of the caster (used by the test autopilot's fight kit)
SpireSpells.DIRECTIONAL = { beam = 5, bigbeam = 6, wave = 3, beam7 = 7, front3 = 1 }

function SpireSpells.areaSize(areaName)
	return #SpireSpells.areaOffsets(areaName, 0)
end

-- Pure: the look of a spell (row.evolve upgrades the cast/shoot/effect/impact2 fields). A signature spell
-- (row.ranks == true, SP2) grows with its rank: the first step is rank 2's look, the second rank 3's. Any other
-- spell with steps grows with the caster's level.
function SpireSpells.visuals(row, level, rank)
	local v = { cast = row.cast, shoot = row.shoot, effect = row.effect, impact2 = row.impact2 }
	for i, step in ipairs(row.evolve or {}) do
		local reached
		if row.ranks == true then
			reached = (rank or 1) >= i + 1
		else
			reached = level >= step.level
		end
		if reached then
			for _, k in ipairs({ "cast", "shoot", "effect", "impact2", "rankDelay" }) do -- rankDelay: a rank's own wait for its look
				if step[k] ~= nil then -- false takes an earlier step's look away
					v[k] = step[k] or nil
				end
			end
		end
	end
	return v
end

-- Pure: a spell of several elements (row.elements). The look for a tile: neighbours never share one.
-- A critical hit's "CRIT!" mark and a spell's own hit picture on one tile. The game client thins pictures that land on
-- one tile close together whenever it is busy (its "optimize" setting, on by default): a picture that is not bigger
-- than the one before it is thrown away unless the earlier one has already played a third of its frames. Sent in the
-- same instant, only the mark showed (filmed 2026-12-26 on Shield Bash and Recoil Shot; the lead: "both must show");
-- a picture sent a tenth of a second after the mark was still thrown away when it was a small one (Shield Bash,
-- filmed the same night). So the order is turned round: the spell's picture goes out at the hit, as always, and the
-- mark follows CRIT_AFTER_MS later, long enough for the client to keep both. Every crit mark goes through critMark,
-- which holds it for an instant; the spell code calls holdMark for the tile it is about to draw on. A crit with no
-- spell picture (a weapon swing) shows its mark at once. Damage and its moment are untouched.
SpireSpells.CRIT_AFTER_MS = 450 -- the mark is 14 frames: the client wants the picture before it about 400 ms old
SpireSpells.critPending, SpireSpells.critCount = {}, 0
local function tileKey(pos)
	return pos.x .. ":" .. pos.y .. ":" .. pos.z
end
-- the mark for this tile goes out now, or (held by a spell picture, first time round) CRIT_AFTER_MS from now
function SpireSpells.critFlush(key)
	local p = SpireSpells.critPending[key]
	if not p then
		return "none"
	end
	if p.held and not p.waited then
		p.waited = true
		addEvent(SpireSpells.critFlush, SpireSpells.CRIT_AFTER_MS, key)
		return "later"
	end
	SpireSpells.critPending[key] = nil
	SpireSpells.critCount = math.max(0, SpireSpells.critCount - 1)
	Position(p.x, p.y, p.z):sendMagicEffect(CONST_ME_CRITICAL_DAMAGE or CONST_ME_EXPLOSIONHIT)
	return "sent"
end
function SpireSpells.critMark(pos)
	local key = tileKey(pos)
	if SpireSpells.critPending[key] then -- one mark a tile at a time
		return
	end
	if SpireSpells.critCount >= 200 then -- never a long memory
		SpireSpells.critPending, SpireSpells.critCount = {}, 0
	end
	SpireSpells.critPending[key] = { x = pos.x, y = pos.y, z = pos.z }
	SpireSpells.critCount = SpireSpells.critCount + 1
	addEvent(SpireSpells.critFlush, 1, key)
end
-- a spell picture is about to go to this tile: a mark waiting for it steps back. True if one was waiting.
function SpireSpells.holdMark(pos)
	local p = SpireSpells.critPending[tileKey(pos)]
	if p and not p.waited then
		p.held = true
		return true
	end
	return false
end

function SpireSpells.tileLook(list, dx, dy)
	return list[(dx + 2 * dy) % #list + 1]
end

-- The eight tiles a fork strikes, row by row from the top left (a row's fork.looks follows this order)
SpireSpells.FORK_TILES = { { -1, -1 }, { 0, -1 }, { 1, -1 }, { -1, 0 }, { 1, 0 }, { -1, 1 }, { 0, 1 }, { 1, 1 } }

-- Pure: how long a shot is in the air, in milliseconds (the client's own rule: 150 times the root of the distance)
function SpireSpells.flightTime(from, to)
	local dx, dy = to.x - from.x, to.y - from.y
	return math.floor(150 * math.sqrt(math.sqrt(dx * dx + dy * dy)))
end

-- Pure: the hand-drawn ground loop a zone shows on one tile (nil: the row's ordinary effect). `grounds` is a list of
-- loops laid by the tile's place on the map, so that with three no tile has its own loop beside or below it;
-- `ground` is one loop for every tile. `on` is SpireFxNext.ON.
function SpireSpells.groundLook(row, pos, on)
	if not on then
		return nil
	end
	if row.grounds then
		return SpireSpells.tileLook(row.grounds, pos.x, pos.y)
	end
	return row.ground or nil
end

-- Pure: part k of n of a whole number; the parts always add up to the whole.
function SpireSpells.share(total, k, n)
	return math.floor(total * k / n) - math.floor(total * (k - 1) / n)
end

-- Pure: extra damage share from a row's execute / opener riders, for a target at this health share (0..1)
function SpireSpells.riderBonus(row, healthShare)
	local bonus = 0
	if row.execute and healthShare <= row.execute.below then
		bonus = bonus + row.execute.bonus
	end
	if row.opener and healthShare >= 1 then
		bonus = bonus + row.opener.bonus
	end
	return bonus
end

-- Elemental Clash (docs/design/spells.md 3.5): a spell leaves its element on a monster for a few seconds; the next
-- spell of a DIFFERENT element (from anyone) clashes with it for extra damage and uses the mark up.
-- Physical spells and weapon arts never leave a mark, but they do set off a clash.
SpireClash = { BONUS_PCT = 25, SECONDS = 8, state = {} } -- creatureId -> { el, untilTime }
SpireClash.burst = {} -- creatureId -> true while the hit that set off a clash is being shown
SpireClash.NAMES = {
	["energy+fire"] = "Flashfire", ["fire+ice"] = "Steamburst", ["earth+fire"] = "Wildfire", ["fire+holy"] = "Sunflare",
	["energy+ice"] = "Shatterstorm", ["earth+energy"] = "Groundstrike", ["energy+holy"] = "Skyfire",
	["earth+ice"] = "Rimethorn", ["holy+ice"] = "Prism", ["earth+holy"] = "Blossom",
}

-- Pure: what happens when damage of element `el` ("fire", "energy", "ice", "earth", "holy", "physical" or nil for
-- anything else) lands on a creature whose current mark is `mark` (or nil).
-- Returns bonusPct, newMark (false = clear it, nil = leave it), clashName.
function SpireClash.resolve(mark, el)
	if not el then
		return 0, nil, nil
	end
	if mark and mark ~= el then
		local a, b = mark, el
		if a > b then
			a, b = b, a
		end
		return SpireClash.BONUS_PCT, false, SpireClash.NAMES[a .. "+" .. b] or "Breaker"
	end
	if el == "physical" then
		return 0, nil, nil
	end
	return 0, el, nil
end

-- Speed changes (haste, slows, roots). Canary's speed formula gives the NEW speed, not the change:
--   new speed = a * (base speed - 40) + b,   and the engine never lets a creature go below speed 40.
-- So "pct faster" (0.3 = 30% faster, -0.4 = 40% slower) is a = b / 40 = 1 + pct. Writing the change instead
-- (a = 0.3) made Quickstep leave you at a third of your speed and every slow freeze its target (fixed 2026-11-17).
function SpireSpells.speedFormula(pct)
	local m = 1 + pct
	return m, 40 * m, m, 40 * m
end

-- Pure: the speed a creature with this base speed ends up with (what the engine will compute), for tests
function SpireSpells.speedAfter(base, pct)
	local m = 1 + pct
	return math.max(40, math.floor(m * (base - 40) + 40 * m))
end

-- set a speed condition (CONDITION_HASTE or CONDITION_PARALYZE) to pct faster or slower
function SpireSpells.setSpeed(condition, pct)
	condition:setFormula(SpireSpells.speedFormula(pct))
	return condition
end

-- PvP rules for spells (DESIGN 6.7, Jay 2026-11-17: the proven Tibia core plus terrain and counters) ------------
SpireSpells.PVP = {
	ROOT_IMMUNE = 4, -- seconds after a root or slow ends before the same player can be held again
	RIDER_SHARE = 0.5, -- finishers and openers give half their bonus against players
}

-- Pure: how long a root or slow holds. Monsters: the full time. Players: half (at least 1 s), never again within
-- ROOT_IMMUNE seconds after the last one ended; in a Wild PvP arena event, the full time with no immunity.
-- Returns seconds (0 = immune) and the new immunity end (nil = unchanged).
function SpireSpells.holdSeconds(isPlayer, seconds, heldUntil, now, wild)
	if not isPlayer or wild then
		return seconds, nil
	end
	if heldUntil and heldUntil > now then
		return 0, nil
	end
	local secs = math.max(1, math.floor(seconds / 2))
	return secs, now + secs + SpireSpells.PVP.ROOT_IMMUNE
end

-- ST1 (style spec 8.3, Jay 2026-11-28: "an emergency button, not a way to win"): every monster builds resistance to
-- holds. A second hold within 10 s lasts half as long; a third does nothing and the monster is immune for 10 s. Bosses
-- and other hard monsters can be held once, then are immune for 30 s. rec = { count, lastAt, immuneUntil } (changed in
-- place). Returns the share of the hold that lands (1, 0.5 or 0).
SpireSpells.HOLD_WINDOW, SpireSpells.HOLD_IMMUNE, SpireSpells.HOLD_IMMUNE_HARD = 10, 10, 30
function SpireSpells.monsterHold(rec, now, hard)
	if rec.immuneUntil and now < rec.immuneUntil then
		return 0
	end
	if hard then
		rec.immuneUntil = now + SpireSpells.HOLD_IMMUNE_HARD
		return 1
	end
	if rec.lastAt and now - rec.lastAt < SpireSpells.HOLD_WINDOW then
		rec.count = (rec.count or 0) + 1
	else
		rec.count = 1
	end
	rec.lastAt = now
	if rec.count == 1 then
		return 1
	elseif rec.count == 2 then
		return 0.5
	end
	rec.count, rec.immuneUntil = 0, now + SpireSpells.HOLD_IMMUNE
	return 0
end
SpireSpells.HARD_HEALTH = 1500 -- monsters with this much health or more (bosses, elites) count as hard

-- Pure: a finisher or opener bonus, weaker against players
function SpireSpells.pvpBonus(bonus, targetIsPlayer)
	return targetIsPlayer and bonus * SpireSpells.PVP.RIDER_SHARE or bonus
end

-- Is a Wild PvP arena event (every push, pull, slow and root at full strength on players) running at this spot?
function SpireSpells.wildAt(pos)
	local cur = SpireArena and SpireArena.current
	return cur ~= nil and cur.phase == "running" and SpireArena.KINDS[cur.kind].wild == true and SpirePvP ~= nil and SpirePvP.zoneAt(pos) == "arena"
end

-- Walls: the Mystic's vines (fire burns them) and the Arcanist's barrier (Breach Arrow breaks either early)
SpireSpells.VINES = { ITEM_WILDGROWTH, ITEM_WILDGROWTH_SAFE }
SpireSpells.BARRIERS = { ITEM_MAGICWALL, ITEM_MAGICWALL_SAFE }

-- remove the first item with one of these ids from a tile; true if one was there
function SpireSpells.removeFrom(pos, ids)
	local tile = Tile(pos)
	if not tile then
		return false
	end
	for _, id in ipairs(ids) do
		local it = tile:getItemById(id)
		if it then
			it:remove()
			return true
		end
	end
	return false
end

function SpireSpells.burnVines(pos)
	if SpireSpells.removeFrom(pos, SpireSpells.VINES) then
		pos:sendMagicEffect(CONST_ME_FIREAREA)
		return true
	end
	if SpireFeatures and SpireFeatures.burnVineAt then -- FD2b / J15b: and Thornsnap Hollow's vine walls
		return SpireFeatures.burnVineAt(pos)
	end
	return false
end

-- Breach Arrow: the first vine or barrier within `tiles` straight ahead breaks. Returns where, or nil.
function SpireSpells.breakFirstWall(from, dir, tiles)
	local pos = Position(from)
	for _ = 1, tiles do
		pos:getNextPosition(dir)
		local tile = Tile(pos)
		if not tile then
			return nil
		end
		if SpireSpells.removeFrom(pos, SpireSpells.VINES) or SpireSpells.removeFrom(pos, SpireSpells.BARRIERS) then
			return pos
		end
		if tile:hasProperty(CONST_PROP_BLOCKPROJECTILE) then
			return nil
		end
	end
	return nil
end

-- Pure: the tiles of a Vinewall: `width` tiles across, `ahead` tiles in front of you (dir 0 N, 1 E, 2 S, 3 W)
function SpireSpells.wallTiles(x, y, dir, width, ahead)
	local fx, fy = ({ [0] = 0, 1, 0, -1 })[dir], ({ [0] = -1, 0, 1, 0 })[dir]
	local sx, sy = -fy, fx
	local half = math.floor(width / 2)
	local out = {}
	for i = -half, width - 1 - half do
		table.insert(out, { x = x + fx * ahead + sx * i, y = y + fy * ahead + sy * i })
	end
	return out
end

-- Pure: Skystep needs a real gap. gapHasFloor = the tile you would pass through (above your head when going up,
-- in front of you when going down) has a floor.
function SpireSpells.levitateGapFree(gapHasFloor)
	return not gapHasFloor
end

-- Lost Arts: a player knows one once every story quest of its floor is done
function SpireSpells.knowsLostArt(row, floorStoryDone)
	return not row.lostArt or floorStoryDone(row.lostArt)
end

-- Pure: may this base vocation use this spell row?
function SpireSpells.allowed(row, baseVocation)
	if row.retired then -- SP2: folded into another spell; the row stays so later spell ids do not move
		return false
	end
	if row.voc == "all" then
		return baseVocation >= 1 and baseVocation <= 4
	end
	for _, v in ipairs(row.voc) do
		if v == baseVocation then
			return true
		end
	end
	return false
end

-- Pure: spells that unlock exactly at `level` for this vocation (for the "you learned" message; Lost Arts excluded)
function SpireSpells.unlockedAt(level, baseVocation)
	local out = {}
	for _, row in ipairs(SpireSpells.list) do
		if not row.lostArt and not row.style and SpireSpells.allowed(row, baseVocation) and SpireSpells.levelFor(row, baseVocation) == level then
			table.insert(out, row)
		end
	end
	return out
end

-- SP2: a spell a class already has can learn something at a later level (row.gains: { level, name, text, set }) and
-- one spell can become another (row.untilLevel, row.becomes). Pure: the row as a caster of this level casts it.
local EFFECTIVE = setmetatable({}, { __mode = "k" })
function SpireSpells.effective(row, level)
	if not row.gains then
		return row
	end
	local n = 0
	for i, g in ipairs(row.gains) do
		if level >= g.level then
			n = i
		end
	end
	if n == 0 then
		return row
	end
	local made = EFFECTIVE[row]
	if not made then
		made = {}
		EFFECTIVE[row] = made
	end
	if not made[n] then
		local copy = {}
		for k, v in pairs(row) do
			copy[k] = v
		end
		for i = 1, n do
			for k, v in pairs(row.gains[i].set) do
				copy[k] = v
			end
		end
		made[n] = copy
	end
	return made[n]
end

-- Pure: the upgrades this vocation's spells learn exactly at `level`: { { row, gain } }
function SpireSpells.gainsAt(level, baseVocation)
	local out = {}
	for _, row in ipairs(SpireSpells.list) do
		if row.gains and SpireSpells.allowed(row, baseVocation) then
			for _, g in ipairs(row.gains) do
				if g.level == level then
					table.insert(out, { row = row, gain = g })
				end
			end
		end
	end
	return out
end

-- Pure: the next level above `level` at which this vocation learns something (a spell, or an upgrade to one it
-- has), and the names it learns then
function SpireSpells.nextUnlock(level, baseVocation)
	local best, names = nil, {}
	local function see(l, name)
		if l > level and (not best or l < best) then
			best, names = l, { name }
		elseif l == best then
			table.insert(names, name)
		end
	end
	for _, row in ipairs(SpireSpells.list) do
		if not row.lostArt and not row.style and SpireSpells.allowed(row, baseVocation) then
			see(SpireSpells.levelFor(row, baseVocation), row.name)
			for _, g in ipairs(row.gains or {}) do
				see(g.level, row.name .. ": " .. g.name)
			end
		end
	end
	return best, names
end

-- Pure: damage/heal range for a row. stat = the scaling value (magic level, weapon skill or character level).
function SpireSpells.range(row, level, stat)
	local base = row.base or 5
	if row.scale == "level" then
		return math.floor(level * row.min + base), math.floor(level * row.max + base * 2)
	end
	return math.floor(level / 5 + stat * row.min + base), math.floor(level / 5 + stat * row.max + base * 2)
end

-- Timed damage reduction / damage-taken marks / last-stand (Iron Hide, Guardian Stance, Barkskin, Lifeward,
-- Tracker's Mark, Undying Oath)
SpireBuffs = { reduce = {}, mark = {}, undying = {}, reflect = {}, seed = {}, held = {} } -- creatureId -> { pct, untilTime }; held: time until a player can be rooted again

function SpireBuffs.addReduction(creatureId, pct, seconds)
	local cur = SpireBuffs.reduce[creatureId]
	if cur and cur.untilTime > os.time() and cur.pct > pct then
		return -- a stronger buff is already running; same buff never stacks
	end
	SpireBuffs.reduce[creatureId] = { pct = pct, untilTime = os.time() + seconds }
end

-- Standard of Defiance (Jay, 2026-12-23: "some kinda of team area buff that from the flag everyone x amount of tiles
-- away receives it as long as they are in the area"): a planted banner shelters its planter's party while they stand
-- within its radius, and only then. banners: list of { owner, x, y, z, radius, pct, untilTime }.
SpireBuffs.banners = SpireBuffs.banners or {}

-- Pure: the damage reduction a creature standing at (x, y, z) has from the banners that are its own side's.
-- mine(b) says whether banner b was planted by the creature or by someone in its party. The strongest one counts.
function SpireBuffs.bannerPct(banners, x, y, z, now, mine)
	local best = 0
	for _, b in ipairs(banners) do
		if b.untilTime > now and b.z == z and math.max(math.abs(b.x - x), math.abs(b.y - y)) <= b.radius and b.pct > best and mine(b) then
			best = b.pct
		end
	end
	return best
end

SpireBuffs.unpushable = SpireBuffs.unpushable or {} -- ST1b Iron Bastion: creature id -> until (os.time)

function SpireBuffs.addMark(creatureId, pct, seconds)
	SpireBuffs.mark[creatureId] = { pct = pct, untilTime = os.time() + seconds }
end

-- Pure: final damage after reduction and mark percentages
function SpireBuffs.apply(damage, reducePct, markPct)
	local sign = damage < 0 and -1 or 1 -- damage can arrive negative: round the size, keep the sign
	return sign * math.floor(math.abs(damage) * (1 - (reducePct or 0) / 100) * (1 + (markPct or 0) / 100))
end

-- Pure: Undying Oath. Damage that would take health to 0 or below leaves 1 instead.
function SpireBuffs.undyingClamp(health, damage)
	if damage >= health then
		return math.max(0, health - 1)
	end
	return damage
end

-- G4 (Grok playtest, 2026-11-24): saying a target spell with nothing targeted did nothing at all, not even a message.
-- Talk actions are checked before spells, so each target spell gets one: no target -> a clear line and no cast;
-- a target -> carry on to the spell. Called from the spell registration scripts.
-- In Canary a talk action that returns TRUE has handled the words (nothing else runs) and FALSE lets them carry on
-- to the spells and chat (dev_pilot.lua found the same). This used to be the other way round, so from 2026-11-24
-- every target spell was swallowed whenever a target WAS set (found 2026-11-25 by P8's mana check in the client).
SpireSpells.hinted = SpireSpells.hinted or {} -- first word -> { full spell words = true }

-- Pure: is `said` (lower case, spaces squeezed) one of the target spells in `set`?
function SpireSpells.isHinted(set, said)
	return set ~= nil and set[said] == true
end

function SpireSpells.needTargetHint(words)
	words = words:lower()
	local first = words:match("^(%S+)")
	if SpireSpells.hinted[first] then
		SpireSpells.hinted[first][words] = true
		return
	end
	SpireSpells.hinted[first] = { [words] = true }
	-- the engine matches a talk action by the first word said; the rest arrives as `param`
	local ta = TalkAction(first)
	function ta.onSay(player, w, param)
		local said = (first .. " " .. (param or "")):lower():gsub("%s+", " "):gsub("%s$", "")
		if not SpireSpells.isHinted(SpireSpells.hinted[first], said) or player:getTarget() then
			return false -- not a target spell, or a target is set: carry on (chat or the spell)
		end
		player:sendTextMessage(MESSAGE_STATUS, "You need a target: click a monster first (or pick it in the Battle List), then use " .. said .. ".")
		return true -- handled: no cast
	end
	ta:separator(" ")
	ta:groupType("normal")
	ta:register()
end
