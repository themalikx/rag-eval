"""Map a retrieved chunk back to the source document using word 6-gram overlap
with the locally extracted texts (works even if the endpoint returns no metadata)."""
from __future__ import annotations
import csv, pathlib, re
from collections import defaultdict
from .common import DATA, TESTSET

_IDX = None


def _grams(t: str, n: int = 6):
    w = re.findall(r"[a-z0-9]+", t.lower())
    return {" ".join(w[i:i + n]) for i in range(0, max(0, len(w) - n + 1))}


def _build():
    global _IDX
    rows = list(csv.DictReader(open(TESTSET / "corpus_index.csv")))
    inv = defaultdict(set)
    meta = {}
    for r in rows:
        p = DATA / "texts" / (pathlib.Path(r["file"]).stem + ".txt")
        if not p.exists():
            continue
        key = r["file"]
        meta[key] = r
        for g in _grams(p.read_text(errors="ignore")):
            inv[g].add(key)
    _IDX = (inv, meta)


def match(chunk: str, source_hint: str | None = None) -> dict:
    """-> {file, num, title, category, overlap}"""
    if _IDX is None:
        _build()
    inv, meta = _IDX
    if source_hint:
        hint = re.sub(r"[^a-z0-9]", "", pathlib.Path(source_hint).stem.lower())
        for k, r in meta.items():
            if hint and hint == re.sub(r"[^a-z0-9]", "", pathlib.Path(k).stem.lower()):
                return {"file": k, "doc_id": r["doc_id"], "title": r["title"], "category": r["category"], "overlap": 1.0}
    g = _grams(chunk)
    if not g:
        return {"file": None, "doc_id": None, "title": None, "category": None, "overlap": 0.0}
    votes = defaultdict(int)
    for x in g:
        for k in inv.get(x, ()):
            votes[k] += 1
    if not votes:
        return {"file": None, "doc_id": None, "title": None, "category": None, "overlap": 0.0}
    k, v = max(votes.items(), key=lambda kv: kv[1])
    r = meta[k]
    return {"file": k, "doc_id": r["doc_id"], "title": r["title"], "category": r["category"], "overlap": round(v / len(g), 3)}
