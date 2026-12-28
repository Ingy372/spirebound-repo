"""Our human heads (art/FACE_RULES.md). Every person wears one of them; they change only with Jay's word.
"noble": approved by Jay, 2026-12-27 ("this noble look is approved"), and frozen: facerules.py fails if a pixel changes.

Two drawings, east and north. South is east flipped corner to corner and west is north flipped the same way, made by
the computer (art/workbench/facerules.py `views`), never drawn. It began as the head Jay approved on 2026-12-07
(art/heads/library.py BASE: the round hair cap, the small lit face) and was changed only where the
face rules asked. Letters, one a pixel, on a 16 by 16 square:
  .  nothing     #  outline     1..5  hair, dark to light     a b c d  skin, dark to light     e  an eye
Check it with `python art/workbench/facerules.py check`; look at it with `python art/heads/face_sheet.py`.
"""
HEADS = {
  "noble": {
    "E": ["................",
          ".....####.......",
          "...##4555##.....",
          "..#55554433#....",
          ".#4555555443#...",
          ".#45554444cb#...",
          ".#55544333ceb#..",
          ".#5454344cddc#..",
          ".#4454344cddcb#.",
          ".#3344333ccdcb#.",
          "..#3432222becb#.",
          "...#332212bcb#..",
          "....##2111ab#...",
          "......######....",
          "................",
          "................"],
    "N": ["................",
          ".....####.......",
          "...##4555##.....",
          "..#55554433#....",
          ".#4555555443#...",
          ".#45554444332#..",
          ".#55544333222#..",
          ".#54543432221#..",
          ".#4454344321b#..",
          ".#3344333322a#..",
          "..#343222222#...",
          "...#3322122#....",
          "....##2111##....",
          "......####......",
          "................",
          "................"],
  },
}
FACE = HEADS["noble"]

OUTLINE = (30, 20, 17)
EYE = (20, 12, 10)
# skin, dark to light (a b c d)
SKIN = {"fair": [(150, 96, 58), (196, 140, 92), (228, 180, 128), (250, 214, 164)],
        "brown": [(98, 58, 34), (138, 90, 54), (172, 122, 78), (204, 156, 106)],
        "dark": [(64, 38, 26), (92, 58, 38), (120, 80, 52), (150, 106, 72)]}
# hair, dark to light (1..5)
HAIR = {"brown": [(56, 34, 21), (76, 48, 29), (116, 76, 46), (156, 104, 63), (176, 118, 72)],
        "black": [(10, 9, 12), (20, 18, 24), (32, 30, 38), (48, 46, 56), (66, 64, 78)],
        "fair": [(110, 72, 24), (150, 104, 38), (196, 148, 60), (228, 190, 96), (246, 220, 140)]}


def palette(skin="fair", hair="brown"):
    """Letter -> colour for one person."""
    p = {"#": OUTLINE, "e": EYE}
    p.update(zip("abcd", SKIN[skin]))
    p.update(zip("12345", HAIR[hair]))
    return p
