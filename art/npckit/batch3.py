"""PL5 batch three: ten of Highrest's people (Floor 2's highland wool town: the Moot, the forge, the Tethered Ram, the
Ropewalk) and the three hired companions (AI6), three rough looks each (A, B, C), sketch first.

Highrest's people wear the highlands: wool in oat, moss and rust, sheepskin mantles, heavy boots. The hired companions
share one mark so a player knows a hireling at a glance: a teal tabard with a brass emblem (the Hirers' colours);
the role shows in the gear (the shieldbearer's big shield, the mender's staff and satchel, the striker's blade).
None may borrow a class outfit's look (the lineup check flags that)."""
from next10 import V

S = {}

# ---------------------------------------------------------------- Highrest
S["brisa"] = dict(name="Armourer Brisa", job="the armourer of Highrest's forge", tibia=139, variants={
    "A": V("helm", "at the forge: leather apron over a rust shirt, a finished helm held out on one hand", "stout", ["apron"],
           {"l": "reach", "r": "hip"}, ["helm_hand"],
           dict(torso="rust", arms="rust", legs="charcoal", boots="dark_leather", apron="leather", steel="steel"),
           ["woman", "cropped"], hair="black", skin="tan"),
    "B": V("mail", "wears her work: a mail shirt, a kettle helm, a hammer at rest on the shoulder", "stout", [],
           {"l": "hip", "r": "staff"}, ["hammer"],
           dict(torso="iron", arms="iron", legs="olive", boots="dark_leather", wood="wood", iron="iron"),
           ["woman", "braid", "kettle_helm"], hair="red", hat="steel"),
    "C": V("shield", "the shield-wright: a round shield carried in front, a short moss vest", "woman", ["vest"],
           {"l": "carry", "r": "carry"}, ["shield_front"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="leather", vest="moss", wood="wood", iron="iron"),
           ["woman", "low_bun", "kerchief"], hair="brown", hat="olive"),
})
S["hollis"] = dict(name="Banker Hollis", job="the banker of Highrest", tibia=132, variants={
    "A": V("ledger", "the counting-house: a long ink coat, the ledger held open at the chest", "slim", ["longcoat"],
           {"l": "chest", "r": "chest"}, ["ledger"],
           dict(torso="cream", arms="ink", legs="charcoal", boots="dark_leather", coat="ink", book="wine", paper="paper"),
           ["short", "moustache"], hair="grey"),
    "B": V("scales", "the wool-weigher: a brass balance raised, a plum waistcoat, a flat cap", "stout", ["vest"],
           {"r": "raise", "l": "hip"}, ["scales"],
           dict(torso="linen", arms="linen", legs="slate", boots="leather", vest="plum", brass="gold"),
           ["short", "flat_cap"], hair="brown", hat="charcoal"),
    "C": V("strongbox", "the keyholder: a sheepskin mantle, a banded box carried in both arms", "old", ["mantle"],
           {"l": "carry", "r": "carry"}, ["crate_front"],
           dict(torso="slate", arms="slate", legs="cocoa", boots="dark_leather", mantle="cream", wood="wood"),
           ["elder", "thin", "beard"], hair="white"),
})
S["odila"] = dict(name="Elder Odila", job="the elder of Highrest's Moot", tibia=148, variants={
    "A": V("cane", "the Moot's elder: a long moss mantle to the shin, a tall cane, the other hand at the hip", "old", ["mantle", "skirt"],
           {"r": "staff", "l": "hip"}, ["cane"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="leather", mantle="moss", skirt="moss", hem="oat", wood="wood"),
           ["woman", "elder", "bun"], hair="white"),
    "B": V("scroll", "the law-reader: the Moot's scroll held open, a wine shawl over a long skirt", "old", ["skirt", "sash"],
           {"l": "chest", "r": "chest"}, ["scroll_open"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="leather", skirt="wine", hem="cream", sash="wine",
                paper="paper", wood="wood"),
           ["woman", "elder", "low_bun"], hair="grey"),
    "C": V("crook", "the old shepherd: a crook as her staff, a hood down on the shoulders", "old", ["skirt"],
           {"r": "staff", "l": "hip"}, ["crook"],
           dict(torso="rust", arms="rust", legs="cocoa", boots="dark_leather", skirt="oat", hem="rust", wood="wood"),
           ["woman", "elder", "hood"], hair="white", hat="brown"),
})
S["cadoc"] = dict(name="Herdsman Cadoc", job="a herdsman of the Highlands", tibia=143, variants={
    "A": V("crook", "the herdsman: a shepherd's crook, a sheepskin mantle, a straw hat", "man", ["mantle"],
           {"r": "staff", "l": "hip"}, ["crook"],
           dict(torso="moss", arms="moss", legs="cocoa", boots="dark_leather", mantle="cream", wood="wood"),
           ["short", "straw_hat", "beard"], hair="red", hat="straw"),
    "B": V("horn", "calling the flock: a herding horn raised, a rust coat, kerchief", "stout", ["coat"],
           {"r": "raise", "l": "hip"}, ["horn_raised"],
           dict(torso="oat", arms="rust", legs="olive", boots="leather", coat="rust", horn="bone", brass="brass"),
           ["short", "kerchief"], hair="brown", hat="green"),
    "C": V("yoke", "the milk round: two pails on a yoke across the shoulders", "man", ["vest"],
           {"l": "carry", "r": "carry"}, ["yoke"],
           dict(torso="linen", arms="linen", legs="slate", boots="dark_leather", vest="leather", wood="wood", sack="pale_wood"),
           ["cropped", "moustache"], hair="black", skin="dark"),
})
S["morwen"] = dict(name="Innkeeper Morwen", job="the innkeeper of the Tethered Ram", tibia=136, variants={
    "A": V("mug", "the hostess: a mug raised in welcome, an oat apron over a moss dress", "stout", ["skirt", "apron"],
           {"r": "raise", "l": "hip"}, ["mug"],
           dict(torso="moss", arms="moss", legs="cocoa", boots="leather", skirt="moss", hem="oat", apron="oat",
                wood="wood", iron="iron"),
           ["woman", "bun"], hair="red"),
    "B": V("keg", "the cellar: a small keg on her shoulder, sleeves rolled, a short skirt", "stout", ["skirt"],
           {"l": "shoulder"}, ["keg"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="dark_leather", skirt="rust", hem="cream", wood="wood",
                iron="iron"),
           ["woman", "braid", "kerchief"], hair="brown", hat="red"),
    "C": V("towel", "behind the bar: a towel on the shoulder, a wine waistcoat, arms folded", "woman", ["vest"],
           {"l": "fold", "r": "fold"}, ["towel"],
           dict(torso="linen", arms="linen", legs="charcoal", boots="leather", vest="wine", linen="cream"),
           ["woman", "long"], hair="black", skin="tan"),
})
S["gethin"] = dict(name="Trader Gethin", job="the trader of Highrest", tibia=128, variants={
    "A": V("pack", "the pedlar: a pack on his back, a walking cane, a rust coat", "man", ["coat"],
           {"r": "staff", "l": "hip"}, ["pack", "cane"],
           dict(torso="oat", arms="rust", legs="slate", boots="dark_leather", coat="rust", sack="sack", linen="cream",
                wood="wood"),
           ["short", "flat_cap", "beard"], hair="brown", hat="brown"),
    "B": V("tray", "the stall: a tray of wares carried before him on a neck strap", "stout", ["vest"],
           {"l": "carry", "r": "carry"}, ["board_front"],
           dict(torso="sky", arms="sky", legs="cocoa", boots="leather", vest="mustard", wood="wood", paper="paper"),
           ["short", "moustache"], hair="black"),
    "C": V("bale", "the wool-buyer: a sack of fleece over one shoulder, a long moss coat", "man", ["longcoat"],
           {"l": "shoulder", "r": "hip"}, ["sack"],
           dict(torso="cream", arms="moss", legs="charcoal", boots="dark_leather", coat="moss", sack="cream"),
           ["cropped"], hair="fair"),
})
S["rhosyn"] = dict(name="Outfitter Rhosyn", job="the outfitter of Highrest", tibia=137, variants={
    "A": V("cloth", "the clothier: a bolt of plum cloth on her shoulder, a long teal skirt", "woman", ["skirt"],
           {"r": "shoulder", "l": "hip"}, ["cloth_bolt"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="leather", skirt="teal", hem="cream", cloth="plum"),
           ["woman", "braid"], hair="fair"),
    "B": V("coat", "her own work: a long mustard coat with a wine sash, hand on the hip", "slim", ["longcoat", "sash"],
           {"l": "hip", "r": "hip"}, [],
           dict(torso="wine", arms="mustard", legs="charcoal", boots="dark_leather", coat="mustard", sash="wine"),
           ["woman", "long", "feathered_cap"], hair="black", hat="wine", feather="white"),
    "C": V("shears", "at the cutting table: an apron with pouches, a posy of ribbon samples held up", "woman", ["apron"],
           {"r": "raise", "l": "hip"}, ["posy", "pouches"],
           dict(torso="violet", arms="violet", legs="slate", boots="leather", apron="oat", petal="red", leaf="teal",
                leather2="leather"),
           ["woman", "low_bun"], hair="brown", skin="dark"),
})
S["anwen"] = dict(name="Keeper Anwen", job="the keeper of Highrest's temple", tibia=141, variants={
    "A": V("book", "the keeper: a long cream robe, the temple's book held open", "slim", ["skirt", "mantle"],
           {"l": "chest", "r": "chest"}, ["book_open"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="leather", skirt="cream", hem="gold", mantle="sky",
                book="ink", paper="paper"),
           ["woman", "long"], hair="white"),
    "B": V("lantern", "the vigil: hood up, a lantern held high, a long slate mantle", "slim", ["mantle", "skirt"],
           {"l": "raise", "r": "hip"}, ["lantern"],
           dict(torso="slate", arms="slate", legs="cocoa", boots="dark_leather", mantle="slate", skirt="slate", hem="sky",
                iron="iron", glow="glow"),
           ["woman", "hood"], hair="black", hat="grey"),
    "C": V("bell", "the caller: a hand bell rung for the hour, a sky sash over a white robe", "woman", ["skirt", "sash"],
           {"r": "raise", "l": "hip"}, ["bell"],
           dict(torso="linen", arms="linen", legs="cocoa", boots="leather", skirt="linen", hem="sky", sash="sky",
                brass="gold"),
           ["woman", "bun"], hair="brown", skin="tan"),
})
S["tavish"] = dict(name="Quartermaster Tavish", job="the quartermaster of Highrest", tibia=134, variants={
    "A": V("ledger", "the stores: a ledger under the arm, a red tabard, a kettle helm", "stout", ["tabard"],
           {"l": "chest", "r": "chest"}, ["ledger"],
           dict(torso="iron", arms="iron", legs="charcoal", boots="dark_leather", tabard="ox_red", emblem="cream",
                book="leather", paper="paper"),
           ["short", "beard", "kettle_helm"], hair="grey", hat="steel"),
    "B": V("crate", "the issue: a crate of stores carried in both arms, sleeves rolled", "stout", ["vest"],
           {"l": "carry", "r": "carry"}, ["crate_front"],
           dict(torso="oat", arms="oat", legs="olive", boots="dark_leather", vest="slate", wood="wood"),
           ["cropped", "moustache"], hair="red"),
    "C": V("orders", "the officer: a sword over the shoulder, the orders in a bundle at the hip", "man", ["coat"],
           {"r": "shoulder", "l": "hip"}, ["sword_shoulder", "scroll_bundle"],
           dict(torso="cream", arms="ink", legs="charcoal", boots="dark_leather", coat="ink", wood="wood", paper="paper"),
           ["short", "flat_cap"], hair="black", hat="charcoal"),
})
S["iwan"] = dict(name="Ropemaker Iwan", job="the ropemaker of the Ropewalk", tibia=128, variants={
    "A": V("coil", "the Ropewalk: three coils of rope over his shoulder, a leather apron", "stout", ["apron"],
           {"l": "hip", "r": "hip"}, ["rope_coil"],
           dict(torso="moss", arms="moss", legs="cocoa", boots="dark_leather", apron="leather", rope="oat"),
           ["short", "beard"], hair="brown"),
    "B": V("coil", "the climber's ropes: a coil over the shoulder, a pack, a straw hat", "man", ["vest"],
           {"l": "hip", "r": "hip"}, ["rope_coil", "pack"],
           dict(torso="sky", arms="sky", legs="slate", boots="leather", vest="rust", rope="cream", sack="sack",
                linen="cream"),
           ["cropped", "straw_hat"], hair="fair", hat="straw"),
    "C": V("coil", "the old hand: a coil of tarred rope, a long rust coat, a kerchief", "old", ["longcoat"],
           {"l": "hip", "r": "staff"}, ["rope_coil", "cane"],
           dict(torso="oat", arms="rust", legs="charcoal", boots="dark_leather", coat="rust", rope="brown", wood="wood"),
           ["elder", "thin", "kerchief", "moustache"], hair="grey", hat="teal"),
})

# ---------------------------------------------------------------- the hired companions (AI6)
HIRE = dict(tabard="teal", emblem="brass")
S["shieldbearer"] = dict(name="Hired Shieldbearer", job="holds monsters' attention with a taunt and a heavy guard", tibia=131, variants={
    "A": V("shield", "a big round shield carried in front, a kettle helm, the Hirers' teal tabard over mail", "stout", ["tabard"],
           {"l": "carry", "r": "carry"}, ["shield_front"],
           dict(torso="iron", arms="iron", legs="charcoal", boots="dark_leather", wood="wood", iron="iron", **HIRE),
           ["cropped", "kettle_helm"], hair="brown", hat="steel"),
    "B": V("spear", "a spear upright and a buckler on the arm, the teal tabard, bare head", "man", ["tabard"],
           {"l": "chest", "r": "staff"}, ["spear", "buckler_arm"],
           dict(torso="leather", arms="leather", legs="slate", boots="dark_leather", wood="wood", steel="steel",
                brass="brass", iron="iron", **HIRE),
           ["short", "beard"], hair="red"),
    "C": V("hammer", "a war hammer on the shoulder, a shield on the back, the teal tabard and a hood", "stout", ["tabard"],
           {"l": "hip", "r": "staff"}, ["hammer", "buckler_back"],
           dict(torso="iron", arms="iron", legs="cocoa", boots="dark_leather", wood="wood", iron="iron", **HIRE),
           ["woman", "hood"], hair="black", hat="charcoal"),
})
S["mender"] = dict(name="Hired Mender", job="heals the one who hired it and its fellow companion", tibia=130, variants={
    "A": V("staff", "a tall staff, a satchel of salves at the hip, the teal tabard over a cream robe", "slim", ["tabard", "skirt"],
           {"r": "staff", "l": "hip"}, ["staff", "letter_bag"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="leather", skirt="cream", hem="teal", wood="pale_wood",
                sack="leather", paper="linen", **HIRE),
           ["woman", "long"], hair="fair"),
    "B": V("lantern", "a lantern held up, the teal tabard, a hood down on the shoulders", "man", ["tabard"],
           {"l": "raise", "r": "hip"}, ["lantern"],
           dict(torso="linen", arms="linen", legs="slate", boots="leather", iron="iron", glow="glow", **HIRE),
           ["short", "hood"], hair="brown", hat="grey", skin="tan"),
    "C": V("book", "a book of remedies held open, the teal tabard, a bun", "woman", ["tabard"],
           {"l": "chest", "r": "chest"}, ["book_open"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="leather", book="moss", paper="paper", **HIRE),
           ["woman", "bun"], hair="red"),
})
S["striker"] = dict(name="Hired Striker", job="melee damage for hire", tibia=134, variants={
    "A": V("sword", "a sword over the shoulder, the teal tabard, a scarred bandage round the head", "man", ["tabard"],
           {"r": "shoulder", "l": "hip"}, ["sword_shoulder"],
           dict(torso="leather", arms="leather", legs="charcoal", boots="dark_leather", wood="wood", **HIRE),
           ["cropped", "bandage"], hair="black", skin="dark"),
    "B": V("axe", "a big hammer held across the body, the teal tabard, a kerchief", "stout", ["tabard"],
           {"l": "chest", "r": "staff"}, ["hammer"],
           dict(torso="rust", arms="rust", legs="slate", boots="dark_leather", wood="wood", iron="iron", **HIRE),
           ["short", "kerchief", "beard"], hair="brown", hat="red"),
    "C": V("spear", "a spear held low and ready, the teal tabard over a short coat, a braid", "woman", ["tabard"],
           {"r": "staff", "l": "hip"}, ["spear"],
           dict(torso="moss", arms="moss", legs="cocoa", boots="leather", wood="wood", steel="steel", **HIRE),
           ["woman", "braid"], hair="fair"),
})

# facing north the shield he carries in front rose over his helm like a halo; from behind it is hidden by his body
S["shieldbearer"]["variants"]["A"]["views"] = {"N": {"hide": ["shield_front"]}}
