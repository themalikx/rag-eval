"""Step 2b: rewrite the generated questions in INFORMAL wording, the way a real user would type them.

Why: LiteratureExplorer is meant for developers learning AI engineering.
Generated questions tend to quote the full paper title ("In the paper 'X: Y', how
many..."), which is unnatural and makes retrieval artificially easy (the title
words match the chunk). Real users write informally, use short names or describe the
paper by its topic, and frame questions around what they want to learn.

Each generated question gets one of three informal styles (rotated):
  short_name  - informal, uses only a short/nick name of the paper or method
  describe    - no title at all; describes the paper by topic/contribution
  learning    - "I'm studying X for my course..." framing around a learning goal
The prompts below ask the model to write as a learner (a student) would.
Gemma (a different model than the rewriter) checks that the rewrite still asks for
exactly the same information and identifies the paper specifically enough; if not,
the rewrite is retried once, else the original question is kept (flagged).
The original wording is kept in `question_original`. No endpoint requests.
Run: uv run scripts/02b_informal_style.py"""
import csv, json, sys, pathlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from tqdm import tqdm
from src.common import TESTSET, env, lehmus_chat, parse_json, read_jsonl, write_jsonl

STYLES = {
    "short_name": "Write it casually, like a student typing into a study assistant. Refer to the paper only by a short name, acronym or the method's name (e.g. 'the ReAct paper', 'Voyager'), never the full title.",
    "describe": "Write it casually, like a student who forgot the paper's title: do NOT use the title or the system's name; instead describe the paper by what it is about (e.g. 'that paper where LLM agents play Werewolf to study lying'). The description must still be specific enough to point to one paper in a library of ~180 AI-engineering papers.",
    "learning": "Frame it around a learning goal, like a student preparing for a course or project (e.g. 'I'm trying to understand ... — how does ...?'). Use a short name for the paper or method, not the full title. Keep it to one or two sentences.",
}

items = json.load(open(TESTSET / "testset.json"))
cache_p = TESTSET / "informal_rewrites.jsonl"
cache = {r["question_original"]: r for r in read_jsonl(cache_p)}


def rewrite(args):
    i, it = args
    orig = it.get("question_original") or it["question"]
    if orig in cache:
        return cache[orig]
    style = list(STYLES)[i % len(STYLES)]
    rec = {"question_original": orig, "style": style, "question": orig, "accepted": False, "checks": []}
    for attempt in range(2):
        out = parse_json(lehmus_chat(
            f"""Rewrite this evaluation question as a STUDENT learning AI engineering would ask it in a chat with a literature assistant.
{STYLES[style]}
The rewritten question must ask for exactly the same information, so that this reference answer is still the correct answer:
REFERENCE ANSWER: {it['reference']}
Papers involved: {"; ".join(it.get('source_titles') or [])}
ORIGINAL QUESTION: {orig}
Return JSON {{"question": "..."}}""", temperature=0.6, json_mode=True))
        cand = out["question"].strip()
        chk = parse_json(lehmus_chat(
            f"""Compare two versions of a question asked to an assistant over a library of ~180 AI-engineering papers.
ORIGINAL: {orig}
REWRITE: {cand}
REFERENCE ANSWER: {it['reference']}
Papers involved: {"; ".join(it.get('source_titles') or [])}
Return JSON {{"same_information_need": true/false, "paper_identifiable": true/false, "comment": "..."}}
- same_information_need: the rewrite asks for the same thing, so the reference answer still answers it fully.
- paper_identifiable: the rewrite contains enough detail (short name, method name or specific description) that a knowledgeable person could tell which paper(s) are meant.""",
            model=env("JUDGE_SMALL_MODEL"), temperature=0, json_mode=True))
        rec["checks"].append({"candidate": cand, **chk})
        if chk.get("same_information_need") and chk.get("paper_identifiable"):
            rec.update(question=cand, accepted=True)
            break
    return rec


gen = [(i, it) for i, it in enumerate([x for x in items if x["id"].startswith("G")])]
with ThreadPoolExecutor(max_workers=4) as ex:
    for rec in tqdm(ex.map(rewrite, gen), total=len(gen), desc="informal rewrite", mininterval=15):
        cache[rec["question_original"]] = rec
        write_jsonl(cache_p, list(cache.values()))

n_ok = 0
for it in items:
    if not it["id"].startswith("G"):
        continue
    orig = it.get("question_original") or it["question"]
    rec = cache[orig]
    it["question_original"] = orig
    it["question"] = rec["question"]
    it["phrasing"] = f"informal_{rec['style']}" if rec["accepted"] else "original_kept"
    n_ok += rec["accepted"]
for it in items:
    if not it["id"].startswith("G"):
        it.setdefault("phrasing", "handcrafted")
json.dump(items, open(TESTSET / "testset.json", "w"), ensure_ascii=False, indent=1)
with open(TESTSET / "testset.csv", "w", newline="") as f:
    cols = ["id", "type", "phrasing", "expected_behavior", "category", "question", "question_original", "reference", "source_docs", "source_titles"]
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader()
    for it in items:
        w.writerow({k: (json.dumps(it.get(k), ensure_ascii=False) if isinstance(it.get(k), list) else it.get(k)) for k in cols})
print(f"informal rewrites accepted: {n_ok}/{len(gen)} (others keep the original wording)")
for it in items[:6]:
    print(f"- {it['id']} [{it['phrasing']}] {it['question']}")
