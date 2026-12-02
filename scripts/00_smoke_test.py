"""Step 0: check that the endpoint, Lehmus models and Ragas judge all work.
Uses 2 endpoint requests (cached afterwards). Run: uv run scripts/00_smoke_test.py"""
import asyncio, json, sys, pathlib, traceback
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from src.common import RESULTS, chat, context, env, lehmus_client, requests_used

report = {}

def short(x, n=600):
    s = json.dumps(x, ensure_ascii=False) if not isinstance(x, str) else x
    return s[:n] + ("..." if len(s) > n else "")

print("== Endpoint /v1/context")
c = context("What is WOLF?", tag="smoke")
print("status", c["status"], "latency", c["latency_s"])
print(short(c["json"] or c["text"], 1500))
print("\n== Endpoint /v1/chat/completions")
a = chat("What is WOLF?", tag="smoke")
print("status", a["status"], "latency", a["latency_s"])
print(short(a["json"] or a["text"], 2500))
report["endpoint"] = {"context": c, "chat": a}

cl = lehmus_client()
for name in ("JUDGE_SMALL_MODEL", "JUDGE_LARGE_MODEL"):
    print(f"\n== Lehmus {name}")
    try:
        r = cl.chat.completions.create(model=env(name), messages=[{"role": "user", "content": "Reply with exactly: OK"}], max_tokens=50)
        print(repr(r.choices[0].message.content)); report[name] = "ok"
    except Exception as e:
        print("FAILED", e); report[name] = str(e)
print("\n== Lehmus embeddings")
try:
    e = cl.embeddings.create(model=env("EMBED_MODEL"), input=["Bananas are yellow."])
    print("dim", len(e.data[0].embedding)); report["embed"] = len(e.data[0].embedding)
except Exception as ex:
    print("FAILED", ex); report["embed"] = str(ex)

print("\n== Ragas judge (Faithfulness + AnswerRelevancy on a toy example)")
from src.judge import judge_llm, judge_embeddings
from ragas.metrics.collections import Faithfulness, AnswerRelevancy

async def ragas_check():
    out = {}
    for mode in ("json", "md_json", "tools"):
        try:
            f = Faithfulness(llm=judge_llm("large", mode))
            s = await f.ascore(user_input="What colour are bananas?", response="Bananas are yellow and grow on trees in Antarctica.",
                               retrieved_contexts=["Ripe bananas are yellow. Banana plants grow in tropical regions."])
            out[f"faithfulness_{mode}"] = s.value; print(mode, "faithfulness =", s.value, "(expect ~0.5)")
            break
        except Exception as ex:
            out[f"faithfulness_{mode}"] = f"ERR {ex}"; print(mode, "FAILED:", str(ex)[:300])
    try:
        ar = AnswerRelevancy(llm=judge_llm("large", "json"), embeddings=judge_embeddings())
        s = await ar.ascore(user_input="What colour are bananas?", response="Bananas are yellow.")
        out["answer_relevancy"] = s.value; print("answer_relevancy =", s.value)
    except Exception as ex:
        out["answer_relevancy"] = f"ERR {ex}"; print("AnswerRelevancy FAILED:", str(ex)[:300])
    return out

report["ragas"] = asyncio.run(ragas_check())
(RESULTS / "smoke_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=1, default=str))
print(f"\nEndpoint requests used so far: {requests_used()}")
print("Saved results/smoke_report.json")
