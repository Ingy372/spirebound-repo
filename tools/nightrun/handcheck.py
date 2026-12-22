"""The testers' hands (client/modules/game_autopilot/hands.lua) checked with real lines planted (handcheck.lua),
through WSL's lua5.1, as night.py selftest's part: potion and spell refusals read only from the game's answer, and
weapons scored by their level (2026-12-22)."""
from __future__ import annotations

import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def wsl(p: Path) -> str:
    s = str(p.resolve()).replace("\\", "/")
    return "/mnt/" + s[0].lower() + s[2:]


def selftest() -> bool:
    env = dict(os.environ, MSYS_NO_PATHCONV="1")
    try:
        r = subprocess.run(["wsl", "-e", "lua5.1", wsl(ROOT / "tools/nightrun/handcheck.lua"),
                            wsl(ROOT / "client/modules/game_autopilot/hands.lua")],
                           capture_output=True, text=True, timeout=60, env=env)
    except (OSError, subprocess.TimeoutExpired) as e:
        print(f"nightrun handcheck: could not run lua5.1 through WSL ({e})")
        return False
    out = (r.stdout + r.stderr).strip()
    ok = r.returncode == 0 and out.endswith("handcheck ok")
    print("nightrun handcheck: " + ("ok" if ok else out[-800:]))
    return ok
