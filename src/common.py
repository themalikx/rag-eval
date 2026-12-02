"""Shared helpers: config, cached/budgeted endpoint client, Lehmus clients."""
from __future__ import annotations

import hashlib
import json
import os
import pathlib
import threading
import time
from typing import Any

import requests
from dotenv import load_dotenv

ROOT = pathlib.Path(__file__).resolve().parents[1]
load_dotenv(ROOT / ".env")

DATA = ROOT / "data"
RESULTS = ROOT / "results"
TESTSET = ROOT / "testset"
CACHE = RESULTS / "cache"
for d in (DATA, RESULTS, CACHE):
    d.mkdir(parents=True, exist_ok=True)

REQUEST_LOG = RESULTS / "request_log.jsonl"


def env(name: str) -> str:
    v = os.environ.get(name)
    if not v:
        raise SystemExit(f"Missing {name} in .env (see .env.example)")
    return v


# ---------------------------------------------------------------- endpoint
_lock = threading.Lock()


def requests_used() -> int:
    if not REQUEST_LOG.exists():
        return 0
    with open(REQUEST_LOG) as f:
        return sum(1 for _ in f)


def _log_request(entry: dict) -> None:
    with _lock:
        with open(REQUEST_LOG, "a") as f:
            f.write(json.dumps(entry) + "\n")


def call_endpoint(
    route: str,
    payload: Any,
    *,
    tag: str = "",
    headers: dict | None = None,
    raw_body: str | None = None,
    use_auth: bool = True,
    auth_override: str | None = None,
    timeout: float = 120,
    max_retries: int = 4,
    use_cache: bool = True,
) -> dict:
    """POST to the RAG endpoint. Results are cached on disk (keyed by route,
    payload, tag, header variant) so nothing is ever requested twice.
    Retries 429/502/503/504 with backoff (5s, 10s, 20s, 40s). Every real HTTP
    request is appended to results/request_log.jsonl and counted against
    MAX_ENDPOINT_REQUESTS."""
    base = env("RAG_API_BASE").rstrip("/")
    key = env("RAG_API_KEY")
    variant = {
        "route": route, "payload": payload, "raw_body": raw_body, "tag": tag,
        "use_auth": use_auth, "auth_override": bool(auth_override), "headers": headers,
    }
    h = hashlib.sha256(json.dumps(variant, sort_keys=True, default=str).encode()).hexdigest()[:24]
    cpath = CACHE / f"{h}.json"
    if use_cache and cpath.exists():
        return json.loads(cpath.read_text())

    cap = int(os.environ.get("MAX_ENDPOINT_REQUESTS", "950"))
    hdrs = {"Content-Type": "application/json"}
    if use_auth:
        hdrs["Authorization"] = f"Bearer {auth_override if auth_override else key}"
    hdrs.update(headers or {})
    body = raw_body if raw_body is not None else json.dumps(payload)

    attempts = []
    result: dict = {}
    for attempt in range(max_retries + 1):
        if requests_used() >= cap:
            raise SystemExit(f"Endpoint request cap reached ({cap}). Raise MAX_ENDPOINT_REQUESTS deliberately if needed.")
        t0 = time.perf_counter()
        status, text, err = None, None, None
        try:
            r = requests.post(base + route, data=body.encode("utf-8"), headers=hdrs, timeout=timeout)
            status, text = r.status_code, r.text
        except requests.RequestException as e:
            err = f"{type(e).__name__}: {e}"
        lat = time.perf_counter() - t0
        _log_request({"ts": time.time(), "route": route, "tag": tag, "status": status,
                      "latency_s": round(lat, 3), "error": err, "attempt": attempt})
        attempts.append({"status": status, "latency_s": round(lat, 3), "error": err})
        try:
            parsed = json.loads(text) if text else None
        except json.JSONDecodeError:
            parsed = None
        result = {"route": route, "tag": tag, "request": payload if raw_body is None else raw_body,
                  "status": status, "latency_s": round(lat, 3), "error": err,
                  "json": parsed, "text": None if parsed is not None else text,
                  "attempts": attempts, "ts": time.time()}
        if status in (429, 502, 503, 504) or (status is None and attempt < max_retries):
            time.sleep(5 * 2 ** attempt)
            continue
        break
    cpath.write_text(json.dumps(result, ensure_ascii=False, indent=1))
    return result


def chat(question: str, **kw) -> dict:
    return call_endpoint("/v1/chat/completions",
                         {"messages": [{"role": "user", "content": question}]}, **kw)


def context(question: str, **kw) -> dict:
    return call_endpoint("/v1/context", {"query": question}, **kw)


# ---------------------------------------------------------------- Lehmus
def lehmus_client(async_: bool = False):
    from openai import AsyncOpenAI, OpenAI
    cls = AsyncOpenAI if async_ else OpenAI
    return cls(base_url=env("LEHMUS_API_BASE"), api_key=env("LEHMUS_API_KEY"),
               timeout=300, max_retries=3)


def lehmus_chat(prompt: str, model: str | None = None, system: str | None = None,
                temperature: float = 0.2, json_mode: bool = False, max_tokens: int = 8000) -> str:
    """Chat with a Lehmus model. GPT-OSS is a reasoning model: with a small token
    budget it can spend everything on reasoning and return empty content, so we
    give it room, ask for low reasoning effort and retry on empty output."""
    client = lehmus_client()
    m = model or env("JUDGE_LARGE_MODEL")
    msgs = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    kw = {"response_format": {"type": "json_object"}} if json_mode else {}
    if m == os.environ.get("JUDGE_LARGE_MODEL"):
        kw["reasoning_effort"] = os.environ.get("GPT_OSS_REASONING_EFFORT", "low")
    last = ""
    for attempt in range(3):
        try:
            r = client.chat.completions.create(model=m, messages=msgs, temperature=temperature,
                                               max_tokens=max_tokens, **kw)
        except Exception as e:
            if "reasoning_effort" in kw and "reasoning" in str(e).lower():
                kw.pop("reasoning_effort"); continue
            if "response_format" in kw and attempt == 0:
                kw.pop("response_format"); continue
            raise
        last = r.choices[0].message.content or ""
        if last.strip():
            return last
    return last


def parse_json(text: str) -> dict:
    """Parse JSON even if wrapped in ```json fences or surrounded by prose."""
    import re
    t = text.strip()
    m = re.search(r"```(?:json)?\s*(.*?)```", t, re.S)
    if m:
        t = m.group(1)
    if not t.startswith("{"):
        a, b = t.find("{"), t.rfind("}")
        if a >= 0 and b > a:
            t = t[a:b + 1]
    return json.loads(t)


def read_jsonl(p: pathlib.Path) -> list[dict]:
    if not p.exists():
        return []
    # split on "\n" only: str.splitlines() also splits on U+2028/U+0085, which occur in PDF text
    return [json.loads(l) for l in p.read_text(encoding="utf-8").split("\n") if l.strip()]


def write_jsonl(p: pathlib.Path, rows: list[dict]) -> None:
    p.write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows), encoding="utf-8")
