#!/usr/bin/env python3
"""Bad-packet test (CR5 open item O1): throw malformed network packets at a TEST server and check it stays up.

    python3 tools/fuzz_packets.py --host 127.0.0.1 --login 7371 --game 7372 [--rounds 400] [--seed 1]

Never point this at Jay's live server or the night server. It sends junk the way an attacker would without a game
client: random bytes, lying length headers, half packets, packets that look like a login or game hello and then turn
to garbage, status requests with garbage after them, connections that send one byte and stall, and quick bursts of
connect-and-drop. After every batch it checks the server still answers a status request. Exit code 0 = the server
survived everything, 1 = it stopped answering (the batch that did it is printed).
"""
import argparse
import random
import socket
import struct
import sys
import time


def send(host, port, data, read=False, timeout=1.5, close_early=False):
    try:
        with socket.create_connection((host, port), timeout=timeout) as s:
            if read:
                try:
                    s.recv(256)          # the game server greets first (a challenge); take it, then misbehave
                except OSError:
                    pass
            if close_early:
                s.sendall(data[:1])
                return True
            s.sendall(data)
            try:
                s.recv(512)
            except OSError:
                pass
        return True
    except OSError:
        return False


def greets(host, port):
    """The game port greets every new connection first (a challenge packet)."""
    try:
        with socket.create_connection((host, port), timeout=3) as s:
            return bool(s.recv(64))
    except OSError:
        return False


def status_ok(host, port, game=None):
    """The server still answers: the game port greets, or a real status request ("info") is answered (the status
    service also turns away an address that asks too often, so it is tried for a while)."""
    body = b"\xff\xff" + b"info"
    for _ in range(45):  # the engine blocks an address for a few seconds after a burst of connections: wait it out
        if game and greets(host, game):
            return True
        try:
            with socket.create_connection((host, port), timeout=2) as s:
                s.sendall(struct.pack("<H", len(body)) + body)
                if s.recv(64):
                    return True
        except OSError:
            pass
        time.sleep(1)
    return False


def cases(rng):
    """(name, port-kind, bytes, read-first, close-early) for one batch."""
    out = []
    for _ in range(6):
        n = rng.choice([1, 2, 3, 7, 64, 255, 1024, 4096, 20000])
        out.append(("random bytes", rng.choice(["login", "game"]), bytes(rng.getrandbits(8) for _ in range(n)), False, False))
    for claimed in (0, 1, 2, 3, 0xFFFF, 0x8000):
        body = bytes(rng.getrandbits(8) for _ in range(rng.choice([0, 1, 5, 40])))
        out.append((f"length says {claimed}", rng.choice(["login", "game"]), struct.pack("<H", claimed) + body, False, False))
    for proto in (0x01, 0x0A, 0xFF, 0x00, 0x7F):
        junk = bytes(rng.getrandbits(8) for _ in range(rng.choice([4, 20, 133, 300])))
        body = struct.pack("<I", rng.getrandbits(32)) + bytes([proto]) + junk
        out.append((f"hello {proto:#04x} then junk", rng.choice(["login", "game"]), struct.pack("<H", len(body)) + body, True, False))
    status_junk = b"\xff" + bytes(rng.getrandbits(8) for _ in range(rng.choice([0, 1, 30, 600])))
    out.append(("status + junk", "login", struct.pack("<H", len(status_junk)) + status_junk, False, False))
    out.append(("status 'info' with a lying length", "login", struct.pack("<H", 4000) + b"\xff\xffinfo", False, False))
    out.append(("one byte then gone", rng.choice(["login", "game"]), b"\x10\x00\x0a", True, True))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--login", type=int, default=7371)
    ap.add_argument("--game", type=int, default=7372)
    ap.add_argument("--rounds", type=int, default=40)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args()
    if a.login in (7171, 7571) or a.game in (7172, 7572):
        sys.exit("refused: those are the live and night servers' ports")
    rng = random.Random(a.seed)
    if not status_ok(a.host, a.login, a.game):
        sys.exit(f"no server answering on {a.host}:{a.login}")
    sent = 0
    for r in range(a.rounds):
        batch = cases(rng)
        for name, kind, data, read, early in batch:
            send(a.host, a.login if kind == "login" else a.game, data, read=read, close_early=early)
            sent += 1
        for _ in range(10):  # a quick burst of connect-and-drop
            try:
                socket.create_connection((a.host, rng.choice([a.login, a.game])), timeout=1).close()
            except OSError:
                pass
        if not status_ok(a.host, a.login, a.game):
            print(f"FAIL: the server stopped answering after round {r + 1} ({sent} bad packets). Last batch: "
                  + ", ".join(n for n, *_ in batch))
            return 1
    print(f"fuzz: OK, {sent} malformed packets in {a.rounds} rounds, the server still answers")
    return 0


if __name__ == "__main__":
    sys.exit(main())
