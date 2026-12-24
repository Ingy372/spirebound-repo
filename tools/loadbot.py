#!/usr/bin/env python3
"""A very light game client for load tests (roadmap 9.2, N2): logs characters in over the real game protocol (15.11,
the same handshake as OTClient) and keeps them connected. It does not draw or read the game: the server-side brain
(server/data-spirebound/scripts/spirebound/dev_loadbot.lua, test servers only) does the hunting. One process holds
hundreds of connections; tools/loadtest.py drives it.

    python3 tools/loadbot.py HOST PORT NAME:TOKEN [NAME:TOKEN ...]     (log some characters in, stay until Ctrl+C)

The session TOKEN is one whose SHA-256 is in account_sessions (tools/loadtest.py makes them in the test database).
Protocol notes (Canary v3.6.1, src/server/network/protocol/*.cpp):
  * every packet: u16 size in 8-byte blocks, u32 sequence number, then the body (XTEA after login);
  * the server opens with a challenge (timestamp + random byte) that the login packet must echo;
  * the login packet carries an RSA block with our XTEA key, the session token and the character name;
  * incoming packets are never decrypted after the first few (saves CPU), unless a "listen" step asks (NR15): the
    client answers pings blindly.
"""
from __future__ import annotations

import asyncio
import os
import random
import struct
import sys
import time
import zlib
from pathlib import Path

# Canary's built-in RSA key (src/security/rsa.cpp), used when the server has no key.pem (test copies)
P = 14299623962416399520070177382898895550795403345466153217470516082934737582776038882967213386204600674145392845853859217990626450972452084065728686565928113
Q = 7630979195970404721891201847792002125535401292779123937207447574596692788513647179235335529307251350570728407373705564708871762033017096809910315212884101
N = P * Q
E = 65537
VERSION = 1511
OS_OTCLIENT_LINUX = 10
DELTA = 0x9E3779B9
MASK = 0xFFFFFFFF


def xtea(data: bytes, key, encrypt: bool) -> bytes:
    out = bytearray()
    for i in range(0, len(data), 8):
        v0, v1 = struct.unpack_from("<II", data, i)
        if encrypt:
            s = 0
            for _ in range(32):
                v0 = (v0 + ((((v1 << 4) ^ (v1 >> 5)) + v1) ^ (s + key[s & 3]))) & MASK
                s = (s + DELTA) & MASK
                v1 = (v1 + ((((v0 << 4) ^ (v0 >> 5)) + v0) ^ (s + key[(s >> 11) & 3]))) & MASK
        else:
            s = (DELTA * 32) & MASK
            for _ in range(32):
                v1 = (v1 - ((((v0 << 4) ^ (v0 >> 5)) + v0) ^ (s + key[(s >> 11) & 3]))) & MASK
                s = (s - DELTA) & MASK
                v0 = (v0 - ((((v1 << 4) ^ (v1 >> 5)) + v1) ^ (s + key[s & 3]))) & MASK
        out += struct.pack("<II", v0, v1)
    return bytes(out)


def string(s: str) -> bytes:
    b = s.encode("latin-1")
    return struct.pack("<H", len(b)) + b


def adler32(b: bytes) -> int:
    return zlib.adler32(b) & MASK


class Bot:
    def __init__(self, name, token, host, port, stats, script=None):
        """script: optional list of (seconds to wait, "say" or "npc", text) played after login (NPC talk after "hi"
        goes to the NPCs channel, as the real client does)."""
        self.name, self.token, self.host, self.port, self.stats = name, token, host, port, stats
        self.script = script or []
        self.key = [random.getrandbits(32) for _ in range(4)]
        self.seq = 0
        self.state = "new"
        self.error = ""
        self.writer = None
        self.listen = None                        # NR15: (file, words) once a "listen" step has run

    def frame(self, body: bytes, checksum: int) -> bytes:
        return struct.pack("<HI", (len(body)) // 8, checksum) + body

    def say(self, text, npc=False):
        self.send(b"\x96" + bytes([12 if npc else 1]) + string(text))   # 1 = say, 12 = to the NPC (NPCs channel)

    def send(self, payload: bytes):
        pad = 8 - (len(payload) % 8) - 1
        body = bytes([pad]) + payload + b"\x33" * pad
        enc = xtea(body, self.key, True)
        self.seq = (self.seq + 1) & 0x7FFFFFFF
        self.writer.write(self.frame(enc, self.seq))

    async def read_packet(self, reader):
        h = await reader.readexactly(2)
        size = struct.unpack("<H", h)[0] * 8 + 4
        return await reader.readexactly(size)

    def decode(self, raw: bytes) -> bytes:
        """Decrypt (and inflate) one server packet; only used for the first few, to see the login result."""
        flag = struct.unpack_from("<I", raw)[0]
        body = xtea(raw[4:], self.key, False)
        pad = body[0]
        data = body[1:len(body) - pad]
        if flag & 0x80000000:
            data = zlib.decompressobj(-15).decompress(data)
        return data

    async def run(self, stay: float):
        try:
            reader, self.writer = await asyncio.wait_for(asyncio.open_connection(self.host, self.port), 15)
            raw = await asyncio.wait_for(self.read_packet(reader), 15)
            # challenge: [u32 checksum][u8 pad=1][0x1F][u32 timestamp][u8 random][pad]
            if raw[5] != 0x1F:
                raise RuntimeError("no login challenge (got 0x%02x)" % raw[5])
            ts, rnd = struct.unpack_from("<IB", raw, 6)
            rsa = (b"\x00" + struct.pack("<4I", *self.key) + b"\x00" + string(self.token) + string(self.name)
                   + struct.pack("<IB", ts, rnd))
            rsa += bytes(128 - len(rsa))
            rsa = pow(int.from_bytes(rsa, "big"), E, N).to_bytes(128, "big")
            head = (struct.pack("<HHI", OS_OTCLIENT_LINUX, VERSION, VERSION) + string("15.11.loadbot")
                    + string("loadbot") + b"\x00")
            body = b"\x00\x0a" + head + rsa      # [pad byte][protocol id 0x0A], both skipped by the server
            body += bytes((8 - len(body) % 8) % 8)
            self.writer.write(self.frame(body, adler32(body)))
            await self.writer.drain()
            # the first packets tell us whether the login worked
            for _ in range(4):
                data = self.decode(await asyncio.wait_for(self.read_packet(reader), 20))
                if not data:
                    continue
                op = data[0]
                if op == 0x14:                    # login refused, with a message
                    n = struct.unpack_from("<H", data, 1)[0]
                    raise RuntimeError("refused: " + data[3:3 + n].decode("latin-1", "replace"))
                if op == 0x16:                    # waiting list
                    raise RuntimeError("waiting list")
                if op in (0x0A, 0x17, 0x0F, 0x64, 0x6A, 0x1F):
                    self.state = "online"
                    break
            if self.state != "online":
                self.state = "online"             # no refusal: assume we're in (packets are bundled)
            self.stats["online"] += 1

            async def drain_incoming():           # read and drop everything (never cut a packet in half)
                while True:
                    raw = await self.read_packet(reader)
                    self.stats["bytes"] += len(raw) + 2
                    if self.listen:               # NR15: decrypt and note each packet that carries the words listened for
                        path, needle = self.listen
                        try:
                            data = self.decode(raw)
                        except Exception:         # noqa: BLE001  (a packet we cannot read is simply not noted)
                            continue
                        at = data.find(needle)
                        if at >= 0:
                            with open(path, "a") as f:
                                f.write("%d %s\n" % (at, data.hex()))

            drainer = asyncio.create_task(drain_incoming())
            try:
                for wait, kind, text in self.script:
                    # answer the server's pings while the script runs, as a real client does: after 7 s without an
                    # answer the engine drops the character's attack target (found 2026-12-06: QA17's spar dealt 0)
                    end_wait = time.time() + wait
                    while time.time() < end_wait:
                        await asyncio.sleep(min(2.0, end_wait - time.time()))
                        self.send(b"\x1e")
                        await self.writer.drain()
                    if drainer.done():
                        drainer.result()
                    if kind == "walkfile":            # walk the steps the server wrote into this file (n/e/s/w), one
                        try:                          # every "pace" seconds: "file" or "file pace" (HL6)
                            fname, *pace = text.split()
                            letters = Path(fname).read_text().strip()
                        except (OSError, ValueError):
                            letters, pace = "", []
                        gap = float(pace[0]) if pace else 0.6
                        for i, ch in enumerate(letters):
                            if ch in "nesw":
                                self.send(bytes([{"n": 0x65, "e": 0x66, "s": 0x67, "w": 0x68}[ch]]))
                                await self.writer.drain()
                                await asyncio.sleep(gap)
                                if i % 3 == 2:
                                    self.send(b"")
                        continue
                    if kind in ("usefile", "usewithfile"):   # the same, with the line the server wrote into this file (HL5)
                        try:
                            text = Path(text).read_text().strip()
                        except OSError:
                            text = ""
                        kind = "use" if kind == "usefile" else "usewith"
                        if len(text.split()) not in ((5,) if kind == "use" else (8, 10)):   # the server wrote nothing
                            continue
                    if kind == "useoncfile":          # HL10: use an item on a creature, "x y z itemid stackpos creatureid"
                        try:                          # from the file the server wrote (as a crosshair on a creature does)
                            v = [int(x) for x in Path(text).read_text().split()]
                        except (OSError, ValueError):
                            v = []
                        if len(v) == 6:
                            self.send(bytes([0x84]) + struct.pack("<HHBHBI", *v))
                            await self.writer.drain()
                        continue
                    if kind == "rawfile":             # HL10: send the packet body the server wrote into this file (hex)
                        try:
                            body = bytes.fromhex(Path(text).read_text().strip())
                        except (OSError, ValueError):
                            body = b""
                        if body:
                            self.send(body)
                            await self.writer.drain()
                        continue
                    if kind == "listen":              # NR15: "file words": from now on, every packet that carries these
                        path, words = text.split(" ", 1)   # words goes into the file as "offset hex" (one per line)
                        self.listen = (path, words.encode("latin-1"))
                        continue
                    if kind == "logout":              # KL1: log out as a player does, and stay on the line until the server
                        self.send(b"\x14")            # has read it (closing at once loses the packet: the character then
                        await self.writer.drain()     # stands in the game with no client)
                        await asyncio.sleep(1.5)
                        return
                    if kind == "mount":               # HL10: the mount key: "1" to get on, "0" to get off
                        self.send(bytes([0xD4, int(text)]))
                        await self.writer.drain()
                        continue
                    if kind == "use":                 # use the item at "x y z itemid stackpos" (as a right click does)
                        x, y, z, iid, stack = (int(v) for v in text.split())
                        self.send(bytes([0x82]) + struct.pack("<HHBHBB", x, y, z, iid, stack, 0))
                    elif kind == "usewith":           # use an item lying at one place on another: "fx fy fz itemid stackpos tx ty tz"
                        v = [int(x) for x in text.split()]  # (+ " targetid targetstackpos" to aim at an item, not the ground)
                        fx, fy, fz, iid, fs, tx, ty, tz = v[:8]
                        tid, ts = (v[8], v[9]) if len(v) >= 10 else (0, 0)
                        self.send(bytes([0x83]) + struct.pack("<HHBHB", fx, fy, fz, iid, fs)
                                  + struct.pack("<HHBHB", tx, ty, tz, tid, ts))
                    elif kind == "buy":               # buy from the open NPC trade window: "itemid amount"
                        iid, amount = (int(v) for v in text.split())
                        self.send(bytes([0x7A]) + struct.pack("<HBHBB", iid, 1, amount, 0, 0))
                    elif kind == "npcsell":           # sell to the open NPC trade window: "itemid amount" (OTClient sendSellItem)
                        iid, amount = (int(v) for v in text.split())
                        self.send(bytes([0x7B]) + struct.pack("<HBHB", iid, 0, amount, 1))
                    elif kind == "modal":             # answer a menu window: "windowid button choice"
                        wid, button, choice = (int(v) for v in text.split())
                        self.send(bytes([0xF9]) + struct.pack("<IBB", wid, button, choice))
                    elif kind == "move":              # move an item (as a drag does): "fx fy fz itemid stackpos tx ty tz count"
                        fx, fy, fz, iid, fs, tx, ty, tz, n = (int(v) for v in text.split())   # a worn slot is 65535 slot 0
                        self.send(bytes([0x78]) + struct.pack("<HHBHB", fx, fy, fz, iid, fs) + struct.pack("<HHBB", tx, ty, tz, n))
                    elif kind == "wrap":              # wrap or unwrap furniture (the client's Wrap/Unwrap): "x y z itemid stackpos"
                        x, y, z, iid, stack = (int(v) for v in text.split())   # (HB18)
                        self.send(bytes([0x8B]) + struct.pack("<HHBHB", x, y, z, iid, stack))
                    elif kind == "trade":             # offer an item to a player: "x y z itemid stackpos playerid"
                        x, y, z, iid, stack, pid = (int(v) for v in text.split())
                        self.send(bytes([0x7D]) + struct.pack("<HHBHBI", x, y, z, iid, stack, pid))
                    elif kind == "sell":              # a market sell offer: "itemid tier amount price" (tier only for classified items, -1 = none)
                        iid, tier, amount, price = (int(v) for v in text.split())
                        self.send(bytes([0xF6, 1]) + struct.pack("<H", iid) + (bytes([tier]) if tier >= 0 else b"")
                                  + struct.pack("<HQB", amount, price, 0))
                    elif kind == "walk":              # one step: "n", "e", "s" or "w" (as an arrow key does)
                        self.send(bytes([{"n": 0x65, "e": 0x66, "s": 0x67, "w": 0x68}[text.strip()]]))
                    elif kind == "accept":            # accept the open trade
                        self.send(b"\x7f")
                    elif kind == "invite":            # invite a player into your party: "playerid"
                        self.send(bytes([0xA3]) + struct.pack("<I", int(text)))
                    elif kind == "join":              # join the party of the player who invited you: "leaderid"
                        self.send(bytes([0xA4]) + struct.pack("<I", int(text)))
                    elif kind == "attack":            # attack a creature by its id: "creatureid"
                        self.send(bytes([0xA1]) + struct.pack("<II", int(text), int(text)))
                    elif kind == "attackfile":        # attack the creature whose id the server wrote into this file
                        try:
                            cid = int(Path(text).read_text().strip())
                        except (OSError, ValueError):
                            cid = 0
                        if cid:
                            self.send(bytes([0xA1]) + struct.pack("<II", cid, cid))
                    elif kind == "redfist":           # offensive, stand, secure mode off, PvP mode red fist (attacks anyone)
                        self.send(bytes([0xA0, 1, 0, 0, 3]))
                    elif kind == "chase":             # offensive, CHASE (follow the target, as a melee fighter does), secure
                        self.send(bytes([0xA0, 1, 1, 1, 0]))   # mode on, pvp mode dove (FB1: a boss that moves)
                    elif kind == "redchase":          # offensive, CHASE, secure mode off, red fist: follow and hit any player
                        self.send(bytes([0xA0, 1, 1, 0, 3]))   # (J9: the Quick Last Man Standing's arena fight)
                    elif kind == "unsecure":           # fight modes: offensive, stand, secure mode OFF (may attack
                        self.send(bytes([0xA0, 1, 0, 0, 0]))   # unmarked players), pvp mode dove
                    else:
                        self.say(text, npc=(kind == "npc"))
                    await self.writer.drain()
                end = time.time() + stay
                while time.time() < end:
                    if drainer.done():
                        drainer.result()          # raises the reason the connection closed
                    self.send(b"\x1e")            # ping (Game::playerReceivePing): without one every 10 s the server
                    await self.writer.drain()     # drops your target, and after 60 s out of a fight logs you out
                    await asyncio.sleep(4)
                self.send(b"\x14")                # log out
                await self.writer.drain()
                self.state = "done"
            finally:
                drainer.cancel()
        except (asyncio.IncompleteReadError, ConnectionError) as e:
            self.state, self.error = "dropped", repr(e)
        except Exception as e:                    # noqa: BLE001  a load test reports every failure and carries on
            self.state, self.error = "failed", str(e)
        finally:
            if self.state in ("dropped", "failed"):
                self.stats["failed"] += 1
                self.stats["errors"].append(f"{self.name}: {self.error}")
            if self.writer:
                self.writer.close()


async def swarm(host, port, logins, stay, gap=0.6, stats=None):   # see Ban::acceptConnection: >5 connects 0.5 s apart = blocked
    stats = stats if stats is not None else {"online": 0, "failed": 0, "bytes": 0, "errors": []}
    tasks = []
    for name, token in logins:
        tasks.append(asyncio.create_task(Bot(name, token, host, port, stats).run(stay)))
        await asyncio.sleep(gap)
    await asyncio.gather(*tasks)
    return stats


def main():
    if len(sys.argv) < 4:
        print(__doc__)
        sys.exit(1)
    host, port = sys.argv[1], int(sys.argv[2])
    logins = [a.split(":", 1) for a in sys.argv[3:]]
    stats = asyncio.run(swarm(host, port, logins, float(os.environ.get("LOADBOT_STAY", "60"))))
    print(stats)


if __name__ == "__main__":
    main()
