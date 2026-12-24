"""AI2i2's humanoid once-a-season monster (docs/design/once-a-season-monsters.md): the Unrelieved Watchman, a ghost
guard still on his last watch on the Fallen Bastion's walls, his lantern long out, a halberd he lowers when a second
climber comes near. Of the six only he stands on two legs (the others are a hedgehog, a badger, a heron, a fox and a
stone golem). Three rough looks from the kit, in a ghost's pale cold tones, each beside the closest Tibia look; he
must not read as the Iron Shade (black plate, violet fire) or the Watchguard.
The lead's pick (2026-12-24): A."""
M = {}
GHOST = dict(torso="ghost", arms="ghost", legs="ghost_dim", boots="ghost_dim", hand="ghost", cuff="ghost_dim",
             belt="ghost_dim", buckle="ghost_dim", helm="ghost", wood="ghost_dim", steel="ghost", iron="ghost_dim")
GREEN = {k: {"ghost": "ghost_green", "ghost_dim": "ghost_green_dim"}.get(v, v) for k, v in GHOST.items()}
M["watchman"] = dict(name="The Unrelieved Watchman", job="a ghost guard on his last watch, his lantern long out, a halberd",
                     tibia=131, variants={
    "A": dict(shape="lantern", note="the last watch: a closed helm with a cold light in the visor, a long pale cloak, the "
              "halberd upright, the dead lantern held out", build="man", dress=["mantle"], nohead=True,
              hands={"r": "staff", "l": "reach"}, props=["great_helm", "halberd", "dead_lantern"],
              colours=dict(GHOST, mantle="ghost_dim", visor="glow_spark", pane="charcoal")),
    "B": dict(shape="horn", note="the watch's colours: a faded tabard over pale mail, wide pauldrons, the halberd upright, his "
              "horn at the hip (the drop)", build="stout", dress=["tabard"], nohead=True,
              hands={"r": "staff", "l": "hip"}, props=["great_helm", "halberd", "pauldrons", "horn_curved"],
              colours=dict(GHOST, tabard="ghost_wine", emblem="ghost", visor="glow_spark", plate2="ghost", horn="ghost",
                           brass="ghost_dim", leather2="ghost_dim")),
    "C": dict(shape="empty", note="nobody left inside: the helm floats over the collar on a cold fire, a watch-coat to the "
              "shin, thinner than a living man, all in a drowned green-white, the halberd and the dead lantern", build="slim", dress=["longcoat"],
              nohead=True, float_helm=True,
              hands={"r": "staff", "l": "reach"}, props=["great_helm", "soulfire", "halberd", "dead_lantern"],
              colours=dict(GREEN, coat="ghost_green_dim", visor="glow_spark", soulfire="glow_spark", pane="charcoal")),
})
