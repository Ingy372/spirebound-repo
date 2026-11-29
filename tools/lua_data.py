#!/usr/bin/env python3
"""Reads plain data tables out of the server's Lua files, without running Lua.

Used by tools/gen_wiki.py (and anything else that wants the game's own numbers). It understands Lua table
constructors: { a = 1, "x", [3] = true, b = { ... } }, strings (all quote styles and [[long]] strings), numbers,
true/false/nil, names (looked up in `env`, otherwise kept as the name itself, e.g. CONST_ME_FIRE), simple
arithmetic (10 * 60, -5, a .. b) and function bodies (skipped: read as None).

    table_after(text, "SpireQuests.list =")   -> the table that follows that text
    assignments(text, "monster.")             -> {"health": 85, "loot": [...], ...} for every `monster.x = value`
"""
from __future__ import annotations

import re

_TOKEN = re.compile(r"""
    (?P<ws>\s+|--\[(?P<eq>=*)\[.*?\](?P=eq)\]|--[^\n]*)
  | (?P<long>\[(?P<leq>=*)\[.*?\](?P=leq)\])
  | (?P<str>"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')
  | (?P<num>0[xX][0-9a-fA-F]+|\d+\.?\d*(?:[eE][-+]?\d+)?|\.\d+)
  | (?P<name>[A-Za-z_][A-Za-z0-9_]*(?:[.:][A-Za-z_][A-Za-z0-9_]*)*)
  | (?P<op>\.\.\.|\.\.|==|~=|<=|>=|//|[-+*/%^#<>=(){}\[\];:,.])
""", re.S | re.X)

_ESC = {"n": "\n", "t": "\t", "r": "\r", "\\": "\\", '"': '"', "'": "'", "\n": "\n", "a": "", "b": "", "f": "", "v": ""}


def _unquote(s: str) -> str:
    body = s[1:-1]
    out, i = [], 0
    while i < len(body):
        c = body[i]
        if c == "\\" and i + 1 < len(body):
            n = body[i + 1]
            if n.isdigit():
                m = re.match(r"\d{1,3}", body[i + 1:])
                out.append(chr(int(m.group(0))))
                i += 1 + len(m.group(0))
                continue
            out.append(_ESC.get(n, n))
            i += 2
            continue
        out.append(c)
        i += 1
    return "".join(out)


def tokens(text: str, start: int = 0):
    pos = start
    while pos < len(text):
        m = _TOKEN.match(text, pos)
        if not m:
            raise ValueError(f"cannot read Lua at {pos}: {text[pos:pos + 30]!r}")
        pos = m.end()
        kind = m.lastgroup
        if m.group("ws") is not None:
            continue
        if m.group("long") is not None:
            raw = m.group("long")
            k = raw.index("[", 1) + 1
            body = raw[k:len(raw) - k]
            yield "str", body[1:] if body.startswith("\n") else body, m.start()
        elif m.group("str") is not None:
            yield "str", _unquote(m.group("str")), m.start()
        elif m.group("num") is not None:
            t = m.group("num")
            yield "num", int(t, 16) if t.lower().startswith("0x") else (float(t) if any(c in t for c in ".eE") else int(t)), m.start()
        elif m.group("name") is not None:
            yield "name", m.group("name"), m.start()
        else:
            yield "op", m.group("op"), m.start()


class _Parser:
    def __init__(self, text: str, start: int, env: dict | None):
        self.toks = tokens(text, start)
        self.env = env or {}
        self.cur = next(self.toks, ("eof", None, len(text)))

    def take(self):
        t = self.cur
        self.cur = next(self.toks, ("eof", None, -1))
        return t

    def peek(self, kind, value=None):
        return self.cur[0] == kind and (value is None or self.cur[1] == value)

    def expect(self, kind, value=None):
        if not self.peek(kind, value):
            raise ValueError(f"expected {value or kind}, got {self.cur[1]!r} at {self.cur[2]}")
        return self.take()

    # function ... end: skipped, counting the blocks inside
    def skip_function(self):
        depth = 1                       # `while`/`for` open their block with `do`
        while depth and self.cur[0] != "eof":
            k, v, _ = self.take()
            if k != "name":
                continue
            if v in ("function", "do", "if", "repeat"):
                depth += 1
            elif v in ("end", "until"):
                depth -= 1
        return None

    def value(self):
        return self.binop(0)

    _PREC = {"or": 1, "and": 2, "<": 3, ">": 3, "<=": 3, ">=": 3, "==": 3, "~=": 3, "..": 4, "+": 5, "-": 5,
             "*": 6, "/": 6, "//": 6, "%": 6, "^": 8}

    def binop(self, minp):
        left = self.unary()
        while True:
            k, v, _ = self.cur
            op = v if (k == "op" or (k == "name" and v in ("and", "or"))) else None
            p = self._PREC.get(op or "")
            if not p or p <= minp:
                return left
            self.take()
            right = self.binop(p - (1 if op in ("..", "^") else 0))
            left = self._apply(op, left, right)

    @staticmethod
    def _apply(op, a, b):
        try:
            if op == "..":
                return f"{a}{b}"
            if op == "+": return a + b
            if op == "-": return a - b
            if op == "*": return a * b
            if op == "/": return a / b
            if op == "//": return a // b
            if op == "%": return a % b
            if op == "^": return a ** b
            if op == "or": return a or b
            if op == "and": return a and b
        except TypeError:
            return None
        return None

    def unary(self):
        if self.peek("op", "-"):
            self.take()
            v = self.unary()
            return -v if isinstance(v, (int, float)) else None
        if self.peek("name", "not"):
            self.take()
            return not self.unary()
        if self.peek("op", "#"):
            self.take()
            v = self.unary()
            return len(v) if hasattr(v, "__len__") else None
        return self.primary()

    def primary(self):
        k, v, _ = self.cur
        if k in ("str", "num"):
            self.take()
            return v
        if k == "op" and v == "{":
            return self.table()
        if k == "op" and v == "(":
            self.take()
            r = self.value()
            self.expect("op", ")")
            return self.suffix(r)
        if k == "name":
            self.take()
            if v == "true": return True
            if v == "false": return False
            if v == "nil": return None
            if v == "function":
                return self.skip_function()
            r = self.env.get(v, v)
            return self.suffix(r)
        raise ValueError(f"unexpected {v!r} at {self.cur[2]}")

    def suffix(self, r):
        # calls and indexing: their result is unknown (None), but the syntax is consumed
        while True:
            if self.peek("op", "("):
                self.take()
                while not self.peek("op", ")"):
                    self.value()
                    if self.peek("op", ","):
                        self.take()
                self.take()
                r = None
            elif self.peek("op", "["):
                self.take()
                key = self.value()
                self.expect("op", "]")
                r = r.get(key) if isinstance(r, dict) else None
            elif self.peek("str") or self.peek("op", "{"):
                self.value()
                r = None
            else:
                return r

    def table(self):
        self.expect("op", "{")
        arr, hashed = [], {}
        while not self.peek("op", "}"):
            if self.peek("op", "["):
                self.take()
                key = self.value()
                self.expect("op", "]")
                self.expect("op", "=")
                hashed[key] = self.value()
            elif self.cur[0] == "name" and "." not in self.cur[1] and ":" not in self.cur[1]:
                # name = value, or a plain value that starts with a name
                save_name = self.cur[1]
                self.take()
                if self.peek("op", "="):
                    self.take()
                    hashed[save_name] = self.value()
                else:
                    # push back: evaluate as an expression starting with this name
                    r = {"true": True, "false": False, "nil": None}.get(save_name, self.env.get(save_name, save_name))
                    if save_name == "function":
                        r = self.skip_function()
                    r = self.suffix(r)
                    # continue any binary operator
                    while True:
                        k, v, _ = self.cur
                        op = v if (k == "op" or (k == "name" and v in ("and", "or"))) else None
                        p = self._PREC.get(op or "")
                        if not p:
                            break
                        self.take()
                        r = self._apply(op, r, self.binop(p))
                    arr.append(r)
            else:
                arr.append(self.value())
            if self.peek("op", ",") or self.peek("op", ";"):
                self.take()
        self.expect("op", "}")
        if hashed:
            for i, v in enumerate(arr, 1):
                hashed.setdefault(i, v)
            return LuaTable(hashed, arr)
        return arr


class LuaTable(dict):
    """A Lua table with named keys; .array keeps its plain list part in order."""
    def __init__(self, d, arr):
        super().__init__(d)
        self.array = arr


def table_after(text: str, marker: str, env: dict | None = None):
    """The value (usually a table) that follows the first `marker` in text, or None if the marker is absent."""
    i = text.find(marker)
    if i < 0:
        return None
    return _Parser(text, i + len(marker), env).value()


def value_at(text: str, pos: int, env: dict | None = None):
    return _Parser(text, pos, env).value()


def assignments(text: str, prefix: str, env: dict | None = None) -> dict:
    """{field: value} for every top-level line `<prefix>field = value` (e.g. prefix "monster.")."""
    out = {}
    for m in re.finditer(r"^%s([A-Za-z_]\w*)\s*=\s*" % re.escape(prefix), text, re.M):
        try:
            out[m.group(1)] = value_at(text, m.end(), env)
        except ValueError:
            pass
    return out


def array(v) -> list:
    """The list part of a parsed table (a plain list stays a list; a LuaTable gives its .array)."""
    if isinstance(v, LuaTable):
        return v.array
    return v if isinstance(v, list) else []
