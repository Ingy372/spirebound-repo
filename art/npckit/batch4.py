"""PL5 batch four (2026-12-23, the lead: "sketch the last seven of Highrest and whatever NPCs of Floors 1 and 2 are
still in Tibia looks after that, in batches of ten"): the last seven of Highrest's people, Highrest's taskmaster
(Doral), the Floor 2 pedlar (Ysolde) and the Stair Camp's quartermaster (Reyne). Three rough looks each, built from
the kit's props; highland wool colours for Highrest as in batch three. Nobody here may repeat a look already kept
(Tavish's ledger and kettle helm, Iwan's rope coils, Brisa's apron and helm, Cadoc's crook and straw hat)."""
from next10 import V

S = {}

# ---------------------------------------------------------------- Highrest's last seven
S["tesk"] = dict(name="Runewright Tesk", job="blank runes, wands, rods and the Verdant Waycrystal", tibia=130, variants={
    "A": V("book", "the runewright: a rune-book held open, a long violet coat, a hood", "slim", ["longcoat"],
           {"l": "chest", "r": "chest"}, ["book_open"],
           dict(torso="cream", arms="violet", legs="slate", boots="dark_leather", coat="violet", book="ink", paper="paper"),
           ["short", "hood"], hair="brown", hat="wine"),
    "B": V("rod", "a tall rod of pale wood, a plum mantle to the shin, an old man's beard", "old", ["mantle"],
           {"r": "staff", "l": "hip"}, ["staff"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="leather", mantle="plum", wood="pale_wood"),
           ["elder", "thin", "beard"], hair="grey"),
    "C": V("scrolls", "an armful of rolled rune-sheets, a teal sash over a cream shirt, a flat cap", "man", ["sash"],
           {"l": "chest", "r": "raise"}, ["scroll_bundle"],
           dict(torso="cream", arms="cream", legs="ink", boots="leather", sash="teal", paper="paper"),
           ["cropped", "flat_cap", "moustache"], hair="black", hat="brown"),
})
S["lowen"] = dict(name="Scout Lowen", job="the scout of Highrest's north gate", tibia=129, variants={
    "A": V("bow", "the north-gate scout: a longbow upright, arrows on the back, a moss hood", "slim", ["vest"],
           {"l": "staff"}, ["bow_stave", "arrows_back"],
           dict(torso="olive", arms="olive", legs="cocoa", boots="dark_leather", vest="leather", wood="wood",
                feather="cream"),
           ["short", "hood"], hair="fair", hat="green"),
    "B": V("spear", "a spear and a travelling pack, a grey mantle against the wind", "man", ["mantle"],
           {"r": "staff", "l": "hip"}, ["spear", "pack"],
           dict(torso="rust", arms="rust", legs="slate", boots="dark_leather", mantle="grey", wood="wood",
                steel="steel", sack="sack", linen="oat"),
           ["braid", "beard"], hair="red"),
    "C": V("lantern", "the night watch: a lantern held up, a long dark coat, a kerchief", "man", ["coat"],
           {"l": "raise", "r": "hip"}, ["lantern"],
           dict(torso="oat", arms="charcoal", legs="slate", boots="dark_leather", coat="charcoal", iron="iron", glow="glow"),
           ["cropped", "kerchief"], hair="black", skin="tan", hat="red"),
})
S["nessa"] = dict(name="Shepherdess Nessa", job="cheese from the folds, mutton from the Downs; buys hunters' meat", tibia=136, variants={
    "A": V("basket", "the cheese-seller: a basket of cheeses on the hip, a cream kerchief, a rust skirt", "woman", ["skirt"],
           {"l": "low", "r": "chest"}, ["basket_hip"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="leather", skirt="rust", hem="oat", wood="wood",
                petal="mustard", leaf="cream"),
           ["woman", "kerchief"], hair="brown", hat="linen"),
    "B": V("crook", "the shepherdess: a crook, a long moss skirt, a sheepskin mantle", "woman", ["mantle", "skirt"],
           {"r": "staff", "l": "hip"}, ["crook"],
           dict(torso="sky", arms="sky", legs="cocoa", boots="dark_leather", mantle="cream", skirt="moss", hem="cream",
                wood="wood"),
           ["woman", "braid"], hair="fair"),
    "C": V("sack", "down from the Downs: a sack of mutton over the shoulder, a short skirt, sleeves rolled", "stout", ["skirt"],
           {"l": "shoulder", "r": "low"}, ["sack"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="dark_leather", skirt="olive", hem="cream", sack="sack"),
           ["woman", "low_bun"], hair="red"),
})
S["garrow"] = dict(name="Smith Garrow", job="the smith of Highrest's forge: upgrades, reforges and salvage", tibia=143, variants={
    "A": V("sledge", "the smith: a great sledge held upright, a charcoal vest over a cream shirt, a full beard", "stout", ["vest"],
           {"r": "staff", "l": "hip"}, ["hammer_big"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="dark_leather", vest="charcoal", wood="wood", iron="iron"),
           ["cropped", "beard"], hair="black"),
    "B": V("ore", "a chest of highland ore on one shoulder, a rust shirt, a bandage round the head", "stout", [],
           {"l": "shoulder", "r": "hip"}, ["chest_shoulder"],
           dict(torso="rust", arms="rust", legs="slate", boots="dark_leather", wood="wood", iron="iron"),
           ["short", "bandage", "moustache"], hair="brown", skin="tan"),
    "C": V("blade", "a finished blade over his shoulder, a long leather coat, grey-bearded", "man", ["coat"],
           {"r": "shoulder", "l": "hip"}, ["sword_shoulder"],
           dict(torso="oat", arms="leather", legs="charcoal", boots="dark_leather", coat="leather", wood="steel"),
           ["short", "beard"], hair="grey"),
})
S["wyn"] = dict(name="Stablehand Wyn", job="keeps Highrest's empty stable swept; the oat cake and the first saddle", tibia=137, variants={
    "A": V("broom", "keeps it swept anyway: a broom held upright, a straw hat, a moss vest", "slim", ["vest"],
           {"r": "staff", "l": "hip"}, ["staff"],
           dict(torso="linen", arms="linen", legs="olive", boots="leather", vest="moss", wood="pale_wood"),
           ["cropped", "straw_hat"], hair="red", hat="straw"),
    "B": V("oats", "a sack of oats on the shoulder, a sky shirt, braided hair", "woman", [],
           {"l": "shoulder", "r": "low"}, ["sack"],
           dict(torso="sky", arms="sky", legs="cocoa", boots="dark_leather", sack="sack"),
           ["woman", "braid"], hair="brown"),
    "C": V("crop", "the rider's crop, a rust coat, a flat cap: waiting for the first rider", "man", ["coat"],
           {"r": "staff", "l": "hip"}, ["whip"],
           dict(torso="cream", arms="rust", legs="slate", boots="dark_leather", coat="rust", wood="wood", leather2="leather"),
           ["short", "flat_cap"], hair="fair", hat="brown"),
})
S["bryce"] = dict(name="Winchmaster Bryce", job="the master of Highrest's goods winch; climbers are not cargo", tibia=134, variants={
    "A": V("flag", "the winch's signal flag on a pole, a mustard vest, a kerchief: checks the rope every morning", "stout", ["vest"],
           {"r": "staff"}, ["banner"],
           dict(torso="linen", arms="linen", legs="slate", boots="dark_leather", vest="mustard", wood="wood", flag="red"),
           ["cropped", "kerchief", "moustache"], hair="brown", hat="red"),
    "B": V("lantern", "the edge at dawn: a lantern raised, a long grey coat, a beard", "man", ["longcoat"],
           {"l": "raise", "r": "hip"}, ["lantern"],
           dict(torso="oat", arms="grey", legs="charcoal", boots="dark_leather", coat="grey", iron="iron", glow="glow"),
           ["short", "beard"], hair="white"),
    "C": V("crate", "a crate of goods held in front, ready for the winch, a teal shirt", "stout", [],
           {"l": "carry", "r": "carry"}, ["crate_front"],
           dict(torso="teal", arms="teal", legs="cocoa", boots="dark_leather", wood="wood"),
           ["short", "beard"], hair="black", skin="dark"),
})
S["petrin"] = dict(name="Woolfactor Petrin", job="the wool factor of the Old Wool Hall; nobody is ever here about the wool", tibia=132, variants={
    "A": V("scales", "the factor: brass scales raised to weigh a fleece, a wine coat, a flat cap", "old", ["coat"],
           {"r": "raise", "l": "hip"}, ["scales"],
           dict(torso="cream", arms="wine", legs="slate", boots="leather", coat="wine", brass="brass"),
           ["thin", "flat_cap", "moustache"], hair="grey", hat="brown"),
    "B": V("fleece", "a great sack of fleece on his back, a cream sheepskin mantle", "stout", ["mantle"],
           {"l": "shoulder", "r": "low"}, ["sack"],
           dict(torso="olive", arms="olive", legs="cocoa", boots="dark_leather", mantle="cream", sack="cream"),
           ["short", "beard"], hair="brown"),
    "C": V("bill", "a bill of sale held open, an ink longcoat, thin and fair", "slim", ["longcoat"],
           {"l": "chest", "r": "chest"}, ["scroll_open"],
           dict(torso="linen", arms="ink", legs="slate", boots="dark_leather", coat="ink", paper="paper", wood="wood"),
           ["thin", "cropped"], hair="fair"),
})

# ---------------------------------------------------------------- Floor 2's others
S["doral"] = dict(name="Taskmaster Doral", job="keeps Highrest's task board; pays climbers to thin what thins the flocks", tibia=129, variants={
    "A": V("board", "the task board itself carried in front, a moss mantle, a beard", "stout", ["mantle"],
           {"l": "carry", "r": "carry"}, ["board_front"],
           dict(torso="rust", arms="rust", legs="cocoa", boots="dark_leather", mantle="moss", wood="wood", paper="paper"),
           ["short", "beard"], hair="red"),
    "B": V("spear", "a herder's spear upright and a bounty roll at the hip, a grey vest, a kerchief", "man", ["vest"],
           {"r": "staff", "l": "hip"}, ["spear", "pouches"],
           dict(torso="oat", arms="oat", legs="slate", boots="dark_leather", vest="grey", wood="wood", steel="steel",
                leather2="leather"),
           ["cropped", "kerchief"], hair="black", hat="green"),
    "C": V("roll", "the roll of tasks held open, a long olive coat, white-haired", "old", ["longcoat"],
           {"l": "chest", "r": "chest"}, ["scroll_open"],
           dict(torso="cream", arms="olive", legs="cocoa", boots="leather", coat="olive", paper="paper", wood="wood"),
           ["elder", "beard"], hair="white"),
})
S["ysolde"] = dict(name="Pedlar Ysolde", job="a pedlar with a pack as big as she is", tibia=136, variants={
    "A": V("pack", "the pack as big as she is, a wine skirt, a kerchief", "woman", ["skirt"],
           {"l": "chest", "r": "hip"}, ["pack"],
           dict(torso="mustard", arms="mustard", legs="cocoa", boots="leather", skirt="wine", hem="mustard", sack="sack",
                linen="oat"),
           ["woman", "kerchief"], hair="black", skin="tan", hat="teal"),
    "B": V("crate", "a pedlar's crate strapped on her back, a hood, a teal skirt", "woman", ["skirt"],
           {"l": "shoulder", "r": "shoulder"}, ["crate_back"],
           dict(torso="cream", arms="cream", legs="cocoa", boots="dark_leather", skirt="teal", hem="cream", wood="wood"),
           ["woman", "hood"], hair="red", hat="brown"),
    "C": V("trays", "a basket of trinkets on the hip and a mustard vest, a long braid", "slim", ["vest"],
           {"l": "low", "r": "chest"}, ["basket_hip"],
           dict(torso="plum", arms="plum", legs="slate", boots="leather", vest="mustard", wood="wood", petal="brass",
                leaf="teal"),
           ["woman", "braid"], hair="fair"),
})
S["reyne"] = dict(name="Quartermaster Reyne", job="the quartermaster of the Stair Camp: supplies, shards, reports, Dusk writs", tibia=131, variants={
    "A": V("crate", "a supply crate held in front, a rust mantle, a bandage round the brow", "stout", ["mantle"],
           {"l": "carry", "r": "carry"}, ["crate_front"],
           dict(torso="iron", arms="iron", legs="charcoal", boots="dark_leather", mantle="rust", wood="wood"),
           ["cropped", "bandage"], hair="brown", skin="tan"),
    "B": V("writs", "an armful of Dusk writs, a long slate coat, a hood down", "man", ["longcoat"],
           {"l": "chest", "r": "raise"}, ["scroll_bundle"],
           dict(torso="oat", arms="slate", legs="charcoal", boots="dark_leather", coat="slate", paper="paper"),
           ["short", "hood", "beard"], hair="grey", hat="brown"),
    "C": V("spear", "a camp spear and belt pouches, a leather vest over mail", "woman", ["vest"],
           {"r": "staff", "l": "hip"}, ["spear", "pouches"],
           dict(torso="iron", arms="iron", legs="slate", boots="dark_leather", vest="leather", wood="wood", steel="steel",
                leather2="leather"),
           ["woman", "low_bun"], hair="black"),
})

# options D and E (2026-12-23): every first option for Garrow read too like a look already kept (Hesta's apron and
# hammer); these drop the hammer for shapes no kept NPC has
S["garrow"]["variants"]["D"] = V("charcoal", "a wooden coal chest on his back, a long rust coat, a kerchief", "man",
                                 ["coat"], {"r": "low", "l": "hip"}, ["chest_back"],
                                 dict(torso="oat", arms="rust", legs="charcoal", boots="dark_leather", coat="rust", wood="pale_wood",
                                      iron="wood"),
                                 ["cropped", "kerchief", "beard"], hair="black", hat="charcoal")
S["garrow"]["variants"]["E"] = V("folded", "arms folded over a scorched leather vest, a bandage round the brow, belt pouches", "stout",
                                 ["vest"], {"l": "fold", "r": "fold"}, ["pouches"],
                                 dict(torso="red", arms="red", legs="slate", boots="dark_leather", vest="dark_leather",
                                      leather2="leather"),
                                 ["short", "bandage", "beard"], hair="brown", skin="dark")

# facing north, what is carried in front rose over the head like a halo (as the Shieldbearer's shield did); from
# behind the body hides it
S["doral"]["variants"]["A"]["views"] = {"N": {"hide": ["board_front"]}}
S["reyne"]["variants"]["A"]["views"] = {"N": {"hide": ["crate_front"]}}
