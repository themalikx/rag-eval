"""Step 3: send every test question to the endpoint (both routes) and store the
raw responses. Cached: re-running costs no extra requests.
~2 requests per question. Run: uv run scripts/03_query_endpoint.py"""
import json, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from tqdm import tqdm
from src.common import RESULTS, TESTSET, chat, context, requests_used, write_jsonl
from src.parse import answer_text, chat_chunks, chunks

items = json.load(open(TESTSET / "testset.json"))
print(f"{len(items)} questions; endpoint requests used before: {requests_used()}")


def run(it):
    c = context(it["question"], tag="eval")
    a = chat(it["question"], tag="eval")
    used = chat_chunks(a["json"])
    ret = used if used else chunks(c["json"])
    return {"id": it["id"], "question": it["question"],
            "answer": answer_text(a["json"]),
            "retrieved_contexts": [x["text"] for x in ret],
            "retrieved_sources": [x["source"] for x in ret],
            "retrieved_scores": [x["score"] for x in ret],
            "retrieved_pages": [x.get("page") for x in ret],
            "chat_sources_field": (a["json"] or {}).get("sources") if isinstance(a["json"], dict) else None,
            "context_route_sources": [x["source"] for x in chunks(c["json"])],
            "context_route_texts": [x["text"] for x in chunks(c["json"])],
            "contexts_from": "chat" if used else "context_route",
            "chat_status": a["status"], "chat_latency_s": a["latency_s"], "chat_error": a["error"],
            "context_status": c["status"], "context_latency_s": c["latency_s"],
            "raw_chat": a, "raw_context": c}


with ThreadPoolExecutor(max_workers=2) as ex:  # assignment: at most 2-3 in parallel
    rows = list(tqdm(ex.map(run, items), total=len(items)))
write_jsonl(RESULTS / "raw_responses.jsonl", rows)
bad = [r["id"] for r in rows if r["chat_status"] != 200 or r["context_status"] != 200]
print(f"saved results/raw_responses.jsonl; non-200: {bad}; endpoint requests used now: {requests_used()}")
