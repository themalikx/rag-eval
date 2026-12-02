"""Ragas LLM / embeddings wired to Lehmus AI (OpenAI-compatible)."""
from __future__ import annotations

import instructor
from ragas.cache import DiskCacheBackend
from ragas.embeddings.base import embedding_factory
from ragas.llms import llm_factory

import os

from .common import RESULTS, env, lehmus_client

_CACHES: dict = {}


def _cache(name: str = "large"):
    """Disk cache for judge calls, so re-running never re-asks the judge.
    One cache PER MODEL: Ragas' cache key covers only the prompt (not the model),
    so a shared cache would silently return the large judge's answers to the small one."""
    if name not in _CACHES:
        base = os.environ.get("JUDGE_CACHE_DIR", str(RESULTS / "judge_cache"))
        _CACHES[name] = DiskCacheBackend(cache_dir=base if name == "large" else f"{base}_{name}")
    return _CACHES[name]


def judge_llm(size: str = "large", mode: str = "json"):
    model = env("JUDGE_LARGE_MODEL" if size == "large" else "JUDGE_SMALL_MODEL")
    m = {"json": instructor.Mode.JSON, "md_json": instructor.Mode.MD_JSON,
         "tools": instructor.Mode.TOOLS}[mode]
    extra = {"reasoning_effort": os.environ.get("GPT_OSS_REASONING_EFFORT", "low")} if size == "large" else {}
    return llm_factory(model, provider="openai", client=lehmus_client(async_=True),
                       cache=_cache(size), mode=m, temperature=0.0, max_tokens=8000, **extra)


def judge_embeddings():
    return embedding_factory("openai", model=env("EMBED_MODEL"),
                             client=lehmus_client(async_=True), cache=_cache("embed"))
