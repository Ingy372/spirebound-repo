"""What Trader Osric, the Hearthgate junk buyer, pays for every item monsters drop (coins and potions excluded).
Generated once from the monster loot tables; prices are close to the standard Tibia NPC prices (Claude's call, Jay can
veto). tools/gen_npcs.py turns this into his shop. Add a row when a monster gets a new drop."""
JUNK = [
    ("badger fur", 903, 10),
    ("wolf tooth chain", 3012, 100),
    ("small diamond", 3028, 300),
    ("small sapphire", 3029, 250),
    ("small emerald", 3032, 250),
    ("small amethyst", 3033, 200),
    ("terra rod", 3065, 1000),
    ("hailstorm rod", 3067, 3600),
    ("crystal wand", 3068, 3000),
    ("moonlight rod", 3070, 200),
    ("wand of decay", 3072, 1000),
    ("wand of cosmic energy", 3073, 3000),
    ("axe", 3274, 7),
    ("war hammer", 3279, 470),
    ("fire sword", 3280, 3000),
    ("giant sword", 3281, 17000),
    ("morning star", 3282, 100),
    ("mace", 3286, 30),
    ("short sword", 3294, 10),
    ("great axe", 3303, 450),
    ("bow", 3350, 100),
    ("steel helmet", 3351, 293),
    ("chain helmet", 3352, 17),
    ("plate armor", 3357, 400),
    ("brass armor", 3359, 150),
    ("golden armor", 3360, 20000),
    ("leather armor", 3361, 5),
    ("golden legs", 3364, 30000),
    ("magic plate armor", 3366, 90000),
    ("knight armor", 3370, 5000),
    ("knight legs", 3371, 5000),
    ("crown armor", 3381, 12000),
    ("crown legs", 3382, 12000),
    ("crown helmet", 3385, 2500),
    ("royal helmet", 3392, 30000),
    ("guardian shield", 3415, 2000),
    ("great shield", 3422, 9000),
    ("meat", 3577, 2),
    ("ham", 3582, 4),
    ("cheese", 3607, 2),
    ("sling herb", 3738, 10),
    ("spider silk", 5879, 12),
    ("iron ore", 5880, 12),
    ("wolf paw", 5897, 12),
    ("turtle shell", 5899, 12),
    ("honeycomb", 5902, 10),
    ("white piece of cloth", 5909, 20),
    ("brown piece of cloth", 5913, 12),
    ("poisonous slime", 9640, 10),
    ("mutated rat tail", 9668, 8),
    ("rope belt", 11492, 10),
    ("compound eye", 14083, 25),
    ("bunch of reed", 30975, 8),
]
# Rewards worth keeping (2026-12-07): the Floor 1 armour ladder and the thin tables' extra lines bring their own prices
# (tools/floor1_rewards.py PRICES); rows already above keep theirs.
from floor1_rewards import PRICES as _NEW  # noqa: E402
_have = {i for _n, i, _v in JUNK}
JUNK += [(n, i, v) for i, (n, v) in sorted(_NEW.items()) if i not in _have]
# AR2 the Armoury (tools/gen_gear.py npc_sell_rows): every ladder piece, ring and amulet Osric buys back. A piece the
# shops sell takes the shops' buy-back price (it must stay below what they charge); the rest keep an older price.
# Only what some monster drops is listed (the shops buy back their own pieces).
from gen_gear import npc_sell_rows as _ladder, dropped_ids as _dropped  # noqa: E402
_shop = {i: (n, v) for n, i, v, sold in _ladder() if sold}
JUNK = [(n, i, _shop[i][1]) if i in _shop else (n, i, v) for n, i, v in JUNK]
_have = {i for _n, i, _v in JUNK}
_drops = _dropped()
JUNK += [(n, i, v) for n, i, v, _s in _ladder() if i not in _have and i in _drops]


# FD4b (design 4.4, "NPCs buy them for little"): the cooked dishes, at DISH_SELL (a tenth) of what their ingredients
# would fetch. Ingredients Osric doesn't buy are valued here (fish and the Floor 1 finds); a dish counts every ingredient of its recipe.
INGREDIENT_WORTH = {3578: 3, 7159: 5, 3579: 8, 901: 500, 3728: 20, 5678: 15, 3588: 3}


def dish_rows():
    import gen_depth
    worth = {i: v for _n, i, v in JUNK}
    worth.update({k: v for k, v in INGREDIENT_WORTH.items() if k not in worth})
    def value(d):   # QA1: a dish is worth its ingredients (its recipe)
        return sum(worth.get(i, 0) for i in d["recipe"])
    return [(d["name"].lower(), d["item"], max(1, round(value(d) * gen_depth.DISH_SELL))) for d in gen_depth.DISHES]
