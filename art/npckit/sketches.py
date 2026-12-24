"""PL5 rough sketches, round 2: the ten Tibia-look NPCs a new player meets first, three directions each (A, B, C).
Round 2 (lead, 2026-12-23): each option has its own OUTLINE (apron, pack, long coat, robe bell, tool in hand, load
carried in front) and its own standing pose (hands on hips, arms folded, carrying); legs and boots have their own
colours per job. `shape` names the outline family; the lineup check (art/workbench/lineup.py) tests the rest."""

S = {}

S["ketta"] = dict(name="Warden Ketta", job="keeps the Proving under the Arrival Yard", variants={
    "A": dict(shape="tool", note="drill-mistress: quilted gambeson, a quarterstaff upright, free hand on the hip",
              build="stout", dress=["quilt"], hair="cropped", hands={"r": "staff", "l": "hip"}, props=["staff"],
              colours=dict(hair="h_red", torso="mustard", arms="mustard", legs="slate", boots="dark_leather",
                           quilt="rust", wood="wood")),
    "B": dict(shape="longcoat", note="instructor: long coat to the shin, arms folded, kerchief",
              build="stout", dress=["longcoat"], hair="cropped", hat="kerchief", hands={"l": "fold", "r": "fold"},
              colours=dict(hair="h_red", torso="linen", arms="teal", legs="grey", boots="charcoal", coat="teal",
                           hat="red")),
    "C": dict(shape="armour", note="gate officer: tabard, open kettle helm, spear upright, buckler on the back",
              build="woman", dress=["tabard"], hair="braid", hat="kettle", hands={"r": "staff", "l": "hip"},
              props=["spear", "buckler_back"],
              colours=dict(hair="h_red", torso="slate", arms="slate", legs="rust", boots="leather", tabard="grey",
                           emblem="mustard", helm="iron", wood="wood", steel="steel", iron="iron")),
})

S["hesta"] = dict(name="Armorer Hesta", job="sells armour in the market row", variants={
    "A": dict(shape="apron", note="smith: long leather apron, a big hammer held upright, hand on the hip",
              build="stout", dress=["apron"], hair="bun", hands={"r": "staff", "l": "hip"}, props=["hammer_big"],
              colours=dict(hair="h_chestnut", torso="grey", arms="grey", legs="slate", boots="dark_leather",
                           apron="tan_leather", wood="wood", iron="iron")),
    "B": dict(shape="armour", note="wears her goods: mail shirt, kettle helm, arms folded",
              build="stout", dress=[], hair="bun", hat="kettle", hands={"l": "fold", "r": "fold"},
              colours=dict(hair="h_chestnut", torso="steel", arms="steel", legs="wine", boots="iron", helm="steel")),
    "C": dict(shape="carry", note="the sale: a big round shield held out in front, wider than she is, kerchief",
              build="woman", dress=["mantle"], hair="braid", hat="kerchief", hands={"l": "carry", "r": "carry"},
              props=["shield_front"],
              colours=dict(hair="h_chestnut", torso="rust", arms="rust", legs="charcoal", boots="leather",
                           mantle="oat", hat="olive", wood="pale_wood", iron="iron")),
})

S["tamsin"] = dict(name="Fletcher Tamsin", job="makes and sells arrows", variants={
    "A": dict(shape="pack", note="arrow-maker: a sheaf of arrows on her back, a bow stave held upright",
              build="slim", dress=["vest"], hair="braid", hands={"l": "staff"}, props=["bow_stave", "arrows_back"],
              colours=dict(hair="h_blond", torso="olive", arms="linen", legs="moss", boots="leather", vest="leather",
                           wood="pale_wood", feather="feather")),
    "B": dict(shape="apron", note="at her bench: apron, a cap with a swept-back red plume, a bundle of arrows held up",
              build="slim", dress=["apron"], hair="short", hat="feathercap", hands={"l": "chest", "r": "hip"},
              props=["arrows_hand"],
              colours=dict(hair="h_blond", torso="sky", arms="sky", legs="slate", boots="brown", apron="leather",
                           hat="moss", wood="pale_wood", feather="red")),
    "C": dict(shape="robe", note="woodswoman: long skirt in a bell, hood, arms folded",
              build="woman", dress=["skirt"], hair="long", hat="hood", hands={"l": "fold", "r": "fold"},
              colours=dict(hair="h_blond", torso="moss", arms="moss", skirt="brown", hem="leather", hood="olive")),
})

S["roan"] = dict(name="Innkeeper Roan", job="runs the inn: food, a bed, gossip", variants={
    "A": dict(shape="apron", note="host: red waistcoat over a white shirt, apron, towel on the shoulder, a big tankard raised",
              build="stout", dress=["vest", "apron"], hair="short", extras=["moustache"], hands={"r": "raise", "l": "hip"},
              props=["mug", "towel"],
              colours=dict(hair="h_brown", torso="linen", arms="linen", legs="charcoal", boots="leather", vest="red",
                           apron="rust", wood="wood", iron="iron", linen="cream")),
    "B": dict(shape="pack", note="cellarman: a keg on his shoulder, flat cap, beard",
              build="stout", dress=[], hair="short", hat="flatcap", extras=["beard"], hands={"l": "shoulder"},
              props=["keg"],
              colours=dict(hair="h_black", torso="oat", arms="oat", legs="olive", boots="dark_leather", hat="charcoal",
                           wood="wood", iron="iron")),
    "C": dict(shape="longcoat", note="landlord: long coat, both hands on the hips, beard",
              build="stout", dress=["longcoat"], hair="short", extras=["beard"], hands={"l": "hip", "r": "hip"},
              colours=dict(hair="h_grey", torso="wine", arms="brown", legs="mustard", boots="dark_leather", coat="brown")),
})

S["osric"] = dict(name="Trader Osric", job="buys the creature loot nobody else takes", variants={
    "A": dict(shape="pack", note="rag-and-bone man: a lumpy sack over the shoulder, short coat, walking stick",
              build="old", dress=["coat"], hair="short", hat="flatcap", extras=["beard"], hands={"l": "shoulder", "r": "low"},
              props=["sack", "cane"],
              colours=dict(hair="h_grey", torso="olive", arms="olive", legs="slate", boots="dark_leather", coat="cocoa",
                           hat="brown", sack="sack", wood="wood")),
    "B": dict(shape="tool", note="haggler: a pack on his back, pouches round the belt, a balance held high to weigh what you bring",
              build="man", dress=["vest"], hair="short", hat="kerchief", hands={"r": "raise", "l": "hip"},
              props=["scales", "pouches", "pack"],
              colours=dict(hair="h_black", torso="teal", arms="teal", legs="plum", boots="leather", vest="dark_leather",
                           hat="mustard", brass="brass", leather2="leather", sack="sack", linen="linen")),
    "C": dict(shape="apron", note="junk dealer at his stall: patched apron hung with pouches, arms folded, kerchief",
              build="old", dress=["apron"], hair="short", hat="kerchief", extras=["beard"], hands={"l": "fold", "r": "fold"},
              props=["pouches"],
              colours=dict(hair="h_white", torso="mustard", arms="mustard", legs="grey", boots="dark_leather",
                           apron="cocoa", hat="wine", leather2="leather")),
})

S["rhen"] = dict(name="Taskmaster Rhen", job="keeps the Hearth's task board and pays hunters", variants={
    "A": dict(shape="longcoat", note="clerk of the hunt: long coat, a ledger held to the chest, a satchel pack of tallies on the back",
              build="man", dress=["longcoat"], hair="short", hat="flatcap", hands={"l": "chest", "r": "chest"},
              props=["ledger", "pack"],
              colours=dict(hair="h_brown", torso="ink", arms="slate", legs="charcoal", boots="leather", coat="slate",
                           hat="slate", book="wine", paper="paper", sack="leather", linen="oat")),
    "B": dict(shape="tool", note="old hunter: a curved ox horn hung at his hip on its strap, bell down, a hunting bow held upright in the other hand",
              build="man", dress=["mantle"], hair="short", extras=["beard"], hands={"r": "low", "l": "staff"},
              props=["horn_curved", "bow_stave"], 
              colours=dict(hair="h_grey", torso="brown", arms="brown", legs="olive", boots="dark_leather", mantle="moss",
                           wood="wood", steel="steel", horn="bone", brass="gold", sack="leather", linen="oat", leather2="dark_leather")),
    "C": dict(shape="carry", note="the board itself: a notice board with pinned tasks held up over his head, red sash",
              build="man", dress=["sash"], hair="short", hands={"l": "carry", "r": "carry"}, props=["board_front"],
              colours=dict(hair="h_chestnut", torso="oat", arms="oat", legs="wine", boots="charcoal", sash="red",
                           wood="wood", paper="paper")),
})

S["halsey"] = dict(name="Crier Halsey", job="the town crier", variants={
    "A": dict(shape="tool", note="the bell: a big brass handbell raised high, red coat, hand on the hip",
              build="man", dress=["coat"], hair="short", hat="flatcap", hands={"r": "raise", "l": "hip"}, props=["bell"],
              colours=dict(hair="h_brown", torso="red", arms="red", legs="oat", boots="dark_leather", coat="red",
                           hat="charcoal", brass="brass")),
    "B": dict(shape="tool", note="the town's colours: a tall banner pole, tabard, cap with a swept-back plume",
              build="man", dress=["tabard"], hair="short", hat="feathercap", hands={"r": "staff"}, props=["banner"],
              colours=dict(hair="h_blond", torso="ink", arms="ink", legs="cream", boots="dark_leather", tabard="wine",
                           emblem="gold", hat="wine", feather="gold", wood="wood", flag="red")),
    "C": dict(shape="longcoat", note="the proclamation: long coat, a scroll held open in both hands",
              build="man", dress=["longcoat"], hair="short", extras=["moustache"], hands={"l": "chest", "r": "chest"},
              props=["scroll_open"],
              colours=dict(hair="h_black", torso="linen", arms="wine", legs="slate", boots="leather", coat="wine",
                           paper="paper", wood="wood")),
})

S["gimble"] = dict(name="Porter Gimble", job="carries climbers' crates to the lockers", variants={
    "A": dict(shape="pack", note="a crate on his back held by its straps, kerchief",
              build="stout", dress=["vest"], hair="short", hat="kerchief", hands={"l": "shoulder", "r": "shoulder"},
              props=["crate_back"],
              colours=dict(hair="h_brown", torso="oat", arms="oat", legs="olive", boots="dark_leather", vest="leather",
                           hat="teal", wood="wood")),
    "B": dict(shape="carry", note="a crate carried in front in both arms, short and broad",
              build="stout", dress=["apron"], hair="cropped", hands={"l": "carry", "r": "carry"}, props=["crate_front"],
              colours=dict(hair="h_red", torso="linen", arms="linen", legs="slate", boots="leather", apron="sack",
                           wood="pale_wood")),
    "C": dict(shape="yoke", note="a shoulder yoke with a bundle hanging at each end",
              build="man", dress=[], hair="short", hat="flatcap", hands={"l": "shoulder", "r": "shoulder"}, props=["yoke"],
              colours=dict(hair="h_black", torso="rust", arms="rust", legs="moss", boots="dark_leather", hat="brown",
                           sack="sack", wood="wood")),
})

S["nell"] = dict(name="Broker Nell", job="the market broker (buy and sell offers)", variants={
    "A": dict(shape="robe", note="the scales: long skirt in a bell, a brass balance held at her side",
              build="woman", dress=["skirt", "sash"], hair="bun", hands={"r": "low", "l": "hip"}, props=["scales"],
              colours=dict(hair="h_black", torso="teal", arms="teal", skirt="ink", hem="gold", sash="gold", brass="brass")),
    "B": dict(shape="pack", note="the strongbox: an iron-bound coin chest carried on her shoulder, shoulder cape",
              build="woman", dress=["mantle"], hair="bun", hands={"l": "shoulder", "r": "hip"}, props=["chest_shoulder"],
              colours=dict(hair="h_chestnut", torso="plum", arms="plum", legs="charcoal", boots="dark_leather",
                           mantle="cream", wood="dark_leather", iron="brass")),
    "C": dict(shape="hips", note="the dealer: trousers and waistcoat, pouches round the belt, both hands on the hips",
              build="woman", dress=["vest"], hair="braid", hands={"l": "hip", "r": "hip"}, props=["pouches"],
              colours=dict(hair="h_blond", torso="cream", arms="cream", legs="sky", boots="leather", vest="wine",
                           leather2="dark_leather")),
})

S["maren"] = dict(name="Archivist Maren", job="tells the story of the First Climb at the Monument", variants={
    "A": dict(shape="robe", note="the reader: archive-grey robe in a bell, shoulder cape, a big open book held out",
              build="woman", dress=["skirt", "mantle"], hair="bun", hands={"l": "chest", "r": "chest"}, props=["book_open"],
              colours=dict(hair="h_grey", torso="grey", arms="grey", skirt="grey", hem="ink", mantle="ink",
                           book="ink", paper="paper")),
    "B": dict(shape="carry", note="the stacks: a pile of books carried in front, rising over her shoulders, waistcoat",
              build="woman", dress=["vest"], hair="long", hands={"l": "carry", "r": "carry"}, props=["book_stack"],
              colours=dict(hair="h_white", torso="cream", arms="cream", legs="teal", boots="dark_leather", vest="slate",
                           book="wine", paper="paper")),
    "C": dict(shape="tool", note="keeper of the dark stacks: hooded robe, a tall lamp-pole lit at the top",
              build="old", dress=["skirt"], hair="short", hat="hood", hands={"r": "staff"}, props=["pole_lamp"],
              colours=dict(hair="h_grey", torso="ink", arms="ink", skirt="ink", hem="grey", hood="grey",
                           wood="wood", iron="iron", glow="glow")),
})

# heads from the library (art/heads/library.py): pieces drawn in order over the approved head
HEADS = {'ketta': {'A': (['woman', 'cropped'], {'hair': 'red'}), 'B': (['woman', 'cropped', 'kerchief'], {'hair': 'red', 'hat': 'red'}), 'C': (['woman', 'braid', 'kettle_helm'], {'hair': 'red', 'hat': 'steel', 'feather': 'red'})}, 'hesta': {'A': (['woman', 'bun'], {'hair': 'brown', 'skin': 'tan'}), 'B': (['woman', 'kettle_helm', 'low_bun'], {'hair': 'brown', 'skin': 'tan', 'hat': 'steel'}), 'C': (['woman', 'kerchief', 'low_bun'], {'hair': 'brown', 'skin': 'tan', 'hat': 'olive'})}, 'tamsin': {'A': (['woman', 'braid'], {'hair': 'fair', 'feather': 'green'}), 'B': (['woman', 'feathered_cap'], {'hair': 'fair', 'hat': 'green', 'feather': 'red'}), 'C': (['woman', 'long', 'hood'], {'hair': 'fair', 'hat': 'olive'})}, 'roan': {'A': (['short', 'moustache'], {'hair': 'brown'}), 'B': (['flat_cap', 'beard'], {'hair': 'black', 'hat': 'charcoal'}), 'C': (['elder', 'short', 'beard'], {'hair': 'grey'})}, 'osric': {'A': (['elder', 'thin', 'flat_cap', 'beard'], {'hair': 'grey', 'skin': 'tan', 'hat': 'brown'}), 'B': (['kerchief'], {'hair': 'black', 'skin': 'tan', 'hat': 'mustard'}), 'C': (['elder', 'kerchief', 'beard'], {'hair': 'white', 'skin': 'tan', 'hat': 'wine'})}, 'rhen': {'A': (['flat_cap'], {'hair': 'black', 'skin': 'dark', 'hat': 'archive'}), 'B': (['elder', 'thin', 'beard'], {'hair': 'grey', 'skin': 'dark'}), 'C': (['cropped'], {'hair': 'black', 'skin': 'dark'})}, 'halsey': {'A': (['flat_cap'], {'hair': 'brown', 'hat': 'charcoal'}), 'B': (['feathered_cap'], {'hair': 'fair', 'hat': 'wine', 'feather': 'white'}), 'C': (['short', 'moustache'], {'hair': 'black'})}, 'gimble': {'A': (['short', 'kerchief'], {'hair': 'brown', 'hat': 'teal'}), 'B': (['cropped'], {'hair': 'red'}), 'C': (['flat_cap'], {'hair': 'black', 'hat': 'brown'})}, 'nell': {'A': (['woman', 'bun'], {'hair': 'black', 'skin': 'dark'}), 'B': (['woman', 'bun'], {'hair': 'black', 'skin': 'dark'}), 'C': (['woman', 'braid'], {'hair': 'black', 'skin': 'dark', 'feather': 'red'})}, 'maren': {'A': (['woman', 'elder', 'bun'], {'hair': 'grey'}), 'B': (['woman', 'elder', 'long'], {'hair': 'white'}), 'C': (['woman', 'elder', 'hood'], {'hair': 'grey', 'hat': 'archive'})}}
FRONT = {("halsey", "A"): ["bell"], ("osric", "B"): ["scales"], ("nell", "A"): ["scales"]}
for (_k, _vn), _f in FRONT.items():
    S[_k]["variants"][_vn]["front"] = _f
for _k, _hv in HEADS.items():
    for _vn, (_pieces, _cols) in _hv.items():
        S[_k]["variants"][_vn]["head"] = dict(pieces=_pieces, **_cols)

import os

# the human monsters instead of the NPCs (PL5_TABLE=monsters python run.py)
if os.environ.get("PL5_TABLE") == "monsters":
    import monsters
    S = monsters.M
elif os.environ.get("PL5_TABLE") == "next10":
    import next10
    S = next10.S
elif os.environ.get("PL5_TABLE") == "batch3":
    import batch3
    S = batch3.S
elif os.environ.get("PL5_TABLE") == "ai2i2":
    import ai2i2
    S = ai2i2.M
elif os.environ.get("PL5_TABLE") in ("batch4", "batch5", "batch6"):
    import importlib
    S = importlib.import_module(os.environ["PL5_TABLE"]).S

# probes for placing the library head on each build (PL5_PROBE=1 python run.py): plain figures, with the model's own
# head (M) and with the head hidden (H, the library's stamp skipped by giving no pieces)
if os.environ.get("PL5_PROBE"):
    S = {f"probe{b}": dict(name=b, job="probe", variants={
        "M": dict(note="", build=b, dress=[], hair="short", colours={}),
        "H": dict(note="", build=b, dress=[], hair="short", colours={}, head=dict(pieces=[], skip=True))})
        for b in ("man", "woman", "stout", "slim", "old")}

# apron details take colours of their own: the folds the apron's, the ties a contrast
for _npc in S.values():
    for _v in _npc["variants"].values():
        _c = _v.get("colours", {})
        if "apron" in _v.get("dress", []):
            _c.setdefault("apron_fold", _c["apron"])
            # straps and ties must stand out from the apron and from the shirt under it (linen straps vanished on a
            # linen shirt): dark leather, or bone where the apron itself is dark leather
            _c.setdefault("tie", "bone" if _c["apron"] in ("dark_leather", "black_leather") else "dark_leather")
