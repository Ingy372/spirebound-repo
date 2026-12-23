"""PL5 round 6: the next ten Floor 1 NPCs a new player meets, three rough looks each (A, B, C), sketch first.
Chosen from the server's NPC files still in a Tibia look (lookType under 2000), by how early a new player meets them:
the street folk of the town centre on the first walk, then the services of the first hours. Each option has its own
outline (load, coat, skirt, tool) and standing pose; heads from the head library (art/heads/library.py)."""

S = {}


def V(shape, note, build, dress, hands, props, colours, pieces, front=None, **head):
    v = dict(shape=shape, note=note, build=build, dress=dress, hands=hands, props=props, colours=colours,
             head=dict(pieces=pieces, **head))
    if front:
        v["front"] = front
    return v


S["old_teodric"] = dict(name="Old Teodric", job="an old man of the streets with stories of the first climbers", tibia=128, variants={
    "A": V("cane", "the storyteller: long coat to the shin, a cane in one hand, the other on the hip", "old", ["longcoat"],
           {"r": "staff", "l": "hip"}, ["cane"],
           dict(torso="oat", arms="moss", legs="cocoa", boots="dark_leather", coat="moss", wood="wood"),
           ["elder", "thin", "beard"], hair="white", skin="tan"),
    "B": V("scroll", "the old climber: a worn mantle, an old map held open in both hands, hood down", "old", ["mantle"],
           {"l": "carry", "r": "carry"}, ["scroll_open"],
           dict(torso="linen", arms="linen", legs="slate", boots="leather", mantle="rust", paper="paper", wood="wood"),
           ["elder", "short", "beard"], hair="grey"),
    "C": V("lantern", "the night-walker: waistcoat, flat cap, a small lantern at his side and a cane", "old", ["vest"],
           {"l": "low", "r": "staff"}, ["lantern", "cane"],
           dict(torso="cream", arms="cream", legs="charcoal", boots="dark_leather", vest="wine", iron="iron", glow="glow",
                wood="wood"),
           ["elder", "thin", "flat_cap", "moustache"], hair="grey", skin="dark", hat="charcoal"),
})

S["lysa"] = dict(name="Lysa the Florist", job="a flower girl who sells posies in the streets", tibia=136, variants={
    "A": V("basket", "the flower girl: a full basket of flowers carried in front, long skirt, kerchief", "woman", ["skirt"],
           {"l": "carry", "r": "carry"}, ["basket_flowers"],
           dict(torso="cream", arms="cream", legs="leather", boots="leather", skirt="sky", hem="ink", wood="pale_wood",
                petal="red", leaf="moss"),
           ["woman", "long", "kerchief"], hair="fair", hat="red"),
    "B": V("posy", "the seller: a basket on her hip, a posy held up to a passer-by, apron over a short dress", "woman", ["apron"],
           {"l": "low", "r": "chest"}, ["basket_hip", "posy"],
           dict(torso="plum", arms="plum", legs="cocoa", boots="leather", apron="linen", wood="wood", petal="mustard",
                leaf="moss"),
           ["woman", "braid"], hair="red", feather="green"),
    "C": V("sunhat", "the gardener: straw hat, flowers in the crook of her arm, a mantle over the shoulders", "woman", ["mantle"],
           {"l": "fold", "r": "hip"}, ["posy"],
           dict(torso="moss", arms="moss", legs="olive", boots="dark_leather", mantle="oat", petal="plum", leaf="olive"),
           ["woman", "low_bun", "straw_hat"], hair="brown", skin="tan", hat="straw"),
})

S["corwin"] = dict(name="Corwin the Minstrel", job="a minstrel who sings in the square", tibia=128, variants={
    "A": V("lute", "the player: a lute across his chest, waistcoat, a cap with a feather", "slim", ["vest"],
           {"l": "chest", "r": "chest"}, ["lute"],
           dict(torso="cream", arms="cream", legs="wine", boots="leather", vest="teal", wood="wood", pale_wood="pale_wood"),
           ["short", "feathered_cap"], hair="fair", hat="teal", feather="red"),
    "B": V("cloak", "the wanderer: a travelling cloak and hood, the lute slung, a staff to walk with", "slim", ["mantle"],
           {"l": "chest", "r": "staff"}, ["lute", "staff"],
           dict(torso="mustard", arms="mustard", legs="slate", boots="dark_leather", mantle="plum", wood="wood",
                pale_wood="pale_wood"),
           ["cropped", "hood"], hair="black", skin="dark", hat="archive"),
    "C": V("singer", "the tavern singer: a mug raised to the crowd, a bright sash, moustache", "man", ["sash"],
           {"r": "raise", "l": "hip"}, ["mug"],
           dict(torso="red", arms="red", legs="charcoal", boots="leather", sash="mustard", wood="wood", iron="iron"),
           ["short", "moustache"], hair="red"),
})

S["wenna"] = dict(name="Baker Wenna", job="the baker's wife; bread from the bakery", tibia=136, variants={
    "A": V("tray", "the baker: a tray of loaves held up on one hand, long apron, kerchief", "stout", ["apron"],
           {"l": "raise", "r": "hip"}, ["bread_tray"],
           dict(torso="linen", arms="linen", legs="rust", boots="leather", apron="cream", wood="wood", bread="mustard"),
           ["woman", "low_bun", "kerchief"], hair="brown", hat="linen"),
    "B": V("sack", "the flour sack: a sack over her shoulder, long skirt dusted pale", "stout", ["skirt"],
           {"l": "shoulder", "r": "hip"}, ["sack"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="dark_leather", skirt="wine", hem="cream", sack="sack"),
           ["woman", "bun"], hair="black", skin="dark"),
    "C": V("folded", "at the shop door: arms folded, a short mantle over an apron", "stout", ["apron", "mantle"],
           {"l": "fold", "r": "fold"}, [],
           dict(torso="red", arms="red", legs="slate", boots="leather", apron="linen", mantle="teal"),
           ["woman", "bun", "kerchief"], hair="brown", hat="mustard"),
})

S["ansel"] = dict(name="Banker Ansel", job="the banker of the north wall branch", tibia=132, variants={
    "A": V("ledger", "the clerk-banker: long coat, the ledger open in both hands, moustache", "man", ["longcoat"],
           {"l": "carry", "r": "carry"}, ["ledger"],
           dict(torso="cream", arms="ink", legs="charcoal", boots="dark_leather", coat="ink", book="wine", paper="paper"),
           ["short", "moustache"], hair="black"),
    "B": V("strongbox", "the vault-keeper: a banded strongbox on his shoulder, coat, flat cap", "stout", ["coat"],
           {"l": "shoulder", "r": "hip"}, ["chest_shoulder"],
           dict(torso="linen", arms="slate", legs="cocoa", boots="leather", coat="slate", wood="wood", iron="iron"),
           ["cropped", "flat_cap"], hair="brown", hat="grey"),
    "C": V("scales", "the old money-changer: a mantle with a gold hem, a balance held out", "old", ["mantle"],
           {"r": "low", "l": "hip"}, ["scales"],
           dict(torso="plum", arms="plum", legs="ink", boots="dark_leather", mantle="gold", brass="brass"),
           ["elder", "thin", "beard"], hair="white", skin="tan"),
})

S["quill"] = dict(name="Tailor Quill", job="the tailor: outfits and colours", tibia=128, variants={
    "A": V("bolt", "the tailor: a bolt of bright cloth over his shoulder, waistcoat", "slim", ["vest"],
           {"r": "shoulder", "l": "hip"}, ["cloth_bolt"],
           dict(torso="cream", arms="cream", legs="ink", boots="dark_leather", vest="plum", cloth="teal"),
           ["short"], hair="red"),
    "B": V("pouches", "at the bench: an apron hung with pouches of thread and pins, arms folded", "man", ["apron"],
           {"l": "fold", "r": "fold"}, ["pouches"],
           dict(torso="sky", arms="sky", legs="charcoal", boots="leather", apron="leather", leather2="dark_leather"),
           ["cropped", "moustache"], hair="black", skin="tan"),
    "C": V("showman", "the showman: a long coat of his own making and a feathered cap, one hand raised", "slim", ["longcoat"],
           {"r": "raise", "l": "hip"}, [],
           dict(torso="mustard", arms="wine", legs="wine", boots="dark_leather", coat="wine"),
           ["short", "feathered_cap"], hair="fair", hat="mustard", feather="white"),
})

S["ferro"] = dict(name="Coachman Ferro", job="the coachman: carriages to Millcross and back", tibia=128, variants={
    "A": V("whip", "the driver: a long driving coat, a coach whip held up, flat cap", "stout", ["longcoat"],
           {"r": "staff", "l": "hip"}, ["whip"],
           dict(torso="linen", arms="olive", legs="cocoa", boots="dark_leather", coat="olive", wood="wood",
                leather2="dark_leather"),
           ["cropped", "flat_cap", "beard"], hair="brown", hat="brown"),
    "B": V("lantern", "the night coach: a coach lantern in his hand, hooded short coat", "man", ["coat"],
           {"l": "low", "r": "hip"}, ["lantern"],
           dict(torso="oat", arms="red", legs="slate", boots="leather", coat="red", iron="iron", glow="glow"),
           ["short", "hood"], hair="black", hat="charcoal"),
    "C": V("quilted", "the old hand: a quilted driving jacket, a whip and a kerchief", "old", ["quilt"],
           {"r": "staff", "l": "hip"}, ["whip"],
           dict(torso="sky", arms="sky", legs="leather", boots="dark_leather", quilt="ink", wood="wood",
                leather2="leather"),
           ["elder", "short", "kerchief", "moustache"], hair="grey", hat="red"),
})

S["hobb"] = dict(name="Postmaster Hobb", job="the postmaster: mail and parcels", tibia=128, variants={
    "A": V("satchel", "the postman: a satchel of letters at his hip, a letter held up, flat cap", "man", ["coat"],
           {"l": "low", "r": "chest"}, ["letter_bag"],
           dict(torso="cream", arms="teal", legs="charcoal", boots="dark_leather", coat="teal", sack="leather",
                paper="paper"),
           ["short", "flat_cap"], hair="brown", hat="teal"),
    "B": V("mailsack", "the round: a mail sack on his back, a bundle of scrolls under the arm", "stout", ["vest"],
           {"l": "chest", "r": "hip"}, ["pack", "scroll_bundle"],
           dict(torso="linen", arms="linen", legs="slate", boots="leather", vest="mustard", sack="sack", linen="oat",
                paper="paper"),
           ["cropped", "beard"], hair="red"),
    "C": V("official", "the office: a tabard with the post's seal, a letter held up high, parcels under the arm", "man", ["tabard"],
           {"l": "chest", "r": "raise"}, ["scroll_bundle", "posy"],
           dict(torso="slate", arms="slate", legs="ink", boots="dark_leather", tabard="sky", emblem="mustard",
                paper="paper", petal="paper", leaf="mustard"),
           ["elder", "thin", "moustache"], hair="grey", skin="dark"),
})

S["odo"] = dict(name="Lamplighter Odo", job="lights the street lamps at dusk", tibia=128, variants={
    "A": V("polelamp", "the lamplighter: a long lighting pole with its flame, short coat, flat cap", "slim", ["coat"],
           {"r": "staff", "l": "hip"}, ["pole_lamp"],
           dict(torso="oat", arms="charcoal", legs="leather", boots="dark_leather", coat="charcoal", wood="wood",
                iron="iron", glow="glow"),
           ["cropped", "flat_cap"], hair="black", hat="charcoal"),
    "B": V("lantern", "the dusk walker: a long coat and hood, a lantern held up high to light the way", "man", ["longcoat"],
           {"l": "raise", "r": "hip"}, ["lantern"],
           dict(torso="linen", arms="ink", legs="slate", boots="leather", coat="ink", iron="iron", glow="glow"),
           ["short", "hood"], hair="brown", hat="blue"),
    "C": V("mantle", "the old lamplighter: a mantle against the cold, the pole and a kerchief", "old", ["mantle"],
           {"r": "staff", "l": "fold"}, ["pole_lamp"],
           dict(torso="rust", arms="rust", legs="cocoa", boots="dark_leather", mantle="mustard", wood="wood",
                iron="iron", glow="glow"),
           ["elder", "short", "kerchief"], hair="white", hat="olive"),
})

S["orla"] = dict(name="Housewright Orla", job="the housewright: houses to buy and rent", tibia=128, variants={
    "A": V("plank", "the builder: a long plank on her shoulder, a leather apron, kerchief", "woman", ["apron"],
           {"r": "shoulder", "l": "hip"}, ["plank_shoulder"],
           dict(torso="linen", arms="linen", legs="olive", boots="dark_leather", apron="leather", pale_wood="pale_wood"),
           ["woman", "low_bun", "kerchief"], hair="red", hat="mustard"),
    "B": V("rod", "the surveyor: a tall measuring rod, rolled plans under her arm, waistcoat, braid", "woman", ["vest"],
           {"l": "chest", "r": "staff"}, ["staff", "scroll_bundle"],
           dict(torso="cream", arms="cream", legs="charcoal", boots="leather", vest="teal", paper="paper", wood="wood"),
           ["woman", "braid"], hair="brown", skin="tan", feather="white"),
    "C": V("hammer", "the master: a coat, a hammer hung from one hand, the other on the hip", "stout", ["coat"],
           {"l": "low", "r": "hip"}, ["hammer"],
           dict(torso="oat", arms="rust", legs="cocoa", boots="dark_leather", coat="rust", wood="wood", iron="iron"),
           ["woman", "elder", "cropped"], hair="grey", skin="dark"),
})
