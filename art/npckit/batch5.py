"""PL5 batch five (2026-12-23): Fence Marrow, Millcross's coachwoman, the staff of the two manors and the two
mansions (Floor 1's Spire Manor and Crownhill, Floor 2's Hornwater and Ramsfold), and two of the waiting quarter's
keepers. Three rough looks each from the kit's props. Floor 1's houses dress in town colours (wine, ink, cream),
Floor 2's in highland wool (moss, oat, rust), so a steward on each floor reads as the same job in a different place."""
from next10 import V

S = {}

S["marrow"] = dict(name="Fence Marrow", job="a fence who buys what nobody asks about", tibia=129, variants={
    "A": V("hood", "the fence: a dark hood up, a coin chain at the belt, arms folded", "slim", ["mantle"],
           {"l": "fold", "r": "fold"}, ["coin_chain"],
           dict(torso="charcoal", arms="charcoal", legs="slate", boots="dark_leather", mantle="charcoal", iron="brass",
                sack="leather"),
           ["cropped", "hood"], hair="black", hat="charcoal"),
    "B": V("sack", "something that fell off a cart: a sack over the shoulder, an olive coat, a sly moustache", "man", ["coat"],
           {"l": "shoulder", "r": "low"}, ["sack"],
           dict(torso="mustard", arms="olive", legs="cocoa", boots="dark_leather", coat="olive", sack="sack"),
           ["short", "moustache"], hair="red", skin="tan"),
    "C": V("chest", "a small strongbox under the arm, a masked face, a wine vest", "man", ["vest"],
           {"l": "shoulder", "r": "hip"}, ["chest_shoulder"],
           dict(torso="linen", arms="linen", legs="charcoal", boots="dark_leather", vest="wine", wood="wood", iron="iron"),
           ["short", "mask"], hair="brown"),
})
S["dara"] = dict(name="Coachwoman Dara", job="the Millcross coachwoman", tibia=136, variants={
    "A": V("whip", "the coachwoman: a driving whip, a long red coat, a flat cap", "woman", ["longcoat"],
           {"r": "staff", "l": "hip"}, ["whip"],
           dict(torso="oat", arms="red", legs="cocoa", boots="dark_leather", coat="red", wood="wood", leather2="leather"),
           ["woman", "flat_cap", "braid"], hair="brown", hat="charcoal"),
    "B": V("lantern", "the night coach: a lit lantern held out, a teal mantle, a kerchief", "woman", ["mantle"],
           {"l": "reach", "r": "hip"}, ["lantern"],
           dict(torso="cream", arms="cream", legs="slate", boots="leather", mantle="teal", iron="iron", glow="glow"),
           ["woman", "kerchief"], hair="black", skin="dark", hat="mustard"),
    "C": V("trunk", "a passenger's trunk on her shoulder, sleeves rolled, a leather vest", "stout", ["vest"],
           {"l": "shoulder", "r": "hip"}, ["chest_shoulder"],
           dict(torso="sky", arms="sky", legs="cocoa", boots="dark_leather", vest="leather", wood="wood", iron="iron"),
           ["woman", "low_bun"], hair="red"),
})

# ---------------------------------------------------------------- the manors' housekeepers
S["mirelle"] = dict(name="Housekeeper Mirelle", job="the housekeeper of Spire Manor (Floor 1)", tibia=136, variants={
    "A": V("keys", "the housekeeper: a ring of keys at the belt, an ink dress, a white cap", "woman", ["skirt"],
           {"l": "fold", "r": "fold"}, ["pouches"],
           dict(torso="ink", arms="ink", legs="cocoa", boots="dark_leather", skirt="ink", hem="cream", leather2="leather"),
           ["woman", "kerchief", "bun"], hair="grey", hat="linen"),
    "B": V("towel", "linen over one arm, a wine dress, the hair up", "woman", ["skirt"],
           {"l": "chest", "r": "hip"}, ["towel"],
           dict(torso="wine", arms="wine", legs="cocoa", boots="leather", skirt="wine", hem="cream", linen="linen"),
           ["woman", "bun"], hair="brown"),
    "C": V("basket", "a basket of linen on the hip, a grey dress", "stout", ["skirt"],
           {"l": "low", "r": "chest"}, ["basket_hip"],
           dict(torso="grey", arms="grey", legs="cocoa", boots="dark_leather", skirt="grey", hem="linen", wood="wood",
                petal="linen", leaf="cream"),
           ["woman", "low_bun"], hair="black", skin="tan"),
})
S["tansy"] = dict(name="Housekeeper Tansy", job="the housekeeper of Hornwater Manor (Floor 2): herbs and potions", tibia=136, variants={
    "A": V("herbs", "herbs from the kitchen garden: a basket of greens on the hip, a moss dress", "woman", ["skirt"],
           {"l": "low", "r": "chest"}, ["basket_hip"],
           dict(torso="moss", arms="moss", legs="cocoa", boots="leather", skirt="moss", hem="oat", wood="wood",
                petal="forest", leaf="moss"),
           ["woman", "kerchief"], hair="fair", hat="olive"),
    "B": V("posy", "a bunch of herbs held up, a rust dress, a braid", "woman", ["skirt"],
           {"l": "raise", "r": "hip"}, ["posy"],
           dict(torso="rust", arms="rust", legs="cocoa", boots="dark_leather", skirt="rust", hem="oat", petal="violet",
                leaf="forest"),
           ["woman", "braid"], hair="red"),
    "C": V("keg", "from the cellar: a small keg on her shoulder, an oat dress, a hood", "stout", ["skirt"],
           {"l": "shoulder"}, ["keg"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="dark_leather", skirt="olive", hem="oat", wood="wood", iron="iron"),
           ["woman", "hood"], hair="brown", hat="olive"),
})

# ---------------------------------------------------------------- the manors' stewards
S["aldous"] = dict(name="Steward Aldous", job="the steward of Spire Manor (Floor 1): the manor's accounts and vault", tibia=132, variants={
    "A": V("ledger", "the steward: the accounts held open at the chest, a wine longcoat, grey at the temples", "slim", ["longcoat"],
           {"l": "chest", "r": "chest"}, ["book_open"],
           dict(torso="cream", arms="wine", legs="ink", boots="dark_leather", coat="wine", book="wine", paper="paper"),
           ["short"], hair="grey"),
    "B": V("bell", "a hand bell raised to call the house, an ink coat, a moustache", "man", ["coat"],
           {"r": "raise", "l": "hip"}, ["bell"],
           dict(torso="cream", arms="ink", legs="slate", boots="dark_leather", coat="ink", brass="brass"),
           ["cropped", "moustache"], hair="black"),
    "C": V("cane", "an old steward with a silver-topped cane, a long ink coat", "old", ["longcoat"],
           {"r": "staff", "l": "hip"}, ["cane"],
           dict(torso="cream", arms="ink", legs="slate", boots="dark_leather", coat="ink", wood="wood"),
           ["elder", "thin"], hair="white"),
})
S["bramwell"] = dict(name="Steward Bramwell", job="the steward of Hornwater Manor (Floor 2): the books balance", tibia=128, variants={
    "A": V("ledger", "the books held open, a moss coat, a red beard", "stout", ["coat"],
           {"l": "chest", "r": "chest"}, ["book_open"],
           dict(torso="oat", arms="moss", legs="cocoa", boots="dark_leather", coat="moss", book="leather", paper="paper"),
           ["short", "beard"], hair="red"),
    "B": V("scales", "scales raised, a rust longcoat, a flat cap", "man", ["longcoat"],
           {"r": "raise", "l": "hip"}, ["scales"],
           dict(torso="cream", arms="rust", legs="cocoa", boots="dark_leather", coat="rust", brass="brass"),
           ["cropped", "flat_cap"], hair="brown", hat="olive"),
    "C": V("quill", "a quill in hand and the roll of rents, an oat sheepskin mantle", "old", ["mantle"],
           {"l": "chest", "r": "chest"}, ["scroll_open"],
           dict(torso="olive", arms="olive", legs="cocoa", boots="leather", mantle="oat", paper="paper", wood="wood"),
           ["elder", "moustache"], hair="grey"),
})

# ---------------------------------------------------------------- the mansions' bankers
S["roswyn"] = dict(name="Banker Roswyn", job="the banker of Crownhill Mansion (Floor 1)", tibia=136, variants={
    "A": V("chain", "the house banker: a gold coin chain, an ink gown with a gold sash", "woman", ["skirt", "sash"],
           {"l": "fold", "r": "fold"}, ["coin_chain"],
           dict(torso="ink", arms="ink", legs="cocoa", boots="dark_leather", skirt="ink", hem="gold", sash="gold",
                iron="gold", sack="wine"),
           ["woman", "bun"], hair="black", skin="dark"),
    "B": V("ledger", "the ledger at her chest, a wine gown, the hair down", "woman", ["skirt"],
           {"l": "chest", "r": "chest"}, ["ledger"],
           dict(torso="wine", arms="wine", legs="cocoa", boots="leather", skirt="wine", hem="cream", book="ink", paper="paper"),
           ["woman", "long"], hair="fair"),
    "C": V("strongbox", "the strongbox on her shoulder, a grey gown, a kerchief", "stout", ["skirt"],
           {"l": "shoulder", "r": "hip"}, ["chest_shoulder"],
           dict(torso="grey", arms="grey", legs="cocoa", boots="dark_leather", skirt="grey", hem="ink", wood="wood", iron="brass"),
           ["woman", "kerchief"], hair="brown", hat="wine"),
})
S["odran"] = dict(name="Banker Odran", job="keeps Ramsfold Mansion's strongbox (Floor 2): herders pay in fleeces", tibia=132, variants={
    "A": V("strongbox", "the strongbox under his arm, a rust coat over a sheepskin mantle", "stout", ["mantle"],
           {"l": "shoulder", "r": "hip"}, ["chest_shoulder"],
           dict(torso="rust", arms="rust", legs="cocoa", boots="dark_leather", mantle="cream", wood="wood", iron="iron"),
           ["short", "beard"], hair="brown"),
    "B": V("scales", "weighing fleece against gold: scales raised, a moss vest, a flat cap", "man", ["vest"],
           {"r": "raise", "l": "hip"}, ["scales"],
           dict(torso="oat", arms="oat", legs="slate", boots="dark_leather", vest="moss", brass="brass"),
           ["cropped", "flat_cap", "moustache"], hair="black", skin="tan", hat="green"),
    "C": V("ledger", "an old banker with the ledger open, a long olive coat", "old", ["longcoat"],
           {"l": "chest", "r": "chest"}, ["ledger"],
           dict(torso="cream", arms="olive", legs="cocoa", boots="leather", coat="olive", book="leather", paper="paper"),
           ["elder", "thin", "beard"], hair="white"),
})

# ---------------------------------------------------------------- the waiting quarter's keepers (first two)
S["brannagh"] = dict(name="Forgemistress Brannagh", job="the mistress of a cold forge", tibia=139, variants={
    "A": V("sledge", "the forgemistress: a sledge upright, a leather apron, sleeves rolled", "stout", ["apron"],
           {"r": "staff", "l": "hip"}, ["hammer_big"],
           dict(torso="olive", arms="olive", legs="cocoa", boots="dark_leather", apron="leather", wood="wood", iron="iron"),
           ["woman", "low_bun"], hair="red"),
    "B": V("ore", "a chest of cold ore on her shoulder, a charcoal vest, a bandage round the brow", "stout", ["vest"],
           {"l": "shoulder", "r": "hip"}, ["chest_shoulder"],
           dict(torso="rust", arms="rust", legs="slate", boots="dark_leather", vest="charcoal", wood="wood", iron="iron"),
           ["woman", "bandage"], hair="black", skin="tan"),
    "C": V("blade", "an unfinished blade over her shoulder, a long leather coat, a braid", "woman", ["coat"],
           {"r": "shoulder", "l": "hip"}, ["sword_shoulder"],
           dict(torso="cream", arms="leather", legs="cocoa", boots="dark_leather", coat="leather", wood="steel"),
           ["woman", "braid"], hair="grey"),
})
S["corlo"] = dict(name="Harbour-master Corlo", job="the harbour-master of a harbour with no boats", tibia=129, variants={
    "A": V("rope", "the harbour-master: a mooring rope over the shoulder, a sky coat, a beard", "stout", ["coat"],
           {"l": "hip", "r": "hip"}, ["rope_coil"],
           dict(torso="cream", arms="sky", legs="slate", boots="dark_leather", coat="sky", rope="cream"),
           ["short", "beard"], hair="white"),
    "B": V("lantern", "the harbour light: a lit lantern held out, a long ink coat, a flat cap", "man", ["longcoat"],
           {"l": "reach", "r": "hip"}, ["lantern"],
           dict(torso="linen", arms="ink", legs="slate", boots="dark_leather", coat="ink", iron="iron", glow="glow"),
           ["cropped", "flat_cap", "moustache"], hair="grey", hat="blue"),
    "C": V("pole", "a boat-hook pole and nothing to hook, a teal vest, a kerchief", "man", ["vest"],
           {"r": "staff", "l": "hip"}, ["spear"],
           dict(torso="cream", arms="cream", legs="ink", boots="leather", vest="teal", wood="wood", steel="iron"),
           ["short", "kerchief"], hair="black", skin="dark", hat="red"),
})

# option D (2026-12-23): every first option for Bramwell read too like a look already kept (Tavish, Odila)
S["bramwell"]["variants"]["D"] = V("keys", "the keys of the manor at his belt, arms folded, a rust vest, a red beard", "stout", ["vest"],
                                   {"l": "fold", "r": "fold"}, ["pouches"],
                                   dict(torso="oat", arms="oat", legs="cocoa", boots="dark_leather", vest="rust", leather2="leather"),
                                   ["short", "beard"], hair="red")
S["bramwell"]["variants"]["E"] = V("books", "a stack of account books carried in front, a moss mantle, a flat cap", "man", ["mantle"],
                                   {"l": "carry", "r": "carry"}, ["book_stack"],
                                   dict(torso="oat", arms="oat", legs="cocoa", boots="dark_leather", mantle="moss", book="leather",
                                        paper="paper"),
                                   ["cropped", "flat_cap", "beard"], hair="red", hat="olive")
S["bramwell"]["variants"]["F"] = V("cask", "a cask of the manor's ale on his shoulder, an olive coat, a red beard", "stout", ["coat"],
                                   {"l": "shoulder"}, ["keg"],
                                   dict(torso="oat", arms="olive", legs="cocoa", boots="dark_leather", coat="olive", wood="wood",
                                        iron="iron"),
                                   ["short", "beard"], hair="red")
S["bramwell"]["variants"]["G"] = V("bell", "a hand bell raised to call the house, a moss mantle, a flat cap", "man", ["mantle"],
                                   {"r": "raise", "l": "hip"}, ["bell"],
                                   dict(torso="oat", arms="oat", legs="cocoa", boots="dark_leather", mantle="moss", brass="brass"),
                                   ["cropped", "flat_cap", "beard"], hair="red", hat="olive")
