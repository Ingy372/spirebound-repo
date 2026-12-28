#!/usr/bin/env python3
"""Silly skin 1: the Rubber Duck Suit (Spire Shop). East, standing, in its live motion.

The joke covers the face: the wearer is inside a bath duck as tall as a person. A round head with a fat orange bill,
a round body, a tail flicked up behind, two orange feet. It squeaks: every beat the body squashes a pixel and the
head sinks into it, the bill pops open, and the tail flicks.

  python art/shopskins/duck.py      # -> art/shopskins/out/rubber_duck/
"""
from kit import Fig, write

YEL = [(176, 122, 20), (222, 164, 28), (250, 204, 44), (255, 228, 92), (255, 244, 160)]
ORA = [(170, 72, 16), (224, 112, 24), (250, 150, 40), (255, 186, 84)]
SQUASH = (0, 0, 1, 2, 1, 0, 0, 0)          # the squeak: the body squashes and springs back
BILL = (0, 0, 0, 1, 2, 1, 0, 0)            # the bill pops open as the air goes out
TAIL = (0, 1, 0, -1, 0, 1, 0, 0)


def frame(i):
    s, b, t = SQUASH[i], BILL[i], TAIL[i]
    f = Fig()
    for du in (-4, 4):                                             # feet
        f.ell(du + 2, 36.5, 3.6, 1.8, ORA, group="feet")
    f.poly([(-9, 22 + s), (-13, 15 + s - t), (-10.5, 14 + s - t), (-6, 19 + s)], YEL, group="body")   # the tail, flicked up behind
    f.ell(0, 25 + s, 10.5 + s * 0.6, 10.5 - s, YEL, group="body")
    f.ell(-2.5, 25 + s, 5.5, 3.6, [YEL[1], YEL[1], YEL[2]], group="body")                              # a little wing, a shade darker
    hv = 9.5 + s * 1.5
    f.ell(1.5, hv, 7.4, 7.2, YEL, group="head")
    # the bill: fat, and tilted down in the figure's own space so that it points east on the square
    f.poly([(6.5, hv - 2.5), (11, hv - 0.5 - b * 0.5), (15.5, hv + 3.5 - b * 0.5), (14.5, hv + 5 - b * 0.5), (7, hv + 2.2)], ORA, group="bill")
    f.poly([(6.5, hv + 2.6), (13.5, hv + 5.6 + b), (12.5, hv + 7 + b), (6, hv + 4.4)], [ORA[0], ORA[1], ORA[2]], group="bill2" if b else "bill")
    for du, dv, c in ((3.4, -2.6, (20, 16, 20)), (4.6, -2.6, (20, 16, 20)), (3.4, -1.4, (20, 16, 20)), (4.6, -1.4, (20, 16, 20)), (3.4, -2.8, (250, 250, 250))):
        f.dot(du, hv + dv, c)                                      # the eye: black with one light pixel
    return f.render()


if __name__ == "__main__":
    write("rubber_duck", [frame(i) for i in range(8)], 120, "The Rubber Duck Suit: it squeaks. Grey ground, dark ground; game size, then 3x.")
