"""The five human monsters (PL4 / HL9) built on the NPC kit: one standing figure each, south and east.
Round 1 on the kit (2026-12-23): after three rounds of hand-drawn figures still read as bodies lying down."""

M = {}
M["teodric"] = dict(name="Patrolman Teodric", job="the survivor: bandaged head, arm in a sling, crutch", tibia=134, variants={
    "A": dict(shape="crutch", note="the survivor: a bandage wound round his head, the left arm in a sling across his chest, "
              "a crutch under the right arm", build="man", dress=["tabard"], hands={"l": "fold", "r": "staff"},
              props=["crutch", "sling"], head=dict(pieces=["short", "bandage"], hair="brown", hat="linen"),
              colours=dict(torso="oat", arms="red", legs="cocoa", boots="dark_leather", tabard="red", emblem="mustard",
                           wood="wood", linen="cream"))})
M["ironpurse"] = dict(name="Ironpurse", job="hooded and masked, a banded chest on his back, a coin sack on a chain", tibia=129, variants={
    "A": dict(shape="pack", note="the thief: hood up, a small iron-banded chest strapped on his back, a coin sack swinging "
              "on a short chain from his hand", build="slim", dress=["coat"], hands={"r": "low", "l": "hip"},
              props=["chest_back", "coin_chain"], head=dict(pieces=["mask", "hood"], hair="black", hat="wine"),
              colours=dict(torso="forest", arms="forest", legs="charcoal", boots="dark_leather", coat="forest",
                           wood="wood", iron="iron", sack="sack"))})
M["iron_shade"] = dict(name="Iron Shade", job="empty black plate, the helm floating over the collar, violet fire in the gap", tibia=129, variants={
    "A": dict(shape="reach", note="the empty armour: black plate with nobody inside, the helm hanging a hand's width over "
              "the collar with a thin violet fire between, lightning forking from one gauntlet held out",
              build="man", dress=[], nohead=True, float_helm=True, hands={"r": "reach"},
              props=["great_helm", "soulfire", "lightning", "pauldrons"],
              colours=dict(torso="black_plate", arms="black_plate", legs="black_plate", boots="black_plate",
                           hand="black_plate", cuff="violet", belt="violet", buckle="iron", helm="black_plate",
                           visor="glow_violet", soulfire="glow_violet", spark="glow_spark", plate2="iron"))})
M["slinger"] = dict(name="Hornguard Slinger", job="the herd's skirmisher: horned leather cap, red tunic, javelins", tibia=129, variants={
    "A": dict(shape="javelins", note="the javelin-man: a leather cap with two small horns, red tunic, a bone sash, a bronze "
              "buckler held forward, three javelins on his back with the points above his head, one held level at the shoulder to throw",
              build="slim", dress=[], hands={"l": "chest", "r": "throw"},
              props=["bone_sash", "buckler_arm", "javelins_back", "javelin_hand", "cap_horns"], front=["cap_horns"],
              head=dict(pieces=["kerchief"], hair="brown", hat="brown"),
              colours=dict(torso="red", arms="red", legs="brown", boots="dark_leather", bone="bone", brass="bronze",
                           iron="iron", wood="wood", steel="steel"))})
M["hornguard"] = dict(name="Hornguard", job="bronze great helm with wide bone horns, ox-red tabard, the horned tower shield, flanged mace", tibia=131, variants={
    "A": dict(shape="shield", note="Jay's C, rebuilt standing: a bronze great helm whose bone horns curve up and out no wider than "
              "the shoulders, an ox-red tabard over bronze, a tall narrow tower shield with two short horns beside him on his left, "
              "a flanged mace upright", build="man", dress=["tabard"], nohead=True,
              hands={"l": "low", "r": "staff"}, props=["horned_helm", "tower_shield", "mace"],
              colours=dict(torso="iron", arms="iron", legs="leather", boots="dark_leather", hand="leather", tabard="ox_red",
                           emblem="bone", helm="bronze", visor="black_plate", bone="bone", shield="iron", brass="bronze",
                           plate2="bronze", wood="wood", iron="charcoal", belt="bronze", buckle="bronze"))})
