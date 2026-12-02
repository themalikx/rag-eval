"""Diagnose the Ragas judge: show the raw model output and Faithfulness internals
for both Lehmus models on a toy example. No endpoint requests.
Run: uv run scripts/00b_judge_check.py"""
import asyncio, sys, pathlib, os, json
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
os.environ["JUDGE_CACHE_DIR"] = "/tmp/ragas_judge_check_cache"  # don't cache diagnostics
from src.common import env, lehmus_client, lehmus_chat
from src.judge import judge_llm
from ragas.metrics.collections import Faithfulness

cl = lehmus_client()
for name in ("JUDGE_LARGE_MODEL", "JUDGE_SMALL_MODEL"):
    r = cl.chat.completions.create(model=env(name), messages=[{"role": "user", "content": "Reply with exactly: OK"}], max_tokens=2000)
    msg = r.choices[0].message
    print(name, "content=", repr(msg.content), "| reasoning chars=", len(getattr(msg, "reasoning_content", None) or getattr(msg, "reasoning", None) or ""), "| finish=", r.choices[0].finish_reason)
print("lehmus_chat(large, json) ->", lehmus_chat('Return JSON {"ok": true}', json_mode=True)[:200])

Q = "What colour are bananas?"; A = "Bananas are yellow and grow on trees in Antarctica."
C = ["Ripe bananas are yellow. Banana plants grow in tropical regions."]

async def main():
    for size in ("large", "small"):
        for mode in ("json", "md_json", "tools"):
            try:
                f = Faithfulness(llm=judge_llm(size, mode))
                st = await f._create_statements(Q, A)
                v = await f._create_verdicts(st, "\n".join(C))
                print(f"[{size}/{mode}] statements={st}")
                print(f"[{size}/{mode}] verdicts={[(x.statement, x.verdict) for x in v.statements]} -> score {f._compute_score(v)}")
            except Exception as e:
                print(f"[{size}/{mode}] ERROR {type(e).__name__}: {str(e)[:400]}")
asyncio.run(main())
