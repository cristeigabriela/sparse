"""Normalize the freeform `req.irql` frontmatter field on driver docs.

Driver docs encode IRQL constraints as prose strings ("<= DISPATCH_LEVEL",
"PASSIVE_LEVEL", "Any level (see Remarks section)", etc.). After the upstream
normalization PRs there are ~63 distinct values, of which ~95% match a small
grammar:

    irql := operator? level (notes)?
    operator := <= | < | = | == | >= | >
    level    := PASSIVE_LEVEL | APC_LEVEL | DISPATCH_LEVEL | DPC_LEVEL
              | DEVICE_LEVEL | DIRQL | HIGH_LEVEL | IPI_LEVEL | ANY

`normalize_irql(raw)` returns `{level, op}` for matches and `None` for the
freeform tail. Callers should always retain the raw string alongside.
"""
import re

LEVELS = frozenset({
    "PASSIVE_LEVEL", "APC_LEVEL", "DISPATCH_LEVEL", "DPC_LEVEL",
    "DEVICE_LEVEL", "DIRQL", "HIGH_LEVEL", "IPI_LEVEL",
})

_PAREN_TAIL_RE = re.compile(r"\s*\([^)]*\)\s*$")
_OP_LEVEL_RE = re.compile(
    r"^(?:IRQL\s+)?(<=|>=|==|=|<|>)?\s*([A-Za-z_][A-Za-z0-9_]*)$"
)
_ANY_RE = re.compile(r"^any(\s+(level|irql))?$", re.IGNORECASE)


def normalize_irql(raw):
    if raw is None:
        return None
    s = str(raw).strip()
    if not s:
        return None

    s = s.rstrip(".")
    s = _PAREN_TAIL_RE.sub("", s).strip()

    if _ANY_RE.match(s):
        return {"level": "ANY", "op": None}

    m = _OP_LEVEL_RE.match(s)
    if not m:
        return None
    op = m.group(1) or None
    level = m.group(2).upper()
    if level not in LEVELS:
        return None
    return {"level": level, "op": op}
