#!/usr/bin/env python3
"""Reads a written map (.otbm) back into the shape tools/mapgen.py's Map keeps: ground[(x, y, z)] = ground id and
items[(x, y, z)] = [(item id, attribute bytes), ...], top of the tile last.

Why (NR2, 2026-12-21): the night testers planned their walks on a map rebuilt from the map's Python sources
(tools/hunt_check.py build_map), while the night server loads the written server/data-spirebound/world/spirebound.otbm.
The rebuild leaves out what the full build adds (street lamps, Floor 2's herds, the floor links) and can differ from the
written file whenever sources change without a rebuild, so a tester could be sent to a tile the server has as a wall.
Reading the very file the server loads makes the two the same by construction.

    python3 tools/otbm_map.py [path.otbm]      prints how many tiles and items the file holds
"""
from __future__ import annotations

import struct
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "server" / "data-spirebound" / "world" / "spirebound.otbm"

NODE_START, NODE_END, ESCAPE = 0xFE, 0xFF, 0xFD
TILE_AREA, TILE, ITEM, HOUSE_TILE = 4, 5, 6, 14
ATTR_TILE_FLAGS, ATTR_ITEM = 3, 9


class MapView:
    """The parts of a Map the walk planner reads."""

    def __init__(self):
        self.ground: dict = {}
        self.items: dict = {}


def _nodes(data: bytes):
    """Yields (depth, type, props) for every node, in file order, without recursion (an 11 MB map is deep and wide)."""
    i, n, depth = 4, len(data), 0           # 4 bytes of file identifier ("OTBM" or zeros)
    stack = []                              # [type, props] of the open nodes
    while i < n:
        b = data[i]
        if b == NODE_START:
            if stack and stack[-1][1] is not None:
                yield depth, stack[-1][0], bytes(stack[-1][1])
                stack[-1][1] = None         # props end where the first child starts
            depth += 1
            stack.append([data[i + 1], bytearray()])
            i += 2
        elif b == NODE_END:
            typ, props = stack.pop()
            if props is not None:
                yield depth, typ, bytes(props)
            depth -= 1
            i += 1
        else:
            if b == ESCAPE:
                i += 1
                b = data[i]
            if stack and stack[-1][1] is not None:
                stack[-1][1].append(b)
            i += 1


def read(path=MAP) -> MapView:
    m = MapView()
    data = Path(path).read_bytes()
    area = (0, 0, 0)
    tile = None
    tile_depth = -1
    for depth, typ, props in _nodes(data):
        if typ == TILE_AREA:
            area = struct.unpack("<HHB", props[:5])
            tile = None
        elif typ in (TILE, HOUSE_TILE):
            x, y = props[0], props[1]
            tile = (area[0] + x, area[1] + y, area[2])
            tile_depth = depth
            k = 2 + (4 if typ == HOUSE_TILE else 0)
            while k < len(props):            # tile attributes: flags (4 bytes), an inline ground or item (2 bytes)
                a = props[k]
                if a == ATTR_TILE_FLAGS:
                    k += 5
                elif a == ATTR_ITEM:
                    iid = struct.unpack("<H", props[k + 1:k + 3])[0]
                    if tile in m.ground:     # a second inline item sits on the ground
                        m.items.setdefault(tile, []).append((iid, b""))
                    else:
                        m.ground[tile] = iid
                    k += 3
                else:
                    break
        elif typ == ITEM and tile is not None and depth == tile_depth + 1:
            m.items.setdefault(tile, []).append((struct.unpack("<H", props[:2])[0], props[2:]))
    return m


if __name__ == "__main__":
    mv = read(sys.argv[1] if len(sys.argv) > 1 else MAP)
    print(f"otbm_map: {len(mv.ground)} grounds, {sum(len(v) for v in mv.items.values())} items")
