"""One day's AI spending, shared by everything that calls the model (the Arbiter's helper, "Ask the Arbiter" on the
wiki), so all of it counts against one daily cap. A small JSON file per PC: {"2026-12-22": {"arbiter": 0.12, "wiki":
0.03}}. Kept 40 days. The file is SPIRE_AI_SPEND_FILE (tools/run_server_wsl.sh sets it to the repository's
.local/ai_spend.json, so the copy the live server runs from and the repository share it), else .local/ai_spend.json.

    import ai_spend
    ai_spend.add("wiki", 0.0007)          # after a call
    ai_spend.total()                      # today's spending by everyone, in dollars
"""
from __future__ import annotations

import datetime as dt
import json
import os
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def path() -> Path:
    return Path(os.environ.get("SPIRE_AI_SPEND_FILE") or ROOT / ".local" / "ai_spend.json")


def _day(now: float | None) -> str:
    return dt.date.fromtimestamp(now if now is not None else time.time()).isoformat()


def _lock(f):
    try:
        import fcntl
        fcntl.flock(f.fileno(), fcntl.LOCK_EX)
    except (ImportError, OSError):
        pass   # Windows (tests only): one process at a time anyway


def _read(p: Path) -> dict:
    try:
        d = json.loads(p.read_text(encoding="utf-8"))
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def add(source: str, cost: float, now: float | None = None, file: Path | None = None) -> float:
    """Add one call's cost for a source; returns today's total."""
    p = Path(file) if file else path()
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p.with_suffix(".lock"), "a") as lk:
        _lock(lk)
        d = _read(p)
        today = _day(now)
        cut = _day((now or time.time()) - 40 * 86400)
        d = {k: v for k, v in d.items() if k >= cut}
        day = d.setdefault(today, {})
        day[source] = round(float(day.get(source, 0.0)) + float(cost or 0.0), 8)
        tmp = p.with_suffix(".tmp")
        tmp.write_text(json.dumps(d), encoding="utf-8")
        os.replace(tmp, p)
        return round(sum(day.values()), 8)


def total(now: float | None = None, file: Path | None = None) -> float:
    """Today's spending by every source."""
    return round(sum(float(v) for v in _read(Path(file) if file else path()).get(_day(now), {}).values()), 8)


def by_source(now: float | None = None, file: Path | None = None) -> dict:
    return dict(_read(Path(file) if file else path()).get(_day(now), {}))


def selftest() -> str:
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "s.json"
        t = 1_800_000_000
        assert total(t, f) == 0
        add("arbiter", 0.25, t, f)
        assert add("wiki", 0.10, t, f) == 0.35
        assert by_source(t, f) == {"arbiter": 0.25, "wiki": 0.1}
        assert total(t + 86400, f) == 0, "a new day starts at zero"
    return "ai_spend: shared daily tally"


if __name__ == "__main__":
    print(selftest())
