#!/usr/bin/env python3
"""Silly skin 1: the Rubber Duck Suit (Spire Shop). East, standing, in its live motion.

The joke covers the face: the wearer is inside a bath duck as tall as a person. A round head with a fat orange bill,
a round body, a tail flicked up behind, two orange feet. It squeaks: every beat the body squashes a pixel and the
head sinks into it, the bill pops open, and the tail flicks.

  python art/shopskins/duck.py      # -> art/shopskins/out/rubber_duck/
"""
from kit import Fig, write

YEL = [(140, 90, 14), (184, 126, 18), (224, 166, 26), (248, 200, 40), (255, 226, 84), (255, 244, 150), (255, 253, 224)]
ORA = [(140, 52, 12), (190, 84, 18), (230, 120, 26), (250, 156, 46), (255, 196, 96)]
CAP = [(170, 178, 196), (214, 220, 232), (246, 248, 252)]
NAVY = [(22, 40, 96), (40, 70, 150)]
SQUASH = (0, 0, 1, 2, 1, 0, 0, 0)          # the squeak: the body squashes and springs back
BILL = (0, 0, 0, 1, 2, 1, 0, 0)            # the bill pops open as the air goes out
TAIL = (0, 1, 0, -1, 0, 1, 0, 0)


def rubber(cu, cv, ru, rv):
    """moulded rubber: smooth steps of yellow from the lit upper left to a deep orange-brown underside, one hard
    white shine where the light strikes, and a thin warm bounce of light along the very bottom"""
    def col(u, v, t):
        x, y = (u - cu) / ru, (v - cv) / rv
        i = 1 + min(4, int(t * 5.2))
        if (x + 0.38) ** 2 * 5 + (y + 0.46) ** 2 * 9 < 0.55:
            return YEL[6]                                              # the shine
        if (x + 0.38) ** 2 * 5 + (y + 0.46) ** 2 * 9 < 1.1:
            return YEL[5]
        if y > 0.78 and x < 0.5:
            i = max(i, 2)                                              # the bounce off the floor
        if x * x + y * y > 0.80 and (x + y) > 0.5:
            i = 0                                                      # the deep turn on the shaded side
        return YEL[i]
    return col


def frame(i):
    s, b, t = SQUASH[i], BILL[i], TAIL[i]
    f = Fig()
    f.box(-2.6, 33.5, -0.6, 35.6, ORA[:2], group="farleg")                                             # the far leg and foot, a pixel higher and a step ahead
    f.poly([(-3.5, 35.4), (1.0, 34.9), (4.2, 35.6), (4.2, 36.6), (-3.5, 36.6)], ORA[:3], group="farfoot")
    f.box(0.4, 34, 2.6, 36.6, ORA[1:4], group="leg")
    f.poly([(-1.5, 36.4), (3.0, 35.6), (7.4, 36.4), (7.4, 37.8), (-1.5, 37.8)], ORA[1:], group="feet")   # the near foot: webbed, flat on the ground, toes east
    for q in (2.2, 4.8):                                                                               # the webbing between three toes
        f.dot(q, 37.2, ORA[0])
        f.dot(q + 0.9, 36.4, ORA[0])
    f.poly([(-9, 22 + s), (-13.5, 14.5 + s - t), (-10.5, 13.5 + s - t), (-6, 19 + s)], YEL, group="body", col=rubber(-10, 18 + s, 4, 5))   # the tail, flicked up behind
    f.ell(0, 25 + s, 10.5 + s * 0.6, 10.5 - s, YEL, group="body", col=rubber(0, 25 + s, 10.5 + s * 0.6, 10.5 - s))
    wing = [(-7.5, 22.5), (-3, 20.4), (2.5, 21.2), (5.4, 24), (3.5, 27.6), (-1, 29.4), (-5.5, 28.6), (-8.2, 26)]
    def feather(u, v, t):                                                                              # the moulded wing: three feather grooves, a lit upper edge
        k = v - s - 0.35 * u
        if abs(k - 23.2) < 0.5 or abs(k - 25.6) < 0.5 or abs(k - 28.0) < 0.5:
            return YEL[1]
        return YEL[4] if t > 0.72 else YEL[3] if t > 0.4 else YEL[2]
    f.poly([(u, v + s) for u, v in wing], YEL[1:5], group="wing", col=feather)
    hv = 9.5 + s * 1.5
    f.ell(1.5, hv, 7.4, 7.2, YEL, group="head", col=rubber(1.5, hv, 7.4, 7.2))
    f.ell(1.5, hv + 6.6, 5.6, 1.1, [YEL[1], YEL[2]], group="neckline", flat=True)                      # the moulded crease where head meets body
    if b:                                                                                              # inside the open bill
        f.poly([(7, hv + 0.8), (13.5, hv + 0.6), (13.5, hv + 2.4 + b), (7, hv + 2.8)], [(96, 20, 20), (150, 36, 30)], group="mouth", flat=True)
        f.dot(10, hv + 1.8 + b * 0.5, (230, 100, 110))
    f.poly([(6.6, hv - 2.2), (11, hv - 2.0 - b * 0.5), (14.6, hv - 0.9 - b * 0.5), (16, hv + 0.4 - b * 0.5), (15.2, hv + 1.6 - b * 0.5), (6.6, hv + 1.6)], ORA[1:], group="bill")   # the upper bill, pointing east
    for q in range(4):
        f.dot(8.5 + q * 1.4, hv - 1.4 - b * 0.5 * (q / 3.0), ORA[4])                                    # its shine
    f.dot(13.2, hv - 0.4 - b * 0.5, ORA[0])                                                            # a nostril
    f.poly([(6.6, hv + 1.9 + b * 0.3), (14.2, hv + 1.9 + b), (14.2, hv + 3.1 + b), (6.6, hv + 3.5)], ORA[:3], group="bill2")
    for du, dv, c in ((3.0, -3.2, (20, 16, 20)), (4.2, -3.2, (20, 16, 20)), (5.2, -3.2, (20, 16, 20)), (3.0, -2.0, (20, 16, 20)), (4.2, -2.0, (20, 16, 20)), (5.2, -2.0, (20, 16, 20)),
                      (3.0, -1.0, (20, 16, 20)), (4.2, -1.0, (20, 16, 20)), (5.2, -1.0, (60, 40, 20)), (3.2, -3.2, (255, 255, 255)), (4.2, -2.0, (120, 150, 220)),
                      (2.4, -4.4, YEL[1]), (3.6, -4.8, YEL[1]), (4.8, -4.8, YEL[1])):
        f.dot(du, hv + dv, c)                                                                          # the eye: black, a white glint, a blue gleam, a painted brow
    f.ell(-0.5, hv - 6.6, 5.4, 1.5, CAP, group="capbrim")                                              # the prop: a little sailor's cap, pushed back
    f.poly([(-4.6, hv - 7.0), (-3.6, hv - 10.2), (2.6, hv - 10.6), (3.6, hv - 7.0)], CAP, group="cap")
    f.poly([(-4.4, hv - 7.8), (3.5, hv - 7.8), (3.5, hv - 6.9), (-4.4, hv - 6.9)], NAVY, group="capband")
    f.dot(-5.2, hv - 8.2, NAVY[1])                                                                     # its ribbon ends, flicking with the tail
    f.dot(-6.2, hv - 7.6 - t * 0.6, NAVY[0])
    return f.render()


if __name__ == "__main__":
    write("rubber_duck", [frame(i) for i in range(8)], 120, "The Rubber Duck Suit: it squeaks. Grey ground, dark ground; game size, then 3x.")
