#!/usr/bin/env python3
"""The Floor 1 bosses' palettes, written into palette.json (run after changing a colour here).

  python art/pipeline/boss_palettes.py

Each colour is a (dark, light, mid) anchor triple turned into an 8-tone ramp by outfit_palette.ramp(), so a
recolour is a one-line change here, never a hand edit in palette.json.
"""
from __future__ import annotations

import json
from pathlib import Path

from outfit_palette import ramp

# Gate Hound: sooty slate-blue coat (Tibia's Hellhound is red-black; our boar is charcoal), ash muzzles,
# black iron collars with pale steel spikes, ember eyes and ember-lit jaws.
SLATE = ((38, 45, 62), (160, 174, 192), (78, 92, 114))   # shadows deep blue-grey, never black
SLATE_DARK = ((28, 34, 48), (112, 124, 142), (58, 68, 86))
ASH = ((40, 38, 44), (214, 206, 196), (128, 122, 122))
IRON = ((40, 44, 56), (226, 230, 236), (120, 126, 140))   # lighter than the coat, so the collar reads as a band
STEEL = ((60, 62, 72), (246, 246, 240), (168, 170, 176))
EMBER = ((96, 18, 6), (255, 214, 120), (246, 110, 30))
NIGHT = ((6, 7, 12), (40, 44, 58), (20, 22, 32))

GATE_HOUND = {
    "body": ramp(*SLATE), "head": ramp(*SLATE), "head2": ramp(*SLATE), "tail_base": ramp(*SLATE),
    "belly": ramp(*ASH), "snout": ramp(*ASH), "snout2": ramp(*ASH), "bib": ramp(*ASH),
    "nose": ramp((8, 8, 12), (90, 90, 100), (30, 30, 38)), "ear": ramp(*SLATE_DARK),
    "eye": [[255, 150, 40]],
    "leg_near": ramp(*SLATE_DARK), "leg_far": ramp((6, 8, 12), (56, 62, 74), (22, 26, 36)),
    "paw_near": ramp(*NIGHT), "paw_far": ramp((4, 5, 8), (26, 28, 36), (12, 14, 20)),
    "tail_tip": ramp(*NIGHT), "saddle": ramp(*SLATE_DARK), "brow": ramp((16, 18, 26), (58, 64, 80)),   # saddle: a darker ridge, not black spots
    "line": ramp((6, 4, 6), (40, 24, 20)), "collar": ramp(*IRON), "spike": ramp(*STEEL),
    "maw": ramp(*EMBER), "claw": ramp(*STEEL), "scar": ramp((70, 60, 66), (196, 184, 180)),
}

# Axe-Lord of the Stair: rusted bronze plate with teal patina, a ragged crimson tabard, dark leather, bone horns on
# the helm, pale steel axe blades, a gold glow through the visor slit. (Tibia's knights are steel and blue.)
BRONZE = ((38, 20, 10), (250, 206, 130), (150, 92, 40))
BRONZE_DARK = ((24, 13, 8), (190, 140, 80), (96, 58, 28))
PATINA = ((18, 46, 42), (156, 210, 184), (64, 124, 106))
CRIMSON = ((48, 8, 14), (232, 90, 76), (150, 28, 34))
LEATHER = ((20, 12, 8), (130, 88, 56), (64, 40, 24))
BONE = ((70, 58, 40), (246, 236, 210), (176, 160, 130))
GOLD = ((110, 70, 12), (255, 236, 150), (222, 168, 44))
WOOD = ((28, 16, 10), (150, 104, 62), (82, 52, 30))
BLADE = ((64, 70, 84), (252, 254, 255), (176, 186, 202))

AXE_LORD = {
    "helm": ramp(*BRONZE), "skin": ramp(*BRONZE), "hair": ramp(*BRONZE_DARK), "strand": ramp(*BRONZE_DARK),
    "torso": ramp(*BRONZE), "bronze": ramp(*BRONZE), "arm_a": ramp(*BRONZE_DARK), "arm_b": ramp(*BRONZE_DARK),
    "hand": ramp(*BRONZE_DARK), "cuff": ramp(*GOLD), "leg_a": ramp(*LEATHER), "leg_b": ramp(*LEATHER),
    "boot_a": ramp(*BRONZE_DARK), "boot_b": ramp(*BRONZE_DARK), "sole": [[14, 10, 8]] * 8,
    "belt": ramp(*LEATHER), "buckle": ramp(*GOLD), "patina": ramp(*PATINA), "cloth": ramp(*CRIMSON),
    "trim": ramp(*GOLD), "emblem": ramp(*GOLD), "rivet": ramp(*GOLD), "horn": ramp(*BONE),
    "visor": ramp((6, 4, 4), (44, 28, 22)), "eye": [[255, 226, 150]], "brow": ramp((6, 4, 4), (44, 28, 22)),
    "nose": ramp(*BRONZE), "haft": ramp(*WOOD), "wrap": ramp(*LEATHER), "steel": ramp(*BLADE),
    "edge": ramp((140, 150, 166), (255, 255, 255)), "line": ramp((16, 8, 4), (70, 40, 20)), "knee": ramp(*BRONZE),
}

EMBER_GLOW = ((150, 40, 6), (255, 236, 160), (255, 128, 30))
AXE_LORD["glow"] = ramp(*EMBER_GLOW)

# The last phase must read as a different fight at a glance (Jay, 2026-11-25: "If there is supposed to be a visual
# phase shift, my eyes can't pick it up"): scorched, blackened bronze, fire glowing through cracks in the plate,
# red eyes, a red-hot edge on the blade, a darker, burnt tabard.
SCORCHED = ((16, 10, 8), (150, 104, 66), (66, 40, 22))
SCORCHED_DARK = ((10, 7, 6), (106, 74, 48), (42, 26, 16))
AXE_LORD_BLADE = {**AXE_LORD,
    "helm": ramp(*SCORCHED), "skin": ramp(*SCORCHED), "torso": ramp(*SCORCHED), "bronze": ramp(*SCORCHED),
    "nose": ramp(*SCORCHED), "knee": ramp(*SCORCHED), "hair": ramp(*SCORCHED_DARK), "strand": ramp(*SCORCHED_DARK),
    "arm_a": ramp(*SCORCHED_DARK), "arm_b": ramp(*SCORCHED_DARK), "hand": ramp(*SCORCHED_DARK),
    "boot_a": ramp(*SCORCHED_DARK), "boot_b": ramp(*SCORCHED_DARK),
    "patina": ramp((20, 30, 26), (96, 120, 104), (44, 62, 54)), "cloth": ramp((28, 6, 8), (150, 46, 34), (84, 16, 18)),
    "eye": [[255, 60, 30]], "edge": ramp(*EMBER_GLOW), "glow": ramp(*EMBER_GLOW),
}

# Old Tusk: the Bristle Boar grown ancient (secret boss in the Boar Meadow): grizzled charcoal frosted grey on the
# back and muzzle, the ember crest burnt down to pale frosted tips, a yellowed tusk, old arrows in his back.
GRIZZLE = ((24, 20, 18), (172, 164, 154), (70, 62, 56))
OLD_TUSK = {
    "body": ramp(*GRIZZLE), "head": ramp(*GRIZZLE), "tail_base": ramp(*GRIZZLE),
    "belly": ramp((26, 20, 18), (128, 112, 104), (62, 52, 48)), "snout": ramp((44, 38, 36), (196, 184, 176), (112, 100, 94)),
    "nose": ramp((96, 70, 66), (234, 212, 204), (170, 138, 130)), "ear": ramp((18, 14, 14), (110, 100, 96), (52, 46, 44)),
    "eye": [[255, 54, 24]],
    "leg_near": ramp((20, 16, 16), (112, 104, 98), (52, 46, 42)), "leg_far": ramp((12, 10, 10), (60, 54, 52), (30, 26, 24)),
    "paw_near": ramp((8, 7, 8), (60, 54, 52), (28, 24, 24)), "paw_far": ramp((6, 5, 6), (32, 28, 28), (16, 14, 14)),
    "tail_tip": ramp((70, 14, 8), (250, 220, 190), (200, 90, 40)),
    "crest": ramp((70, 14, 8), (255, 206, 150), (224, 92, 34)),       # still ember, a little paler at the tips
    "frost": ramp((48, 44, 42), (170, 164, 158), (100, 94, 90)),   # grizzle: grey frosting, never white patches
    "tusk": ramp((110, 88, 54), (252, 240, 204), (200, 176, 124)), "brow": ramp((8, 6, 8), (30, 26, 28)),
    "shaft": ramp((40, 26, 16), (196, 160, 112), (120, 88, 56)), "fletch": ramp((96, 92, 86), (252, 250, 244), (196, 192, 184)),   # white feathers: not the crest
    "scar": ramp((96, 70, 72), (222, 196, 190), (160, 128, 126)),
}

# Hollowfang: the Wolf Copse's hidden master. Night-black with an indigo cast (Tibia's wolves are grey, our alpha is
# teal-silver), a bone-white streak from brow to tail, one great ivory fang, yellow-green eyes.
NIGHTFUR = ((22, 20, 34), (138, 134, 162), (56, 52, 78))
HOLLOWFANG = {
    "body": ramp(*NIGHTFUR), "head": ramp(*NIGHTFUR), "tail_base": ramp(*NIGHTFUR),
    "belly": ramp((26, 24, 36), (120, 116, 136), (60, 56, 74)), "snout": ramp((30, 28, 40), (150, 146, 164), (74, 70, 90)),
    "bib": ramp((40, 38, 50), (176, 172, 186), (96, 92, 110)), "nose": ramp((6, 6, 10), (60, 58, 70), (24, 22, 30)),
    "ear": ramp((14, 12, 22), (96, 92, 116), (40, 36, 56)), "eye": [[206, 255, 96]],
    # legs a step LIGHTER than the coat and far legs darker, so each leg reads on its own; pale grey socks
    "leg_near": ramp((34, 32, 48), (164, 160, 186), (78, 74, 102)), "leg_far": ramp((12, 11, 18), (72, 68, 90), (32, 30, 44)),
    "paw_near": ramp((70, 68, 78), (226, 224, 230), (150, 148, 158)), "paw_far": ramp((36, 34, 42), (120, 118, 128), (72, 70, 80)),
    "tail_tip": ramp((110, 106, 100), (250, 248, 240), (196, 192, 184)),
    "saddle": ramp((12, 11, 20), (84, 80, 104), (34, 32, 48)), "brow": ramp((6, 6, 10), (30, 28, 40)),
    "line": ramp((6, 5, 8), (40, 32, 36)), "stripe": ramp((110, 106, 100), (252, 250, 244), (200, 196, 188)),
    "fang": ramp((120, 104, 70), (255, 250, 228), (214, 200, 160)), "scar": ramp((90, 76, 84), (206, 190, 196), (150, 132, 140)),
}

# Briar Mother: the thornsnaps' mother (hidden mini-boss in Thornsnap Hollow). Wine-purple bramble (never grass green,
# CRAWLER_RULES C1), olive leaves, pale thorns, rose-pink blossoms, magenta throats.
BRIAR_MOTHER = {
    "briar": ramp((26, 10, 20), (176, 104, 132), (86, 36, 62)), "vine": ramp((22, 12, 18), (150, 96, 112), (70, 36, 52)),
    "root": ramp((24, 16, 12), (130, 100, 78), (66, 46, 34)), "bud": ramp((22, 26, 16), (150, 160, 104), (62, 72, 40)),   # dark olive jaws, not watermelons
    "throat": ramp((110, 10, 70), (255, 190, 236), (232, 60, 160)), "petal": ramp((110, 30, 60), (255, 214, 226), (226, 104, 140)),
    "bloom": ramp((110, 30, 60), (255, 220, 230), (230, 110, 150)), "thorn": ramp((120, 108, 84), (252, 246, 226), (208, 194, 160)),
    "leaf": ramp((18, 36, 22), (128, 168, 96), (50, 90, 48)), "rib": ramp((100, 130, 80), (220, 236, 190)),
    "eye": [[255, 230, 120]],
}

# The Underkeeper: the jailer of the dungeon under Hearthgate. Bone, black iron, rotted grey-brown cloth, ghost-teal
# fire in his lantern and eyes, tarnished brass keys, a rust-red padlock.
BONE2 = ((70, 64, 50), (244, 238, 214), (176, 166, 136))
ROT = ((22, 20, 18), (146, 134, 114), (70, 64, 54))
IRON2 = ((16, 18, 22), (160, 166, 172), (64, 68, 76))
GHOST = ((20, 90, 80), (226, 255, 244), (90, 230, 200))
UNDERKEEPER = {
    "skin": ramp(*BONE2), "bone": ramp(*BONE2), "hand": ramp(*BONE2), "arm_a": ramp(*BONE2), "arm_b": ramp(*BONE2),
    "nose": ramp(*BONE2), "brow": ramp((10, 8, 6), (60, 50, 40)), "hair": ramp(*IRON2), "strand": ramp(*IRON2),
    "eye": [[150, 255, 226]], "torso": ramp(*ROT), "robe": ramp(*ROT), "hem": ramp((14, 12, 10), (96, 88, 74), (42, 38, 32)),
    "leg_a": ramp(*BONE2), "leg_b": ramp(*BONE2), "boot_a": ramp((18, 14, 12), (110, 92, 74), (52, 42, 34)),
    "boot_b": ramp((18, 14, 12), (110, 92, 74), (52, 42, 34)), "sole": [[12, 10, 8]] * 8, "cuff": ramp(*IRON2),
    "belt": ramp((20, 14, 10), (120, 90, 62), (60, 42, 28)), "buckle": ramp(*IRON2), "iron": ramp(*IRON2),
    "chain": ramp((26, 28, 32), (196, 200, 206), (96, 100, 108)), "lock": ramp((44, 18, 8), (210, 124, 70), (126, 58, 26)),
    "lantern": ramp((40, 28, 10), (226, 186, 104), (124, 88, 38)), "flame": ramp(*GHOST), "glow": ramp(*GHOST),
    "key": ramp((60, 44, 14), (240, 210, 124), (152, 118, 48)), "rib": ramp((90, 84, 66), (240, 234, 210), (180, 170, 140)),
}

# Horn Brute (Floor 2 boss, guards the Pass, HL9): dusty blue-slate hide (Tibia's water buffalo is warm dark
# grey-brown, its mammoth orange; our Floor 1 boar is charcoal, our herd bull russet), a rust mane, pale bone plates
# on the brow and shoulders cracked from hitting walls, one great ivory horn, pale gold eyes.
DUST_SLATE = ((30, 36, 52), (178, 188, 202), (92, 104, 124))
HORN_BRUTE = {
    "body": ramp(*DUST_SLATE), "tail_base": ramp(*DUST_SLATE),
    # own ramps for head and hump (DETAIL_RULES lesson 10): a darker face under the plate, dust on the hump's top
    "head": ramp((22, 26, 40), (148, 158, 176), (70, 80, 100)), "hump": ramp((36, 42, 58), (194, 202, 214), (106, 116, 136)),
    "belly": ramp((22, 26, 38), (118, 126, 140), (58, 64, 80)), "snout": ramp((28, 30, 40), (150, 150, 158), (78, 80, 92)),
    "nose": ramp((8, 8, 12), (70, 66, 72), (28, 26, 32)), "ear": ramp((20, 24, 36), (120, 128, 146), (56, 64, 82)),
    "eye": [[255, 214, 92]],
    # near legs a step lighter than the coat and far legs much darker, so the gallop shows a gap between them
    "leg_near": ramp((24, 28, 42), (150, 160, 178), (74, 84, 104)), "leg_far": ramp((8, 10, 16), (56, 60, 74), (24, 28, 38)),
    "paw_near": ramp((6, 5, 5), (64, 56, 50), (26, 22, 20)), "paw_far": ramp((4, 3, 3), (36, 32, 28), (14, 12, 11)),
    "tail_tip": ramp((54, 18, 8), (236, 150, 86), (156, 62, 26)),
    "mane": ramp((30, 10, 6), (210, 112, 58), (132, 46, 20)),          # rust: the only warm colour on the hide
    "lock": ramp((44, 16, 8), (236, 150, 86), (166, 68, 28)),          # the hanging locks, a step lighter
    "crest": ramp((130, 60, 26), (255, 214, 150), (230, 156, 88)),     # highlight strokes on the crest
    "shag": ramp((12, 5, 3), (92, 40, 22), (46, 16, 8)),               # deep shadow: the gaps between the locks
    "fold": ramp((12, 14, 22), (70, 76, 92), (34, 38, 52)),            # deep hide creases
    "plate": ramp((96, 84, 62), (252, 246, 226), (204, 192, 164)),     # pale bone
    "horn": ramp((90, 72, 46), (255, 248, 222), (214, 196, 150)),      # ivory, a little warmer than the plates
    "stump": ramp((90, 72, 46), (255, 248, 222), (214, 196, 150)),
    "ring": ramp((40, 30, 22), (120, 96, 70), (74, 58, 42)),          # dark growth rings at the horn's root
    "crack": ramp((24, 20, 18), (90, 78, 64)), "line": ramp((8, 8, 12), (44, 40, 46)),
    "scar": ramp((96, 100, 116), (226, 228, 236), (164, 170, 186)),    # old pale scars on the slate
}

# The Crowned Aurochs (Floor 2's floor boss, HL9): near-black with an ox-blood red sheen (the real aurochs bull), a cream
# spine stripe and muzzle ring, ivory lyre horns, a crown of old bone with pale tips and a dark bronze band, amber eyes.
AUROCHS_COAT = ((12, 5, 5), (156, 78, 62), (56, 22, 18))
CROWNED_AUROCHS = {
    "body": ramp(*AUROCHS_COAT), "tail_base": ramp(*AUROCHS_COAT), "ear": ramp(*AUROCHS_COAT),
    "head": ramp((14, 6, 6), (166, 88, 70), (62, 26, 21)), "hump": ramp((18, 8, 7), (176, 96, 74), (70, 30, 24)),
    "belly": ramp((6, 3, 3), (96, 48, 40), (32, 13, 11)), "snout": ramp((14, 7, 6), (140, 80, 66), (52, 24, 20)),
    "nose": ramp((5, 4, 4), (60, 50, 46), (22, 18, 16)), "eye": [[255, 188, 70]],
    "leg_near": ramp((8, 4, 4), (112, 56, 46), (38, 16, 14)), "leg_far": ramp((4, 2, 2), (58, 28, 24), (20, 9, 8)),
    "paw_near": ramp((3, 3, 3), (44, 40, 38), (14, 12, 12)), "paw_far": ramp((2, 2, 2), (26, 24, 22), (9, 8, 8)),
    "tail_tip": ramp((6, 3, 3), (90, 46, 38), (30, 13, 11)), "curl": ramp((6, 3, 3), (110, 56, 44), (34, 15, 12)),
    "muzzle": ramp((90, 78, 60), (240, 228, 202), (190, 174, 146)),     # the pale ring round the muzzle
    "stripe": ramp((100, 84, 58), (246, 232, 196), (200, 178, 136)),    # the cream spine stripe
    "horn": ramp((80, 66, 46), (252, 244, 222), (208, 192, 154)),       # ivory lyre horns
    "ring": ramp((40, 30, 22), (124, 100, 74), (76, 60, 44)),
    "crown": ramp((70, 38, 10), (252, 206, 120), (192, 128, 48)),      # honey-amber horn: apart from the ivory horns AND the dark coat
    "tip": ramp((140, 130, 110), (255, 252, 238), (232, 224, 204)),
    "band": ramp((36, 22, 10), (204, 152, 82), (122, 82, 36)),          # dark bronze
    "crack": ramp((16, 12, 10), (70, 58, 46)), "line": ramp((4, 4, 4), (40, 34, 30)),
    "scar": ramp((70, 60, 52), (196, 182, 166), (132, 120, 106)),
}

BOSSES = {"gate_hound": GATE_HOUND, "horn_brute": HORN_BRUTE, "crowned_aurochs": CROWNED_AUROCHS, "axe_lord": AXE_LORD, "axe_lord_blade": AXE_LORD_BLADE, "old_tusk": OLD_TUSK,
          "hollowfang": HOLLOWFANG, "briar_mother": BRIAR_MOTHER, "underkeeper": UNDERKEEPER,
          "vault_wraith": {
              # a spectral violet shroud (Tibia's ghost is white), a dark hood, amber eyes, bound to an iron strongbox
              "shroud": ramp((30, 16, 44), (206, 178, 240), (106, 72, 154)), "hood": ramp((16, 8, 26), (128, 98, 170), (56, 36, 86)),
              "face": ramp((6, 4, 10), (40, 28, 52)), "eye": [[255, 210, 90]],
              "claw": ramp((80, 70, 90), (238, 230, 248), (162, 152, 182)), "box": ramp((18, 16, 20), (152, 148, 158), (62, 58, 68)),
              "gold": ramp(*GOLD), "chain": ramp((60, 40, 90), (232, 214, 255), (150, 120, 210)), "coin": ramp(*GOLD),
          }}


# ---- Floor 1 ground elites (ART_REQUESTS.md Batch 7): each is its ground's monster with one big readable change.
# Moonhowl: moon-white wolf with lavender shadows, a midnight-blue saddle and tail tip, a gold crescent on the brow.
MOONFUR = ((58, 56, 86), (252, 250, 242), (176, 176, 200))
MIDNIGHT = ((12, 14, 36), (104, 118, 178), (34, 42, 88))
MOONHOWL = {
    "body": ramp(*MOONFUR), "head": ramp(*MOONFUR), "tail_base": ramp(*MOONFUR),
    "belly": ramp((70, 68, 96), (240, 238, 236), (160, 158, 182)), "snout": ramp((76, 74, 100), (255, 254, 248), (190, 190, 210)),
    "bib": ramp((86, 84, 110), (255, 255, 252), (206, 206, 222)), "nose": ramp((8, 8, 16), (60, 60, 80), (24, 24, 38)),
    "ear": ramp(*MIDNIGHT), "eye": [[150, 230, 255]],
    "leg_near": ramp((52, 50, 78), (236, 234, 240), (160, 160, 186)), "leg_far": ramp((30, 30, 52), (140, 140, 166), (78, 78, 108)),
    "paw_near": ramp((40, 40, 66), (200, 200, 220), (120, 120, 150)), "paw_far": ramp((22, 22, 40), (110, 110, 136), (60, 60, 86)),
    "tail_tip": ramp(*MIDNIGHT), "saddle": ramp(*MIDNIGHT), "brow": ramp((10, 10, 26), (60, 62, 96)),
    "line": ramp((8, 8, 20), (50, 50, 80)), "crescent": ramp((150, 110, 30), (255, 250, 200), (250, 214, 110)),
}
# Old Bristleback: a dark bark-olive boar (Tibia's boar is orange-brown, ours charcoal, Old Tusk grizzled grey) with a
# blacker face mask, a mantle of near-black quills with bone-pale tips, amber eyes.
BARK = ((20, 17, 10), (158, 142, 98), (76, 66, 40))
BRISTLEBACK = {
    "body": ramp(*BARK), "head": ramp((12, 13, 8), (112, 108, 72), (50, 50, 30)), "tail_base": ramp(*BARK),
    "belly": ramp((18, 18, 12), (120, 114, 84), (60, 58, 38)), "snout": ramp((26, 24, 18), (150, 140, 112), (82, 76, 58)),
    "nose": ramp((92, 66, 60), (232, 200, 186), (178, 140, 126)), "ear": ramp((10, 11, 7), (96, 92, 60), (44, 44, 26)),
    "eye": [[255, 190, 40]],
    "leg_near": ramp((14, 15, 9), (118, 114, 76), (56, 56, 34)), "leg_far": ramp((8, 9, 6), (62, 60, 40), (30, 30, 20)),
    "paw_near": ramp((8, 7, 6), (56, 50, 42), (26, 22, 18)), "paw_far": ramp((5, 5, 4), (30, 28, 24), (14, 13, 11)),
    "tail_tip": ramp((10, 9, 8), (84, 76, 62), (38, 34, 28)),
    "quill": ramp((8, 7, 6), (92, 82, 66), (36, 32, 26)), "quilltip": ramp((120, 104, 76), (255, 248, 222), (214, 198, 160)),
    "tusk": ramp((120, 108, 84), (254, 252, 240), (220, 210, 180)), "brow": ramp((6, 5, 4), (30, 26, 18)),
}
# Mossback Snapper: peat-brown shell under bright moss cushions, olive-brown skin, orange toadstools, a red eye.
MOSS = ((22, 30, 8), (226, 232, 110), (112, 136, 30))
MOSSBACK = {
    "shell": ramp((20, 14, 10), (130, 100, 70), (62, 44, 30)), "rim": ramp((40, 32, 20), (170, 150, 108), (100, 84, 56)),
    "seam": ramp((8, 6, 4), (40, 30, 20)), "knob": ramp((110, 100, 76), (246, 238, 214), (196, 184, 150)),
    "reed": ramp((40, 56, 20), (190, 210, 120), (110, 140, 60)),
    "head": ramp((22, 22, 12), (150, 140, 92), (72, 68, 40)), "leg": ramp((22, 22, 12), (150, 140, 92), (72, 68, 40)),
    "beak": ramp((90, 78, 56), (240, 228, 196), (180, 164, 124)), "claw": ramp((90, 78, 56), (240, 228, 196), (180, 164, 124)),
    "eye": [[255, 70, 40]],
    "moss": ramp(*MOSS), "drape": ramp((14, 30, 10), (150, 186, 80), (60, 100, 30)),
    "stem": ramp((120, 108, 86), (250, 242, 224), (206, 194, 168)), "cap": ramp((100, 30, 6), (255, 180, 90), (230, 100, 30)),
    "spot": ramp((200, 190, 170), (255, 252, 240)),
}
# Blackthorn: ink-black vine and leaves with a violet sheen, dark wine jaws, a poison-green throat and lips, a crown
# of black thorns, bone teeth.
INK = ((8, 6, 12), (110, 92, 130), (40, 30, 54))
BLACKTHORN = {
    "vine": ramp(*INK), "leaf": ramp((8, 6, 12), (96, 84, 120), (34, 28, 48)), "rib": ramp((40, 90, 30), (170, 240, 110), (90, 170, 50)),
    "jaw": ramp((22, 4, 12), (150, 50, 86), (70, 14, 36)), "mouth": ramp((30, 110, 10), (236, 255, 150), (130, 230, 40)),
    "lip": ramp((40, 110, 20), (200, 255, 130), (110, 200, 50)), "thorn": ramp((110, 100, 90), (250, 244, 230), (200, 190, 170)),
    "crown": ramp((10, 2, 6), (200, 70, 96), (60, 14, 30)), "barb": ramp((4, 3, 6), (110, 92, 130), (28, 22, 38)),
}
# Prism Shardling: six shards in six hues with pale edges, a white-hot core, a soft pearl glow, white chips.
PRISM_SHARDLING = {
    "core": ramp((200, 190, 170), (255, 255, 255), (255, 250, 236)), "glow": ramp((50, 60, 120), (220, 236, 255), (130, 156, 220)),
    "chip": ramp((150, 150, 170), (255, 255, 255), (226, 230, 240)),
    "red": ramp((70, 6, 16), (255, 170, 160), (220, 40, 50)), "amber": ramp((90, 34, 4), (255, 214, 150), (244, 120, 20)),
    "gold": ramp((96, 76, 6), (255, 250, 170), (240, 210, 40)), "green": ramp((6, 60, 24), (170, 255, 170), (40, 190, 80)),
    "blue": ramp((8, 30, 96), (170, 214, 255), (40, 110, 230)), "violet": ramp((44, 10, 80), (230, 180, 255), (140, 60, 220)),
}
# Granite Warden: warm pink-grey speckled granite, gold trim, ochre lichen, amber eyes, a cracked granite tower shield.
GRANITE = ((40, 32, 34), (236, 214, 204), (140, 120, 118))
GRANITE_DARK = ((28, 22, 24), (176, 156, 150), (96, 82, 82))
GRANITE_WARDEN = {
    **{k: ramp(*GRANITE) for k in ("skin", "hand", "nose", "brow", "hair", "torso", "arm_a", "arm_b", "leg_a", "leg_b",
                                    "boot_a", "boot_b", "helm", "block", "spear")},
    "strand": [[70, 58, 60]] * 8, "sole": [[14, 10, 10]] * 8, "eye": [[255, 196, 70]] * 8, "visor": [[18, 12, 10]] * 8,
    "cuff": ramp(*GRANITE_DARK), "belt": ramp(*GOLD), "buckle": ramp(*GOLD), "crest": ramp(*GOLD), "band": ramp(*GOLD),
    "moss": ramp((70, 46, 10), (236, 190, 90), (170, 120, 40)), "crack": [[22, 16, 16]] * 8,
    "tip": ramp((60, 60, 66), (246, 242, 232), (160, 156, 150)),
    "shield": ramp(*GRANITE_DARK), "rim": ramp(*GOLD),
}
# Old Bristleback (Jay, 2026-11-26: the charcoal ember-crested boar becomes the elite, "just a little more"): the
# approved boar's colours with a hotter crest, yellow-hot coal tips and a brighter eye.
OLD_BRISTLEBACK = {**{k: v for k, v in json.loads((Path(__file__).resolve().parent / "palette.json").read_text(
                        encoding="utf-8"))["ramps"]["boar"].items()},
                   "crest": ramp((70, 10, 6), (255, 150, 60), (214, 56, 16)),
                   "ember": ramp((170, 60, 10), (255, 252, 200), (255, 190, 60)),
                   "eye": [[255, 80, 30]]}
ELITES = {"old_bristleback": OLD_BRISTLEBACK, "granite_warden": GRANITE_WARDEN, "moonhowl": MOONHOWL, "bristleback": BRISTLEBACK, "mossback": MOSSBACK, "blackthorn": BLACKTHORN,
          "prism_shardling": PRISM_SHARDLING}


# AD4 rare roamers (adventure design 4.4). Goldback Toad: bottle-green nearly black (Tibia's toad is orange-gold, our
# pond toad emerald-teal), raised gold coin plates and a gold crown with a ruby; ruby eyes; cream belly.
BOTTLE = ((6, 18, 12), (96, 128, 84), (30, 58, 38))
BOTTLE_DARK = ((4, 12, 8), (64, 92, 60), (20, 40, 26))
COIN = ((84, 52, 8), (248, 222, 130), (200, 148, 40))     # the gold back: old, warm gold
CROWN = ((120, 80, 6), (255, 252, 190), (252, 206, 60))   # the crown: bright new gold, the one pale accent
GOLDBACK_TOAD = {
    "body": ramp(*BOTTLE), "head": ramp(*BOTTLE), "leg": ramp(*BOTTLE_DARK),
    "belly": ramp((96, 84, 50), (246, 236, 196), (196, 180, 130)), "blotch": ramp((2, 8, 6), (22, 44, 30), (10, 22, 16)),
    "wart": ramp((24, 50, 30), (150, 176, 110), (70, 104, 64)), "stripe": ramp(*BOTTLE_DARK), "coin": ramp(*COIN),
    "crown": ramp(*CROWN),
    "ruby": [[255, 60, 70]] * 8, "eye": ramp((110, 10, 14), (255, 140, 120), (220, 40, 40)), "pupil": [[6, 5, 5]] * 8,
    "foot": ramp((80, 70, 40), (210, 196, 140), (150, 136, 90)), "line": [[3, 8, 5]] * 8,
}
# Pale Stag: moon-pale ash-white with cool blue-grey shadows (Tibia's deer is red-brown), a charcoal face mask, ruff
# and lower legs, pale bone antlers with frost-blue tips, pale-blue eyes.
MOON = ((52, 60, 78), (232, 234, 236), (158, 164, 176))      # ash, not snow: the antlers are the pale part
CHAR = ((22, 22, 28), (120, 118, 124), (58, 56, 64))
PALE_STAG = {
    "body": ramp(*MOON), "head": ramp(*MOON), "belly": ramp((96, 102, 118), (246, 246, 244), (204, 206, 210)),
    "ear": ramp(*MOON), "snout": ramp(*CHAR), "nose": [[14, 14, 18]] * 8, "eye": [[150, 220, 255]] * 8,
    "leg_near": ramp((36, 38, 48), (190, 192, 200), (110, 112, 124)), "leg_far": ramp((26, 28, 36), (140, 142, 150), (80, 82, 92)),
    "paw_near": [[16, 16, 20]] * 8, "paw_far": [[12, 12, 16]] * 8, "tail_base": ramp(*MOON),
    "tail_tip": ramp((150, 156, 166), (255, 255, 255)), "ruff": ramp(*CHAR), "mask": ramp(*CHAR),
    "antler": ramp((90, 78, 60), (255, 250, 232), (214, 200, 170)), "tine": ramp((40, 90, 140), (220, 246, 255), (120, 190, 240)),
    "ring": [[236, 240, 246]] * 8,
}
# The Paymaster: the approved bandit's palette with a bottle-green coat-cape, mustard waistcoat, black felt hat with a
# gold band, a dark oak strongbox with brass bands, gold coins.
_BANDIT = json.loads((Path(__file__).resolve().parent / "palette.json").read_text(encoding="utf-8"))["ramps"]["bandit"]
PAYMASTER = {**_BANDIT,
    "cape": ramp((10, 30, 20), (120, 170, 120), (36, 80, 52)), "torso": ramp((60, 44, 8), (236, 206, 110), (170, 132, 40)),
    "lace": ramp((10, 30, 20), (90, 130, 90)), "hood": ramp((8, 8, 10), (90, 88, 92), (30, 30, 34)),
    "rim": ramp((110, 72, 6), (255, 240, 160), (230, 180, 50)), "box": ramp((24, 14, 8), (150, 104, 62), (74, 48, 26)),
    "band": ramp((96, 64, 14), (252, 226, 140), (196, 150, 50)), "coin": ramp((130, 90, 10), (255, 252, 200), (250, 210, 70)),
    "hair": ramp((40, 30, 24), (160, 140, 124), (90, 76, 64)),
}
ROAMERS = {"goldback_toad": GOLDBACK_TOAD, "pale_stag": PALE_STAG, "paymaster": PAYMASTER}



# ---- Floor 2's mounts (docs/superpowers/specs/2026-12-07-floor2-mounts-design.md section 8)
# The Fell Pony: a dun hill pony with "primitive" markings in three coats, one per herd. Tibia's horses are bay, brown
# or dappled grey with flaxen manes; ours keep dark points, a dark upright brush mane, a dorsal stripe and a mealy
# muzzle on every coat.
def _pony(coat, belly, points, mane, stripe):
    lift = lambda tr, k: tuple(tuple(min(255, int(c * k)) for c in a) for a in tr)
    return {"body": ramp(*coat), "neck": ramp(*coat), "head": ramp(*coat), "ear": ramp(*coat), "jaw": ramp(*lift(coat, 0.92)),
            "muscle": ramp(*lift(coat, 1.06)),                       # shoulder and haunch: a touch lighter, so they read
            "belly": ramp(*lift(coat, 0.82)),                        # the barrel's underside in shadow
            "snout": ramp(*coat), "muzzle": ramp(*lift(coat, 1.16)),    # the mealy muzzle: a lighter tan of the coat itself
            "nose": ramp((6, 5, 5), (70, 60, 56), (26, 22, 20)), "eye": ramp((4, 3, 3), (60, 44, 34), (20, 14, 10)),
            "glint": [[250, 248, 240]] * 8,
            # the upper leg is the coat a little darker, blending into the dark stocking; hooves darker still
            "leg_near": ramp(*lift(coat, 0.86)), "leg_far": ramp(*lift(coat, 0.56)),
            "sock_near": ramp(*points), "sock_far": ramp(*lift(points, 0.6)),
            "paw_near": ramp((3, 3, 3), (52, 46, 42), (18, 16, 15)), "paw_far": ramp((2, 2, 2), (30, 27, 25), (10, 9, 8)),
            "tail_base": ramp(*mane), "tail_tip": ramp(*mane), "mane": ramp(*mane), "stripe": ramp(*stripe),
            "rim": ramp(*stripe), "line": ramp((6, 5, 5), (60, 50, 44)), "bar": ramp(*lift(points, 1.35)),
            "mane_hi": ramp(*lift(mane, 2.1)),                         # the light edge of the hair strands
            "sock_mid": ramp(*lift(points, 1.15)),                    # the stocking, a step lighter where it meets the coat
            # the herder's tack: a deep green blanket with a cream border, a dark leather girth, a red-brown rope halter
            "pad": ramp((6, 26, 16), (78, 168, 104), (22, 86, 50)), "pad_rim": ramp((90, 76, 46), (250, 236, 196), (204, 182, 130)),
            "strap": ramp((14, 9, 6), (120, 84, 54), (54, 36, 22)), "rope": ramp((30, 10, 6), (196, 104, 64), (118, 44, 24))}


MOUNTS = {
    "fell_pony": _pony(((34, 24, 12), (232, 200, 140), (156, 120, 68)),             # dun: sand with black points
                       ((70, 60, 44), (252, 242, 214), (210, 194, 160)),
                       ((12, 10, 9), (110, 98, 86), (44, 38, 32)),
                       ((8, 7, 6), (80, 70, 58), (32, 27, 23)),
                       ((18, 12, 8), (92, 72, 48), (50, 38, 26))),
    "fell_pony_grulla": _pony(((18, 22, 34), (178, 190, 210), (96, 108, 132)),     # grulla: blue mouse-slate, black points
                              ((54, 60, 74), (232, 236, 244), (166, 174, 190)),
                              ((10, 10, 11), (96, 92, 90), (38, 36, 36)),
                              ((6, 6, 7), (72, 70, 72), (28, 27, 28)),
                              ((12, 12, 14), (66, 64, 64), (36, 34, 34))),
    "fell_pony_red": _pony(((38, 14, 8), (236, 170, 112), (164, 88, 48)),         # red dun: copper, liver points
                           ((76, 50, 36), (252, 232, 200), (216, 176, 136)),
                           ((24, 10, 6), (128, 66, 40), (66, 30, 16)),
                           ((20, 8, 5), (104, 50, 28), (60, 24, 12)),
                           ((28, 11, 6), (106, 52, 30), (68, 28, 15))),
}

def main():
    path = Path(__file__).resolve().parent / "palette.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    data["ramps"].update(BOSSES)
    data["ramps"].update(ELITES)
    data["ramps"].update(ROAMERS)
    data["ramps"].update(MOUNTS)
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    print("wrote", ", ".join(list(BOSSES) + list(ELITES) + list(ROAMERS) + list(MOUNTS)), "into", path.name)


if __name__ == "__main__":
    main()
