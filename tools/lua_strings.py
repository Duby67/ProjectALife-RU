"""Match translated strings to the installed A-Life Lua literals without executing Lua."""

import json
import re

from tools.localize import compatible, flat

LITERAL = re.compile(r'"(?:[^"\\]|\\.)*"')


def key(text):
    a, b = 5381, 52711
    for byte in text.encode():
        a = (a * 33 + byte) % 2147483647
        b = (b * 131 + byte) % 2147483629
    return f"IGUI_ALifeUI_{a:08x}{b:08x}"


def literals(base):
    for path in base.rglob("*.lua"):
        for match in LITERAL.finditer(path.read_text(encoding="utf-8-sig")):
            try:
                yield json.loads(match[0])
            except ValueError:
                continue


def validate(base, path, ui):
    values = flat(path.read_bytes())
    pending = set(values)
    seen = {}
    for en in set(literals(base)):
        if not en or not en[0].isascii():
            continue
        k = key(en)
        if k not in values:
            continue
        ru = values[k]
        if k in ui or seen.setdefault(k, en) != en or not compatible(en, ru):
            raise ValueError(f"Invalid Lua translation {k}")
        if len(re.findall(r"\{g:[^{}]*\}", en)) != len(re.findall(r"\{g:[^{}]*\}", ru)):
            raise ValueError(f"Gender tokens changed in {k}")
        pending.discard(k)
    if pending:
        raise ValueError(f"Unmatched Lua translations: {len(pending)}")
    return values
