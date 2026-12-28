"""add.py <id> <folder under out> "<title>" "<what it is>" "<weakest>": one open approvals item for a piece in art/shopfx,
its film first, then its sheet, the checks' own lines in the text."""
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
iid, folder, title, idea, weak = sys.argv[1:6]
extra = sys.argv[6:]
d = Path(__file__).resolve().parent / "out" / folder
checks = (d / "checks.txt").read_text(encoding="utf8").strip().replace("\n", "; ") if (d / "checks.txt").exists() else "none"
cmd = [sys.executable, str(ROOT / "tools" / "approvals.py"), "add", "--kind", "art", "--id", iid, "--title", title,
       "--ask", idea + " Drawn by Claude Fable 5.2, our own design; Tibia's pictures were studied beside it on this PC and no pixel was taken. Not seen in the game.",
       "--recommend", weak + " Checks run: " + checks + "."]
for n in ("film.png", "sheet.png"):
    if (d / n).exists():
        cmd += ["--picture", f"art/shopfx/out/{folder}/{n}"]
for e in extra:
    cmd += ["--picture", e]
print(subprocess.run(cmd, capture_output=True, text=True).stdout.strip()[-200:])
