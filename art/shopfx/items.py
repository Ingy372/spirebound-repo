"""Writes the held approvals items for the pieces in art/shopfx (status "held": the lead looks first).
  python art/shopfx/items.py"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(__file__).resolve().parent / "out"
MODEL = "Drawn by Claude Fable 5.2, our own design, nothing taken from Tibia's pictures."

OPEN = {"aura-blade-ring", "aura-rune-ring", "trail-molten-prints", "trail-comet", "aura-snow-crystals", "levelup-banners", "walk-ducklings", "trail-flower-prints", "aura-rain-cloud", "finisher-anvil", "finisher-scythe"}   # passed by the lead, 2026-12-27
DROPPED = {"aura-blossom-branches", "trail-ink-prints"}            # never shown to Jay

ITEMS = {
    "aura-snow-crystals": ("sh4_aura_crystals", "Shop aura: snow crystals",
        "Four six-armed snow crystals, two large and two small, ride a ring close round his middle, behind his back and across in front, each turning on itself through four poses, the nearest glinting; a fine powder of snow drifts round the same ring between them, so it is one swirl. Nothing falls and nothing lies on the ground. Redrawn after the lead's look.",
        "Weakest: a large crystal crossing in front covers part of his arm and sword for a moment (17% of the figure at most); in the two slanted poses the arms are a little rough at game size."),
    "aura-rune-ring": ("sh4_aura_runes", "Shop aura: a ring of runes underfoot",
        "Eight angular signs of our own (none a letter) lie dim in a round ring on the ground round his tile. One takes light; a thin line of light runs on along the ring to the next, and so round, each staying lit; when the line comes home the circle is whole and flashes white once, then cools to dim and begins again. About three and a half seconds a round. Nothing touches the body. Redrawn after the lead's look.",
        "Weakest: part of the ring always lies under the figure, since the picture stands in the corner of its tile as every ground ring does; when it cools the whole ring dims at once."),
    "aura-rain-cloud": ("sh4_aura_raincloud", "Shop aura (a joke): your own rain cloud",
        "A small grey storm cloud hangs over your head and rains on you alone; it bobs, its lobes swell, a tiny fork of lightning flicks inside it twice a loop and a drop bounces off the helmet. The rain stops at the knee: nothing reaches the ground.",
        "Weakest: it will sit where a name and health bar are drawn, so it must be tried in the game before a yes; the rain is thin at game size."),
    "aura-blossom-branches": ("sh4_aura_branches", "Shop aura: blossom branches of light",
        "Three branches of pale gold light grow up from the ground by his feet one after another, open pink blossoms along themselves, hold, and thin away from the root while the next grows.",
        "The weakest of the eight, in my own judgement: the branches are thin and stand mostly to one side of him, so it reads as a glowing twig beside the player more than something growing round them. I would drop it or have it redrawn larger before it is sold."),
    "trail-comet": ("sh4_trail_comet", "Shop trail (in the air): a comet's tail",
        "A TRAIL: light streams back from behind his shoulders, white and widest where it leaves him, and breaks at once into separate stars and a dust of sparks that spread, sink a little and thin to nothing some sixty pixels back. No outline: it is light, not cloth. Redrawn after the lead's look.",
        "Weakest: at game size the far half is single pixels and may be lost on bright ground; it sinks only a little, so it hangs more than it falls."),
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
        "Plays once when you gain a level: five crimson and gold war banners fall out of the air one after another and plant themselves in a ring round you (three behind, one out at each side clear of the face, none in front), each kicking up dust and unrolling; a round gold ring flashes on the ground through them and the spearheads flare; they fly a moment and dissolve from the ground upward. About 2.3 seconds.",
        "Weakest: crimson and gold suits a Vanguard best and is the same for every class; the dissolve at the end is plain."),
    "finisher-scythe": ("sh4_fin_scythe", "Shop finisher: the reaper's scythe (in place of the shattering glass)",
        "A pale spectral scythe comes out of the air over the monster, is drawn back and sweeps down through it in one stroke that leaves a crescent of light; the monster falls and its body stays; the scythe thins to nothing and a thin wisp rises from the body. Staged on our Gate Hound and its own body.",
        "Weakest: nobody holds the scythe, so it swings by itself; the blade is thin on the frame it strikes; the wisp is small."),
    "finisher-anvil": ("sh4_fin_anvil", "Shop finisher (a joke): an anvil (in place of the petals)",
        "A shadow gathers under the monster, an anvil drops out of the sky and lands on it with a clang (stars, strokes, dust to both sides), bounces once, and thins away, leaving the body on the floor. Staged on our Gate Hound and its own body.",
        "Weakest: the fall is two frames, so it is nearly instant; the anvil thins away as a mesh of dots, which is plain; a joke may not suit every player's taste beside the blade and the star."),
    "aura-blade-ring": ("sh4_aura_blades", "Shop aura: a ring of blades of light",
        "Five short swords of pale light, gold at the hilt, hang point down and circle the player slowly at the waist, behind the back and across in front, each rising and sinking out of step with the next; the nearest glints. A guard that never leaves. In place of the blossom branches.",
        "Weakest: a blade crossing in front covers a strip of the body (12% of the figure at most); the blades do not turn as they go round, they slide."),
    "trail-molten-prints": ("sh4_trail_molten", "Shop footprints: molten rock",
        "FOOTPRINTS: where each foot comes down the ground cracks open, a ragged patch of dark rock split by white-hot cracks with sparks; behind him the cracks redden and go out, and the patch cools to black crust that breaks up and is gone. In place of the ink prints.",
        "Weakest: the cooled black patches will be hard to see on dark ground; the two feet's crack patterns repeat."),
}


MORE = {
    "levelup-spire": ("sh4_lvl_spire", "Shop level-up: the Spire rises",
        "Plays once when you gain a level: a tall tower of pale blue light climbs out of the ground behind you, four storeys narrowing to a pointed roof; its windows light gold storey by storey from the ground up, as floors are climbed; when the top one lights a beacon flares at the roof's point; then the tower lets go from the ground upward and is gone. About 2.7 seconds. It stands behind the player and covers none of them.",
        "Weakest: it is about 96 pixels tall, three tiles, so it will stand over whatever is north of the player for those seconds; its walls are every other pixel, which reads as light on grey but has not been seen on grass; it rises a little to the player's rear, not dead centre."),
    "finisher-hawk": ("sh4_fin_hawk", "Shop finisher: the hawk's stoop",
        "A hawk of gold light drops out of the sky in a folded dive, throws its wings wide and strikes the monster with its talons; the monster falls and its body stays; the hawk beats once, climbs away off the picture, and a few gold feathers rock down onto the body and fade. Staged on our Gate Hound and its own body.",
        "Weakest: folded in the dive it reads as a dart more than a bird until the wings open; the feathers are small; the streaks behind the dive barely show."),
}

SMALL = {
    "small-gravestones": ("sh4_small_graves", "Shop memorials: three gravestones and the candle ring",
        "Three gravestones at item size, each a slab on a plinth with a stepped spire for a head: weathered granite (its point broken off, cracked, mossed), black marble (polished, a streak of light sliding down it, silver letters), white stone with a gilt cap and gilt letters that glint. And a ring of nine candles of three heights round the stone's foot, each flame flickering on its own beat; shown alone and round the white stone.",
        "Laid beside Tibia's own at game size (picture kept on this PC only): Tibia's grave stones are flat slabs lying on the ground or leaning plaques, and its candles stand in candlesticks and candelabra; ours are upright stones with a spire head and bare candles in a ring, so none can be taken for Tibia's. Weakest: the granite one's spire is the broken one, so it is the plainest; drawn by hand at 32 x 32, not through the item model pipeline."),
    "small-fishing": ("sh4_small_fishing", "Shop fishing looks: two rods and two bobbers",
        "Both rods redrawn as fishing rods: a wrapped grip, a reel under the shaft, a shaft thinning to a tip that bends under the line, and a line hanging from the tip with a hook, swaying. Glowing: a pale rod, its line and hook made of light, a pulse running up the shaft. Carved: dark wood cut in a spiral, a plain fish's head for a butt, a bone reel and hook, no spikes. Bobbers as before: a tiny lantern afloat, and a star afloat with sparks dropping onto it.",
        "Laid beside Tibia's four fishing rods at game size (picture kept on this PC only): Tibia's lie tip low right with a line curled in loops; ours lie tip high right, bent, with the line hanging straight to a hook. Weakest: at game size the carved rod's fish head and spiral are a few pixels and read only as a dark rod with a pale reel; drawn by hand, not through the item model pipeline."),
    "small-chat-emblems": ("sh4_small_emblems", "Shop chat emblems: lantern, sword, tower, star",
        "Four pictures of 12 x 12 pixels to stand beside a name in chat: a lit lantern, a sword, a tower with a red roof and a lit window, a gold star.",
        "Weakest: the tower is the hardest to read at true size; they are still pictures and have not been seen beside real chat text."),
    "small-title-frames": ("sh4_small_frames", "Shop title frames: gilt, silver, ivy",
        "Three borders round a chosen title, 100 x 21 pixels, shown round a sample word: gilt (a doubled gold line, lozenge corners, a red stone at the head), silver (steel bars with pointed ends and rivets), ivy (a winding vine in leaf).",
        "The ivy now winds outward only and its leaves lie along the vine, so nothing touches the word (the check counts frame pixels within one pixel of the word: silver 0, ivy 0, gilt 1, the foot of its red stone, which is cleared). Weakest: drawn at one width, so a longer or shorter title needs the middle stretched or repeated at install; the sample word is in a plain stand-in font, not the game's."),
}


def small():
    for key, (folder, title, idea, weak) in SMALL.items():
        d = OUT / folder
        checks = (d / "checks.txt").read_text(encoding="utf8").strip().replace("\n", "; ")
        pics = [f"art/shopfx/out/{folder}/{n}" for n in ("film.png", "sheet.png") if (d / n).exists()]
        it = {"id": "sh4-" + key, "title": title, "kind": "art", "date": "2026-12-27", "status": "open",
              "ask": f"{idea} Shown at game size on grey and on dark ground, then enlarged. {MODEL}",
              "recommend": f"{weak} Checks run (art/shopfx/small.py): {checks}.", "old": [], "new": [], "pictures": pics}
        (ROOT / "approvals" / "items" / f"sh4-{key}.json").write_text(json.dumps(it, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
        print("held:", it["id"])


def more():
    for key, (folder, title, idea, weak) in MORE.items():
        d = OUT / folder
        checks = (d / "checks.txt").read_text(encoding="utf8").strip().replace("\n", "; ")
        it = {"id": "sh4-" + key, "title": title, "kind": "art", "date": "2026-12-27", "status": "held",
              "ask": f"{idea} Shown facing east only, at game size on grey and on dark ground, then three times the size. {MODEL} Not seen in the game: no client was opened.",
              "recommend": f"{weak} Checks run (art/shopfx/kit.py): {checks}.", "old": [], "new": [],
              "pictures": [f"art/shopfx/out/{folder}/film.png", f"art/shopfx/out/{folder}/sheet.png"]}
        (ROOT / "approvals" / "items" / f"sh4-{key}.json").write_text(json.dumps(it, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
        print("held:", it["id"])


def main():
    small()
    more()
    for key, (folder, title, idea, weak) in ITEMS.items():
        d = OUT / folder
        if key in DROPPED:
            p_ = ROOT / "approvals" / "items" / f"sh4-{key}.json"
            it = json.loads(p_.read_text(encoding="utf8"))
            if not it["recommend"].startswith("Dropped"):
                it["recommend"] = "Dropped by the lead, 2026-12-27; never shown to Jay. " + it["recommend"]
            it["status"] = "held"
            it["pictures"] = []                                    # its pictures were taken out of the repo
            p_.write_text(json.dumps(it, indent=2, ensure_ascii=False) + "\n", encoding="utf8")
            continue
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
