"""PL5 batch six (2026-12-23): the last two of the waiting quarter's keepers and the four staff a house can hire
(lib/spirebound/staff.lua: cook, doorkeeper, bard, gardener). The game gives each staff member a man's and a woman's
look; the sketches show one of each across the three options, and the picked option is finished in both."""
from next10 import V

S = {}

S["isla"] = dict(name="Kennelwarden Isla", job="the warden of a boarded-up kennel", tibia=136, variants={
    "A": V("leash", "the kennelwarden: a leash coiled on the shoulder, a moss mantle, a braid", "woman", ["mantle"],
           {"r": "staff", "l": "hip"}, ["whip"],
           dict(torso="oat", arms="oat", legs="cocoa", boots="dark_leather", mantle="moss", wood="wood", leather2="leather"),
           ["woman", "braid"], hair="brown"),
    "B": V("bone", "a sack of feed over her shoulder, a rust vest, a kerchief", "stout", ["vest"],
           {"l": "shoulder", "r": "low"}, ["sack"],
           dict(torso="cream", arms="cream", legs="slate", boots="dark_leather", vest="rust", sack="sack"),
           ["woman", "kerchief"], hair="black", skin="tan", hat="olive"),
    "C": V("lantern", "the empty kennel at night: a lantern raised, a long charcoal coat", "woman", ["longcoat"],
           {"l": "raise", "r": "hip"}, ["lantern"],
           dict(torso="linen", arms="charcoal", legs="cocoa", boots="dark_leather", coat="charcoal", iron="iron", glow="glow"),
           ["woman", "low_bun"], hair="fair"),
})
S["odell"] = dict(name="Stablemaster Odell", job="the keeper of an empty stable", tibia=128, variants={
    "A": V("crop", "the stablemaster: a riding crop, a long leather coat, a grey beard", "old", ["longcoat"],
           {"r": "staff", "l": "hip"}, ["whip"],
           dict(torso="cream", arms="leather", legs="cocoa", boots="dark_leather", coat="leather", wood="wood",
                leather2="dark_leather"),
           ["elder", "beard"], hair="grey"),
    "B": V("saddle", "a saddle-pack on his back, a sky shirt, a straw hat", "man", [],
           {"l": "chest", "r": "hip"}, ["pack"],
           dict(torso="sky", arms="sky", legs="cocoa", boots="dark_leather", sack="leather", linen="oat"),
           ["short", "straw_hat"], hair="brown", hat="straw"),
    "C": V("fork", "a hay fork upright, a mustard vest, sleeves rolled", "stout", ["vest"],
           {"r": "staff", "l": "hip"}, ["spear"],
           dict(torso="linen", arms="linen", legs="olive", boots="dark_leather", vest="mustard", wood="pale_wood", steel="iron"),
           ["cropped", "moustache"], hair="black", skin="dark"),
})

# ---------------------------------------------------------------- the house staff (man's and woman's look)
S["cook"] = dict(name="Hired Cook", job="a cook in a flour-dusted apron; cooks a dish from your Cookbook", tibia=128, variants={
    "A": V("ladle", "the cook: a flour-dusted cream apron, a mug of broth raised, a white kerchief", "stout", ["apron"],
           {"r": "raise", "l": "hip"}, ["mug"],
           dict(torso="red", arms="red", legs="cocoa", boots="dark_leather", apron="cream", tie="leather", wood="wood",
                iron="iron"),
           ["short", "kerchief", "moustache"], hair="brown", hat="linen"),
    "B": V("bread", "a tray of loaves carried in front, a moss dress under a linen apron", "woman", ["skirt", "apron"],
           {"l": "carry", "r": "carry"}, ["bread_tray"],
           dict(torso="moss", arms="moss", legs="cocoa", boots="leather", skirt="moss", hem="oat", apron="linen",
                tie="dark_leather", wood="wood", bread="oat"),
           ["woman", "kerchief"], hair="red", hat="linen"),
    "C": V("towel", "a towel over the shoulder, a mustard shirt, a short apron", "man", ["apron"],
           {"l": "chest", "r": "hip"}, ["towel"],
           dict(torso="mustard", arms="mustard", legs="slate", boots="dark_leather", apron="oat", tie="leather",
                linen="linen"),
           ["cropped"], hair="black", skin="tan"),
})
S["doorkeeper"] = dict(name="Hired Doorkeeper", job="a doorkeeper with a guest book under one arm", tibia=128, variants={
    "A": V("book", "the doorkeeper: the guest book held open, an ink coat with a gold sash", "man", ["coat", "sash"],
           {"l": "chest", "r": "chest"}, ["book_open"],
           dict(torso="cream", arms="ink", legs="slate", boots="dark_leather", coat="ink", sash="gold", book="wine",
                paper="paper"),
           ["cropped", "moustache"], hair="grey"),
    "B": V("bell", "a hand bell raised to announce a guest, a wine gown", "woman", ["skirt"],
           {"r": "raise", "l": "hip"}, ["bell"],
           dict(torso="wine", arms="wine", legs="cocoa", boots="dark_leather", skirt="wine", hem="gold", brass="brass"),
           ["woman", "bun"], hair="black", skin="dark"),
    "C": V("staff", "a door-warden's tall staff, an ink tabard with a gold mark, a teal flat cap", "man", ["tabard"],
           {"r": "staff", "l": "hip"}, ["staff"],
           dict(torso="cream", arms="cream", legs="ink", boots="dark_leather", tabard="ink", emblem="gold", wood="wood"),
           ["short", "flat_cap"], hair="brown", hat="teal"),
})
S["bard"] = dict(name="Hired Bard", job="a bard tuning a battered lute; plays a tune for guests", tibia=128, variants={
    "A": V("lute", "the bard: a battered lute held to play, a plum coat, a feathered cap", "slim", ["coat"],
           {"l": "chest", "r": "chest"}, ["lute"],
           dict(torso="cream", arms="plum", legs="slate", boots="dark_leather", coat="plum", wood="wood", pale_wood="pale_wood"),
           ["short", "feathered_cap"], hair="fair", hat="wine", feather="white"),
    "B": V("horn", "a little horn raised to the lips, a teal dress, the hair long", "woman", ["skirt"],
           {"r": "raise", "l": "hip"}, ["horn_raised"],
           dict(torso="teal", arms="teal", legs="cocoa", boots="leather", skirt="teal", hem="cream", horn="bone", brass="brass"),
           ["woman", "long"], hair="red"),
    "C": V("bell", "a bell to keep time, a mustard vest, a kerchief", "man", ["vest"],
           {"r": "raise", "l": "hip"}, ["bell"],
           dict(torso="sky", arms="sky", legs="cocoa", boots="dark_leather", vest="mustard", brass="brass"),
           ["cropped", "kerchief"], hair="black", skin="tan", hat="wine"),
})
S["gardener"] = dict(name="Hired Gardener", job="a gardener with soil on both knees; colours the flower beds", tibia=128, variants={
    "A": V("flowers", "the gardener: a basket of flowers on the hip, a straw hat, an olive vest", "man", ["vest"],
           {"l": "low", "r": "chest"}, ["basket_hip"],
           dict(torso="linen", arms="linen", legs="cocoa", boots="dark_leather", vest="olive", wood="wood", petal="red",
                leaf="moss"),
           ["short", "straw_hat"], hair="brown", hat="straw"),
    "B": V("posy", "a posy held up, a moss dress, a kerchief", "woman", ["skirt"],
           {"l": "raise", "r": "hip"}, ["posy"],
           dict(torso="moss", arms="moss", legs="cocoa", boots="dark_leather", skirt="olive", hem="oat", petal="mustard",
                leaf="forest"),
           ["woman", "kerchief"], hair="fair", hat="mustard"),
    "C": V("spade", "a long-handled spade upright, a rust shirt, soil on the knees", "stout", [],
           {"r": "staff", "l": "hip"}, ["spear"],
           dict(torso="rust", arms="rust", legs="cocoa", boots="dark_leather", wood="wood", steel="iron"),
           ["cropped", "beard"], hair="red"),
})

# option D (2026-12-23): every first option for the doorkeeper read too like a look already kept (Hollis, Halsey)
S["doorkeeper"]["variants"]["D"] = V("lantern", "a lantern raised to light the guests in, a wine longcoat, a moustache", "man", ["longcoat"],
                                     {"l": "raise", "r": "hip"}, ["lantern"],
                                     dict(torso="cream", arms="wine", legs="slate", boots="dark_leather", coat="wine", iron="brass",
                                          glow="glow"),
                                     ["cropped", "moustache"], hair="black", skin="tan")
S["doorkeeper"]["variants"]["E"] = V("list", "the guest list in an armful of rolls, an ink tabard with a gold mark, a grey beard", "stout",
                                     ["tabard"], {"l": "chest", "r": "raise"}, ["scroll_bundle"],
                                     dict(torso="cream", arms="cream", legs="ink", boots="dark_leather", tabard="ink", emblem="gold",
                                          paper="paper"),
                                     ["short", "beard"], hair="grey")

# facing north the tray of loaves rose over her head; from behind the body hides it
S["cook"]["variants"]["B"]["views"] = {"N": {"hide": ["bread_tray"]}}

# the staff's other look (the game gives each a man's and a woman's): the pick dressed the same on the other body,
# with its own head (2026-12-23)
import copy as _copy


def _other(key, vn, build, pieces, note, **head):
    v = _copy.deepcopy(S[key]["variants"][vn])
    v.update(build=build, note=note, head=dict(pieces=pieces, **head))
    if build != "woman":
        v["dress"] = [d for d in v["dress"] if d != "skirt"]
        for k in ("skirt", "hem"):
            v["colours"].pop(k, None)
    S[key]["variants"][vn + "2"] = v


_other("cook", "B", "stout", ["short", "kerchief", "moustache"], "the cook (the man's look): the tray of loaves, a moss shirt under a linen apron", hair="red", hat="linen")
_other("doorkeeper", "E", "woman", ["woman", "bun"], "the doorkeeper (the woman's look): the guest list in an armful of rolls, an ink tabard", hair="grey")
_other("bard", "B", "slim", ["short"], "the bard (the man's look): a little horn raised to the lips, a teal vest over a cream shirt", hair="red")
_other("gardener", "A", "woman", ["woman", "straw_hat", "braid"], "the gardener (the woman's look): a basket of flowers on the hip, a straw hat, an olive vest", hair="brown", hat="straw")
S["bard"]["variants"]["B2"]["dress"] = ["vest"]
S["bard"]["variants"]["B2"]["colours"].update(vest="teal", torso="cream", arms="cream")
