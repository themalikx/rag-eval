"""Robust extraction of answer / retrieved chunks / sources from endpoint JSON."""
from __future__ import annotations
from typing import Any

TEXT_KEYS = ("text", "content", "chunk", "page_content", "passage", "body")
SRC_KEYS = ("source", "title", "document", "doc", "file", "filename", "uri", "url", "location", "s3_uri", "document_id")
LIST_KEYS = ("contexts", "context", "chunks", "results", "documents", "retrieved", "retrievalResults", "sources", "citations", "data", "items")


def answer_text(chat_json: Any) -> str:
    try:
        return chat_json["choices"][0]["message"]["content"] or ""
    except Exception:
        return ""


def _find_list(obj: Any, depth: int = 0):
    if isinstance(obj, list):
        return obj
    if isinstance(obj, dict) and depth < 4:
        for k in LIST_KEYS:
            if k in obj and isinstance(obj[k], (list, dict)):
                r = _find_list(obj[k], depth + 1)
                if r is not None:
                    return r
    return None


def _flat_src(d: dict) -> str | None:
    for k in SRC_KEYS:
        v = d.get(k)
        if isinstance(v, str) and v:
            return v
        if isinstance(v, dict):
            s = _flat_src(v)
            if s:
                return s
    md = d.get("metadata")
    if isinstance(md, dict):
        return _flat_src(md)
    return None


def chunks(ctx_json: Any) -> list[dict]:
    """-> [{text, source, score, raw}]"""
    lst = _find_list(ctx_json) or []
    out = []
    for it in lst:
        if isinstance(it, str):
            out.append({"text": it, "source": None, "page": None, "score": None})
        elif isinstance(it, dict):
            txt = next((it[k] for k in TEXT_KEYS if isinstance(it.get(k), str)), None)
            if txt is None and isinstance(it.get("content"), dict):
                txt = it["content"].get("text")
            out.append({"text": txt or "", "source": _flat_src(it), "page": it.get("page"),
                        "score": it.get("score") or it.get("relevance") or it.get("similarity")})
    return out


def chat_chunks(chat_json: Any) -> list[dict]:
    """Some RAG APIs return the used context/citations alongside the answer."""
    if not isinstance(chat_json, dict):
        return []
    for k in ("contexts", "context", "citations", "sources", "retrieved", "documents"):
        if k in chat_json:
            return chunks({k: chat_json[k]})
    return []
