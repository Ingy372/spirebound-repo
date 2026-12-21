#!/usr/bin/env python3
"""Copy the built server so the engine loads its scripts in alphabetical order on any Linux disk (boot test).

Canary loads every .lua file in the order the disk lists a folder's entries. On Jay's PC the server runs from the
Windows drive, which lists entries alphabetically (case ignored), and our scripts rely on that: a file read at load
time by a later one (tests/ reads globals made by evening.lua and npc_pick.lua, for example). A Linux disk (ext4 in the
cloud and on GitHub's runners) lists entries in a scrambled order, so the same build failed tests there that pass on the
PC (2026-12-21). A RAM disk (tmpfs) lists entries strictly by when they were made, newest first on today's kernels, so
this copies the build there entry by entry in the right order, checks the result, and prints the new folder.

    python3 tools/sorted_copy.py SRC DST     copy SRC into DST (DST is replaced), print DST, exit 1 if the order fails
    python3 tools/sorted_copy.py --selftest
"""
from __future__ import annotations

import os
import shutil
import sys
import tempfile
from pathlib import Path


def windows_order(names):
    """The order a Windows (NTFS) folder lists names: alphabetical, ignoring case."""
    return sorted(names, key=lambda n: (n.upper(), n))


def probe(folder):
    """How this disk lists a folder: "forward" (oldest first), "reverse" (newest first) or None (scrambled)."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    work = Path(tempfile.mkdtemp(prefix="probe-", dir=folder))
    try:
        made = [f"{c}{i}" for i, c in enumerate("qbxdmafkzc")]
        for n in made:
            (work / n).touch()
        seen = os.listdir(work)
        return "forward" if seen == made else "reverse" if seen == made[::-1] else None
    finally:
        shutil.rmtree(work, ignore_errors=True)


def copy_in_order(src, dst, direction):
    """Copy the tree src to dst, making each folder's entries in the order that makes the disk list them alphabetically."""
    names = windows_order(os.listdir(src))
    if direction == "reverse":
        names = names[::-1]
    os.mkdir(dst)
    for n in names:
        s, d = os.path.join(src, n), os.path.join(dst, n)
        if os.path.islink(s):
            os.symlink(os.readlink(s), d)
        elif os.path.isdir(s):
            copy_in_order(s, d, direction)
        else:
            shutil.copy2(s, d)
    shutil.copystat(src, dst)


def out_of_order(root):
    """Folders under root whose listing is not alphabetical (empty when the copy worked)."""
    bad = []
    for here, dirs, files in os.walk(root):
        seen = os.listdir(here)
        if seen != windows_order(seen):
            bad.append(here)
    return bad


def sorted_copy(src, dst):
    direction = probe(Path(dst).parent)
    if direction is None:
        raise SystemExit(f"sorted_copy: {Path(dst).parent} lists folders in a scrambled order; cannot copy in order")
    if os.path.exists(dst):
        shutil.rmtree(dst)
    copy_in_order(str(src), str(dst), direction)
    bad = out_of_order(dst)
    if bad:
        raise SystemExit(f"sorted_copy: {len(bad)} folder(s) still out of order, e.g. {bad[0]}")
    return dst


def selftest():
    shm = Path("/dev/shm")
    base = Path(tempfile.mkdtemp(prefix="sorted-copy-test-", dir=shm if shm.is_dir() and os.access(shm, os.W_OK) else None))
    try:
        src = base / "src"
        for rel in ("tests/test_b.lua", "tests/Test_a.lua", "zeta.lua", "Alpha.lua", "npc_pick.lua", "evening.lua",
                    "lib/x.lua", "test_runner.lua"):
            p = src / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(rel)
        assert windows_order(["tests", "test_runner.lua", "Alpha.lua", "evening.lua"]) == \
            ["Alpha.lua", "evening.lua", "tests", "test_runner.lua"], "case ignored; '_' sorts after letters, as on NTFS"
        if probe(base) is None:
            print("sorted_copy selftest: OK (order rule only: this disk lists folders scrambled)")
            return
        dst = sorted_copy(src, base / "dst")
        assert os.listdir(dst) == windows_order(os.listdir(src)) and (Path(dst) / "tests" / "test_b.lua").read_text() == "tests/test_b.lua"
        print("sorted_copy selftest: OK (alphabetical listing on a RAM disk, contents kept)")
    finally:
        shutil.rmtree(base, ignore_errors=True)


if __name__ == "__main__":
    if sys.argv[1:] == ["--selftest"]:
        selftest()
    elif len(sys.argv) == 3:
        print(sorted_copy(sys.argv[1], sys.argv[2]))
    else:
        sys.exit(__doc__)
