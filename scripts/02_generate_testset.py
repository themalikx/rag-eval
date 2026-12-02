"""Step 2: build the test set (no endpoint requests; uses Lehmus models only).

Design choices (to avoid a test set biased toward easy questions):
- documents are sampled stratified by Category, so every topic is covered;
- passages are drawn from random positions in the body (abstract skipped half the
  time, reference lists cut off), not only from the abstract;
- question styles are rotated: factual detail, numeric, conceptual why/how, and
  'paraphrased' (must avoid the passage's distinctive wording -> harder retrieval);
- multi-hop questions combine two documents of the same category;
- every candidate is checked by a second judge pass (self-contained? answerable
  from the passage only? reference correct?) and near-duplicates are removed;
- 30 hand-crafted edge cases (testset/handcrafted.json) are added: out-of-scope,
  not-in-corpus, false premise, ambiguous, adversarial/injection, multilingual,
  typos, corpus-level, verbose, minimal.

Run: uv run scripts/02_generate_testset.py [--single 50 --multi 20 --seed 7]"""
import argparse, csv, json, random, re, sys, pathlib
from collections import defaultdict
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
from tqdm import tqdm
from src.common import DATA, TESTSET, env, lehmus_chat, parse_json, read_jsonl, write_jsonl

ap = argparse.ArgumentParser()
ap.add_argument("--single", type=int, default=50)
ap.add_argument("--multi", type=int, default=20)
ap.add_argument("--seed", type=int, default=7)
ap.add_argument("--overgen", type=float, default=1.4, help="generate this many x target, then filter")
args = ap.parse_args()
rng = random.Random(args.seed)

idx = list(csv.DictReader(open(TESTSET / "corpus_index.csv")))
docs = {}
for r in idx:
    if int(r["chars"] or 0) < 3000 or not r["title"]:
        continue
    key = r["title"].strip().lower()
    if key in docs:  # duplicate titles in the list (e.g. ReAct, HyDE, Agent Harness)
        continue
    docs[key] = r
by_cat = defaultdict(list)
for r in docs.values():
    by_cat[r["category"]].append(r)
print("usable docs:", len(docs), {k: len(v) for k, v in by_cat.items()})


def body(r):
    t = (DATA / "texts" / (pathlib.Path(r["file"]).stem + ".txt")).read_text(errors="ignore")
    m = re.search(r"\n\s*(References|REFERENCES|Bibliography)\s*\n", t[len(t)//3:])
    if m:
        t = t[: len(t)//3 + m.start()]
    return t


def passage(r, size=3500):
    t = body(r)
    lo = 0 if rng.random() < 0.5 else min(len(t) // 8, 4000)
    hi = max(lo + 1, len(t) - size)
    s = rng.randint(lo, hi)
    s = t.rfind("\n", 0, s) + 1 if t.rfind("\n", 0, s) > s - 400 else s
    return t[s: s + size]


STYLES = {
    "factual": "a specific factual question about a concrete detail (method, component, dataset, finding)",
    "numeric": "a question whose answer is a specific number, quantity or result reported in the passage (if none, ask about a specific named detail)",
    "conceptual": "a 'why' or 'how' question about the reasoning, mechanism or motivation explained in the passage",
    "paraphrased": "a question a developer might ask in their own words; do NOT reuse the passage's distinctive terms or phrases, use synonyms/descriptions instead",
}

GEN_SYS = ("You create evaluation questions for a RAG system over a library of AI-engineering papers. "
           "Users of the system are developers learning AI engineering. Output strict JSON only.")


def gen_single(r, style):
    p = passage(r)
    prompt = f"""Document title: {r['title']}
Category: {r['category']}

PASSAGE:
<<<
{p}
>>>

Write ONE question of this kind: {STYLES[style]}.
Rules:
- It must be answerable from the PASSAGE alone, and the answer must be specific to this document.
- It must be self-contained: mention the paper (by title or a clear description) or the specific technique so a reader without the passage knows what is asked. Never say "the passage" or "this text".
- Avoid trivial questions answerable from the title alone.
- Give a concise reference answer (1-3 sentences) using only facts in the passage, and copy a short supporting quote.
Return JSON: {{"question": "...", "reference": "...", "evidence_quote": "..."}}"""
    out = parse_json(lehmus_chat(prompt, system=GEN_SYS, temperature=0.7, json_mode=True))
    return {"type": f"single_hop_{style}", "question": out["question"], "reference": out["reference"],
            "evidence_quote": out.get("evidence_quote", ""), "source_docs": [int(r["doc_id"])],
            "source_titles": [r["title"]], "category": r["category"], "context_used_for_generation": p,
            "expected_behavior": "answer"}


def gen_multi(r1, r2):
    p1, p2 = passage(r1, 2800), passage(r2, 2800)
    prompt = f"""Two documents from the same topic area ({r1['category']}).

DOCUMENT A: {r1['title']}
<<<
{p1}
>>>

DOCUMENT B: {r2['title']}
<<<
{p2}
>>>

Write ONE question that requires information from BOTH passages to answer (e.g., compare, contrast or
combine their approaches/findings). Name both papers or techniques so it is self-contained. Never say
"the passage". Give a concise reference answer (2-4 sentences) using only facts in the passages.
Return JSON: {{"question": "...", "reference": "...", "evidence_quote_a": "...", "evidence_quote_b": "..."}}"""
    out = parse_json(lehmus_chat(prompt, system=GEN_SYS, temperature=0.7, json_mode=True))
    return {"type": "multi_hop", "question": out["question"], "reference": out["reference"],
            "evidence_quote": out.get("evidence_quote_a", "") + " || " + out.get("evidence_quote_b", ""),
            "source_docs": [int(r1["doc_id"]), int(r2["doc_id"])], "source_titles": [r1["title"], r2["title"]],
            "category": r1["category"], "context_used_for_generation": p1 + "\n\n----\n\n" + p2,
            "expected_behavior": "answer"}


def critique(item):
    prompt = f"""You are a strict reviewer of RAG evaluation questions.
SOURCE TEXT:
<<<
{item['context_used_for_generation']}
>>>
QUESTION: {item['question']}
REFERENCE ANSWER: {item['reference']}

Score each 1-5 and return JSON {{"self_contained": n, "answerable_from_source": n, "reference_correct": n, "non_trivial": n, "comment": "..."}}
- self_contained: understandable without seeing the source; does not say 'the passage/text/document above'.
- answerable_from_source: the source text fully supports the answer.
- reference_correct: the reference answer is accurate and complete w.r.t. the source.
- non_trivial: not answerable from the paper title alone, and not a vague/generic question."""
    # reviewed by the OTHER model (Gemma) to avoid the generator grading its own questions
    return parse_json(lehmus_chat(prompt, model=env("JUDGE_SMALL_MODEL"), temperature=0.0, json_mode=True))


raw_path = TESTSET / "generated_raw.jsonl"
raw = read_jsonl(raw_path)  # resume support
cats = sorted(by_cat)
n_single, n_multi = int(args.single * args.overgen), int(args.multi * args.overgen)
plan = []
styles = list(STYLES)
# single-hop: distinct documents; every category at least once, the rest proportional to category size
pool = {c: rng.sample(v, len(v)) for c, v in by_cat.items()}
chosen = [pool[c].pop() for c in cats]
rest = [d for c in cats for d in pool[c]]
rng.shuffle(rest)
chosen += rest[: max(0, n_single - len(chosen))]
for i, d in enumerate(chosen[:n_single]):
    plan.append(("single", d, styles[i % len(styles)]))
# multi-hop: pairs of documents from the same category (categories with >= 2 docs, weighted by size)
multi_cats = [c for c in cats if len(by_cat[c]) >= 2]
weights = [len(by_cat[c]) for c in multi_cats]
for i in range(n_multi):
    cat = multi_cats[i % len(multi_cats)] if i < len(multi_cats) else rng.choices(multi_cats, weights)[0]
    plan.append(("multi", *rng.sample(by_cat[cat], 2)))

def do_job(job):
    item = {"error": "not run"}
    for attempt in range(3):
        try:
            item = gen_single(job[1], job[2]) if job[0] == "single" else gen_multi(job[1], job[2])
            item["critique"] = critique(item)
            return item
        except Exception as e:
            item = {"error": f"{type(e).__name__}: {e}"}
    return item


from concurrent.futures import ThreadPoolExecutor
raw = raw[: len(plan)] + [None] * max(0, len(plan) - len(raw))
todo = [i for i, r in enumerate(raw) if r is None or "error" in r]
# passages are drawn before threading so the run stays reproducible for a given --seed
with ThreadPoolExecutor(max_workers=4) as ex:
    futs = {i: ex.submit(do_job, plan[i]) for i in todo}
    for i in tqdm(todo, desc="generate", mininterval=15):
        raw[i] = futs[i].result()
        write_jsonl(raw_path, [r for r in raw if r is not None])
errs = [r for r in raw if r and "error" in r]
if errs:
    print(f"{len(errs)} jobs failed (re-run the script to retry them):", errs[0]["error"][:200])


LEAK = re.compile(r"\b(document [ab]|the passage|this passage|the text above|the excerpt)\b", re.I)


def ok(it):
    if LEAK.search(it["question"]):  # not self-contained: refers to the generator's inputs
        return False
    c = it.get("critique") or {}
    try:
        return min(int(c[k]) for k in ("self_contained", "answerable_from_source", "reference_correct", "non_trivial")) >= 4
    except Exception:
        return False


def tokens(s): return set(re.findall(r"[a-z0-9]+", s.lower()))


excluded = {e["question"] for e in json.load(open(TESTSET / "excluded_after_manual_review.json"))} \
    if (TESTSET / "excluded_after_manual_review.json").exists() else set()
good = [it for it in raw if it and "question" in it and ok(it) and it["question"] not in excluded]
print(f"manually excluded after review: {len(excluded)}")
print(f"generated {len(raw)}, passed review {len(good)}")
final, seen = [], []
rng.shuffle(good)
# keep category balance: round-robin by category within each kind
for kind, target in (("single", args.single), ("multi", args.multi)):
    pool = defaultdict(list)
    for it in good:
        if (it["type"] == "multi_hop") == (kind == "multi"):
            pool[it["category"]].append(it)
    picked = 0
    while picked < target and any(pool.values()):
        for c in sorted(pool):
            if pool[c] and picked < target:
                it = pool[c].pop()
                tk = tokens(it["question"])
                if any(len(tk & s) / max(1, len(tk | s)) > 0.6 for s in seen):
                    continue
                seen.append(tk); final.append(it); picked += 1

hand = json.load(open(TESTSET / "handcrafted.json"))
items = []
for i, it in enumerate(final, 1):
    items.append({"id": f"G{i:03d}", **{k: it[k] for k in ("type", "expected_behavior", "question", "reference",
                  "source_docs", "source_titles", "category", "evidence_quote")}})
titles = {int(r["doc_id"]): r["title"] for r in idx if r["doc_id"]}
for h in hand:
    items.append({**h, "source_titles": [titles.get(n, "") for n in h["source_docs"]],
                  "category": "handcrafted", "evidence_quote": ""})
json.dump(items, open(TESTSET / "testset.json", "w"), ensure_ascii=False, indent=1)
with open(TESTSET / "testset.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=["id", "type", "expected_behavior", "category", "question", "reference", "source_docs", "source_titles"])
    w.writeheader()
    for it in items:
        w.writerow({k: (json.dumps(it[k], ensure_ascii=False) if isinstance(it.get(k), list) else it.get(k)) for k in w.fieldnames})
print(f"testset.json: {len(items)} questions ({len(final)} generated + {len(hand)} hand-crafted)")
from collections import Counter
print(Counter(i["type"] for i in items)); print(Counter(i["category"] for i in items))
