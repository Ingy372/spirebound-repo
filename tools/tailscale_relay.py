"""Relay the game's ports from this PC's Tailscale address to the local server, without administrator rights.

Used when Open-Friend-Access's Windows port forwards are not listening (e.g. Tailscale was off when the PC started).
Run:  python tools/tailscale_relay.py   (finds the 100.x address itself; leave it running while friends play)
"""
import asyncio
import subprocess
import sys

PORTS = (8080, 7172, 8090)  # login/website, game, client download
TS = r"C:\Program Files\Tailscale\tailscale.exe"


async def pipe(reader, writer):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except (ConnectionError, OSError):
        pass
    finally:
        try:
            writer.close()
        except Exception:
            pass


def handler(port):
    async def handle(client_r, client_w):
        try:
            up_r, up_w = await asyncio.open_connection("127.0.0.1", port)
        except OSError:
            client_w.close()
            return
        await asyncio.gather(pipe(client_r, up_w), pipe(up_r, client_w))
    return handle


async def main():
    ip = sys.argv[1] if len(sys.argv) > 1 else subprocess.check_output([TS, "ip", "-4"], text=True).split()[0]
    servers = [await asyncio.start_server(handler(p), ip, p) for p in PORTS]
    print(f"tailscale_relay: forwarding {ip} ports {', '.join(map(str, PORTS))} to this PC", flush=True)
    await asyncio.gather(*(s.serve_forever() for s in servers))


if __name__ == "__main__":
    asyncio.run(main())
