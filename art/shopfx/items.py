"""Writes the held approvals items for the pieces in art/shopfx (status "held": the lead looks first).
  python art/shopfx/items.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "out"
MODEL = "Drawn by Claude Fable 5.2, our own design, nothing taken from Tibia's pictures."

OPEN = {"walk-ducklings", "trail-flower-prints", "aura-rain-cloud", "finisher-anvil", "finisher-scythe"}   # passed by the lead, 2026-12-27
DROPPED = {"aura-blossom-branches", "trail-ink-prints"}            # never shown to Jay

ITEMS = {
    "aura-snow-crystals": ("sh4_aura_crystals", "Shop aura: snow crystals",
        "Four six-armed snow crystals, two large and two small, ride a ring close round his middle: behind his back, across in front, each turning on itself, the nearest one glinting. Nothing falls and nothing lies on the ground.",
        "Weakest: only three show at a time (the fourth is behind him), and a large crystal crossing in front covers part of his arm and sword for a moment. A crystal turns in two poses only, so the turn is a flick, not smooth."),
    "aura-rune-ring": ("sh4_aura_runes", "Shop aura: a ring of runes underfoot",
        "Eight signs of our own lie in a round ring on the ground round his tile; a light goes round them, each flaring white with a short spark as it is reached and cooling behind. Nothing touches the body.",
        "Weakest: the signs are five pixels wide, so at game size they read as glowing marks, not as letters; the ring sits off to the east of the figure because the Vanguard's picture stands in the tile's corner, as every ground ring does."),
    "aura-rain-cloud": ("sh4_aura_raincloud", "Shop aura (a joke): your own rain cloud",
        "A small grey storm cloud hangs over your head and rains on you alone; it bobs, its lobes swell, a tiny fork of lightning flicks inside it twice a loop and a drop bounces off the helmet. The rain stops at the knee: nothing reaches the ground.",
        "Weakest: it will sit where a name and health bar are drawn, so it must be tried in the game before a yes; the rain is thin at game size."),
    "aura-blossom-branches": ("sh4_aura_branches", "Shop aura: blossom branches of light",
        "Three branches of pale gold light grow up from the ground by his feet one after another, open pink blossoms along themselves, hold, and thin away from the root while the next grows.",
        "The weakest of the eight, in my own judgement: the branches are thin and stand mostly to one side of him, so it reads as a glowing twig beside the player more than something growing round them. I would drop it or have it redrawn larger before it is sold."),
    "trail-comet": ("sh4_trail_comet", "Shop trail (in the air): a comet's tail",
        "A TRAIL: a waving ribbon of starlight streams from behind his shoulders, white where it leaves him, thinning to a blue thread that breaks up some forty pixels back, with small stars left in it.",
        "Weakest: it is one ribbon at shoulder height and does not fall, so it can read as a scarf; the stars in it are small."),
    "trail-flower-prints": ("sh4_trail_flowers", "Shop footprints: flowers that open and close",
        "FOOTPRINTS: where each foot comes down a shoot breaks the ground, buds, and opens into a five-petalled flower (gold, pink, violet in turn), which later closes and draws back into the ground. One flower a footfall, standing apart: no clumps.",
        "Weakest: the flowers are about nine pixels across, so pretty but quiet; on flowered grass they may be lost."),
    "trail-ink-prints": ("sh4_trail_ink", "Shop footprints: glowing ink that writes itself",
        "FOOTPRINTS: from each footfall a line of ink runs out into a looping flourish, as if a pen were signing the ground behind him; the pen's point is white light, the fresh line glows blue and dries to dark ink.",
        "Weakest: the flourishes are scribbles, not writing, and the oldest dark ones will be hard to see on dark ground."),
    "walk-ducklings": ("sh4_trail_ducklings", "Shop walk (a joke): ducklings",
        "Three ducklings waddle after you in a line, each rocking and paddling a beat behind the one in front; the last drops back and hurries to catch up.",
        "Weakest: they are drawn walking east only, and in the game a trail is drawn piece by piece on the tiles behind you, so keeping the three in step will need its own work at install. The best of the eight at game size."),
    "levelup-banners": ("sh4_lvl_banners", "Shop level-up: a ring of banners",
        "Plays once when you gain a level: five crimson and gold war banners fall out of the air one after another and plant themselves in a ring round you (three behind, one at each side, none in front), each kicking up dust and unrolling; a round gold ring flashes on the ground through them and the spearheads flare; they fly a moment and dissolve from the ground upward. About 2.3 seconds.",
        "Weakest: the two side banners' cloth crosses the edge of the body for about a second (22% of the figure at most); crimson and gold suits a Vanguard best and is the same for every class; the dissolve at the end is plain."),
    "finisher-scythe": ("sh4_fin_scythe", "Shop finisher: the reaper's scythe (in place of the shattering glass)",
        "A pale spectral scythe comes out of the air over the monster, is drawn back and sweeps down through it in one stroke that leaves a crescent of light; the monster falls and its body stays; the scythe thins to nothing and a thin wisp rises from the body. Staged on our Gate Hound and its own body.",
        "Weakest: nobody holds the scythe, so it swings by itself; the blade is thin on the frame it strikes; the wisp is small."),
    "finisher-anvil": ("sh4_fin_anvil", "Shop finisher (a joke): an anvil (in place of the petals)",
        "A shadow gathers under the monster, an anvil drops out of the sky and lands on it with a clang (stars, strokes, dust to both sides), bounces once, and thins away, leaving the body on the floor. Staged on our Gate Hound and its own body.",
        "Weakest: the fall is two frames, so it is nearly instant; the anvil thins away as a mesh of dots, which is plain; a joke may not suit every player's taste beside the blade and the star."),
}


def main():
    for key, (folder, title, idea, weak) in ITEMS.items():
        d = OUT / folder
        checks = (d / "checks.txt").read_text(encoding="utf8").strip().replace("\n", "; ")
        it = {
            "id": "sh4-" + key, "title": title, "kind": "art", "date": "2026-12-27", "status": "open" if key in OPEN else "held",
            "ask": f"{idea} Shown facing east only, at game size on grey and on dark ground, then three times the size. {MODEL} Not seen in the game: no client was opened.",
            "recommend": f"{weak} Checks run (art/shopfx/kit.py): {checks}. Every frame is drawn afresh, so nothing can be left behind. Not run: the hole, face and construction checks, which are for figures.",
            "old": [], "new": [],
            "pictures": [f"art/shopfx/out/{folder}/film.png", f"art/shopfx/out/{folder}/sheet.png"],
        }
        if key in DROPPED:
            it["recommend"] = "Dropped by the lead, 2026-12-27; never shown to Jay. " + it["recommend"]
        (ROOT / "approvals" / "items" / f"sh4-{key}.json").write_text(json.dumps(it, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
        print("held:", it["id"])


if __name__ == "__main__":
    main()
