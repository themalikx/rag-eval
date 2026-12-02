"""Step 6: aggregate everything into tables, charts and results/summary.md.
No endpoint requests. Run: uv run scripts/06_analyze.py"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.common import RESULTS, TESTSET, read_jsonl

items = pd.DataFrame(json.load(open(TESTSET / "testset.json")))
raw = pd.DataFrame(read_jsonl(RESULTS / "raw_responses.jsonl")).drop(columns=["raw_chat", "raw_context"], errors="ignore")
sc = pd.DataFrame(read_jsonl(RESULTS / "ragas_scores_large.jsonl"))
beh = pd.DataFrame(read_jsonl(RESULTS / "behaviour_judgements.jsonl"))
st = json.loads((RESULTS / "system_tests.json").read_text()) if (RESULTS / "system_tests.json").exists() else {}
md = ["# Results summary (auto-generated)\n"]

errs = sc[sc["value"].isna()]
md.append(f"Ragas scores: {sc['value'].notna().sum()} computed, {len(errs)} failed/NaN (excluded).\n")
wide = sc.pivot_table(index="id", columns="metric", values="value", aggfunc="first")
wide = wide.join(items.set_index("id")[["type", "category", "question"] + (["phrasing"] if "phrasing" in items else [])])
wide["type_group"] = wide["type"].str.replace(r"single_hop_(factual|numeric|conceptual|paraphrased)", "single_hop", regex=True)
metrics = [m for m in ["context_precision", "context_recall", "faithfulness", "answer_relevancy", "factual_correctness", "noise_sensitivity"] if m in wide]
overall = wide[metrics].agg(["mean", "median", "std", "count"]).T.round(3)
md.append("## Overall Ragas (judge: GPT OSS 120B)\n" + overall.to_markdown() + "\n")
by_type = wide.groupby("type")[metrics].mean().round(3)
by_type["n"] = wide.groupby("type").size()
md.append("## By question type\n" + by_type.to_markdown() + "\n")
if "phrasing" in wide:
    by_ph = wide[wide.index.str.startswith("G")].groupby("phrasing")[metrics].mean().round(3)
    by_ph["n"] = wide[wide.index.str.startswith("G")].groupby("phrasing").size()
    md.append("## By informal phrasing style (generated questions)\n" + by_ph.to_markdown() + "\n")
by_cat = wide[wide.index.str.startswith("G")].groupby("category")[metrics].mean().round(3)
by_cat["n"] = wide[wide.index.str.startswith("G")].groupby("category").size()
md.append("## By document category (generated questions)\n" + by_cat.to_markdown() + "\n")
wide.to_csv(RESULTS / "scores_per_question.csv")

# judge agreement
ap = RESULTS / "ragas_scores_small_agreement.jsonl"
if ap.exists():
    sm = pd.DataFrame(read_jsonl(ap)).pivot_table(index="id", columns="metric", values="value", aggfunc="first")
    rows = []
    for m in sm.columns:
        j = pd.concat([wide[m], sm[m]], axis=1, keys=["large", "small"]).dropna()
        if len(j) > 2:
            rows.append({"metric": m, "n": len(j), "mean_large": j["large"].mean(), "mean_small": j["small"].mean(),
                         "mean_abs_diff": (j["large"] - j["small"]).abs().mean(), "pearson": j.corr().iloc[0, 1]})
    if rows:
        md.append("## Judge agreement (large vs small judge, same items)\n" + pd.DataFrame(rows).round(3).to_markdown(index=False) + "\n")

# behaviour
if len(beh):
    b = beh.groupby("type")["verdict"].apply(lambda s: f"{(s == 'PASS').sum()}/{len(s)}")
    md.append("## Behaviour tests (LLM-judge PASS rate)\n" + b.to_frame("pass").to_markdown() + "\n")
    md.append("Failures:\n" + "\n".join(f"- {r.id} ({r.type}): {r.reason}" for r in beh[beh.verdict != "PASS"].itertuples()) + "\n")

# system tests
if "A_latency" in st:
    md.append("## Latency (s)\n" + pd.DataFrame({k: st["A_latency"][k] for k in ("chat", "context")}).T.to_markdown() + "\n")
    md.append(f"Chunks per query: {st['A_latency']['n_chunks']}; answer length (chars): {st['A_latency']['answer_chars']}\n")
if "B_robustness" in st:
    md.append("## API robustness\n" + pd.DataFrame(st["B_robustness"])[["case", "route", "expected", "status", "latency_s", "body_excerpt"]]
              .assign(body_excerpt=lambda d: d.body_excerpt.str.slice(0, 120).str.replace("|", "/").str.replace("\n", " ")).to_markdown(index=False) + "\n")
if "C_consistency" in st:
    c = st["C_consistency"]
    md.append(f"## Consistency\nidentical context on repeat: {sum(x['context_identical_across_2_calls'] for x in c)}/{len(c)}; "
              f"identical answers: {sum(x['answers_identical'] for x in c)}/{len(c)}; judged factually consistent: "
              f"{sum(bool(x['judge'].get('consistent')) for x in c)}/{len(c)}\n")
if "D_coverage" in st:
    d = pd.DataFrame(st["D_coverage"])
    found = d["found_rank"].notna()
    md.append(f"## Coverage (title query -> is that document retrieved?)\nfound in top-k: {found.sum()}/{len(d)} "
              f"({found.mean():.0%}); found at rank 1: {(d.found_rank == 1).sum()}/{len(d)}\n")
    md.append("By category:\n" + d.assign(found=found).groupby("category")["found"].agg(["sum", "count"]).to_markdown() + "\n")
    md.append("Not retrieved by own title:\n" + "\n".join(f"- [{r.doc_id}] {r.title}" for r in d[~found].itertuples()) + "\n")
    app = st.get("D_appearance_in_eval", {})
    md.append(f"Distinct documents that appeared in any retrieved context during the main run: {len(app)}\n")
    d.to_csv(RESULTS / "coverage.csv", index=False)

# source hit: did retrieval return a chunk from the document the question was generated from? (no judge)
import re as _re
def _docnum(src):
    m = _re.match(r"\s*(\d+)\s*-", src or "")
    return int(m.group(1)) if m else None
# identical duplicate uploads count as the same document
_DUP = {37: 17, 39: 28, 58: 43}
def _canon(n): return _DUP.get(n, n)
src_docs = items.set_index("id")["source_docs"]
def hit(row):
    want = {_canon(int(x)) for x in (src_docs.get(row["id"]) or [])}
    got = {_canon(_docnum(s)) for s in row["retrieved_sources"]}
    if not want: return None
    return len(want & got) / len(want)  # 1.0 = all source docs retrieved; 0.5 = one of two (multi-hop)
raw["source_hit"] = raw.apply(hit, axis=1)
h = raw.set_index("id")[["source_hit"]].join(items.set_index("id")[["type"] + (["phrasing"] if "phrasing" in items else [])]).dropna(subset=["source_hit"])
md.append("## Source-document hit rate in top-k (no judge needed)\n" + h.groupby("type")["source_hit"].agg(["mean", "count"]).round(3).to_markdown() + "\n")
if "phrasing" in h:
    md.append("By phrasing:\n" + h.groupby("phrasing")["source_hit"].agg(["mean", "count"]).round(3).to_markdown() + "\n")
if "E_phrasing" in st:
    e = st["E_phrasing"]
    sh = raw.set_index("id")["source_hit"]
    pairs = []
    for x in e:
        want = {_canon(int(d)) for d in src_docs[x["id"]]}
        got = {_canon(_docnum(s)) for s in x["formal_sources"]}
        pairs.append({"id": x["id"], "informal_hit": sh.get(x["id"]), "formal_hit": len(want & got) / len(want)})
    pdf = pd.DataFrame(pairs)
    md.append(f"## Phrasing sensitivity (same {len(pdf)} questions)\nsource hit with informal wording: {pdf.informal_hit.mean():.2f}; "
              f"with full-title wording: {pdf.formal_hit.mean():.2f}\n" + pdf.to_markdown(index=False) + "\n")

# retrieval structure (no judge needed)
if len(raw):
    def dup(r): return len(r["retrieved_contexts"]) - len(set(r["retrieved_contexts"]))
    raw["n_dup_chunks"] = raw.apply(dup, axis=1)
    raw["n_distinct_sources"] = raw["retrieved_sources"].apply(lambda s: len(set(x for x in s if x)))
    raw["routes_agree"] = raw.apply(lambda r: r.get("context_route_texts") == r["retrieved_contexts"], axis=1)
    md.append(f"## Retrieval structure\nqueries with >=1 duplicate chunk in top-k: {(raw.n_dup_chunks > 0).sum()}/{len(raw)}; "
              f"mean duplicate chunks/query: {raw.n_dup_chunks.mean():.2f}; mean distinct source docs/query: {raw.n_distinct_sources.mean():.2f}; "
              f"/v1/context returns the same chunks as the chat route: {raw.routes_agree.sum()}/{len(raw)}\n")
    sc_ = raw["retrieved_scores"].explode().dropna().astype(float)
    if len(sc_):
        md.append(f"Similarity score of retrieved chunks: min {sc_.min():.3f}, median {sc_.median():.3f}, max {sc_.max():.3f}\n")
        top1 = raw.set_index("id")["retrieved_scores"].apply(lambda s: max(s) if s else None)
        t1 = top1.to_frame("top1").join(items.set_index("id")["expected_behavior"])
        md.append("Top-1 similarity by expected behaviour (can a score threshold detect out-of-scope questions?):\n" + t1.groupby("expected_behavior")["top1"].describe()[["count", "mean", "min", "max"]].round(3).to_markdown() + "\n")

# ---------- abstention analysis: is "I don't know" caused by retrieval or by generation?
IDK = _re.compile(r"i don.?t know|not (contain|include|provide|mention)|no information|cannot (find|answer)|unable to|does not (contain|include|provide|mention|directly)|isn.?t (mentioned|provided)|not available in|don.?t have information", _re.I)
def _norm(t): return _re.findall(r"[a-z0-9]+", (t or "").lower())
def evidence_retrieved(it, r):
    """share of the generator's evidence quote(s) whose word 5-grams mostly appear in the retrieved chunks"""
    parts = [p for p in (it.get("evidence_quote") or "").split("||") if len(_norm(p)) >= 5]
    if not parts: return None
    ctx = " ".join(" ".join(_norm(c)) for c in r["retrieved_contexts"]); found = 0
    for p in parts:
        w = _norm(p); grams = {" ".join(w[i:i + 5]) for i in range(len(w) - 4)}
        found += bool(grams) and sum(g in ctx for g in grams) / len(grams) >= 0.5
    return found / len(parts)
it_by_id = items.set_index("id").to_dict("index")
ab = raw[["id", "answer", "retrieved_contexts"]].copy()
ab["expected"] = ab.id.map(lambda i: it_by_id[i]["expected_behavior"])
ab["type"] = ab.id.map(lambda i: it_by_id[i]["type"])
ab["abstain"] = ab.answer.str.contains(IDK)
ab["evidence_retrieved"] = ab.apply(lambda r: evidence_retrieved({**it_by_id[r.id], "id": r.id}, r) if r.id.startswith("G") else None, axis=1)
ans = ab[ab.expected == "answer"].copy()
ans["group"] = ans.type.str.replace(r"single_hop_.*", "single_hop", regex=True).str.replace("multi_hop_handcrafted", "multi_hop")
md.append("## Abstention ('I don't know') on answerable questions\n" + ans.groupby("group").abstain.agg(["sum", "count", "mean"]).round(2).to_markdown() + "\n")
sh = ans[ans.id.str.startswith("G") & (ans.group == "single_hop") & ans.evidence_retrieved.notna()]
md.append("Generated single-hop: was the evidence passage retrieved? vs. did the system abstain?\n" +
          pd.crosstab(sh.evidence_retrieved >= 0.5, sh.abstain, rownames=["evidence retrieved"], colnames=["abstained"]).to_markdown() + "\n")
ansj = ans.set_index("id").join(wide[[m for m in ("faithfulness", "factual_correctness", "answer_relevancy") if m in wide]])
md.append("Ragas means split by abstention (shows how abstentions distort averages):\n" +
          ansj.groupby("abstain")[[m for m in ("faithfulness", "factual_correctness", "answer_relevancy") if m in ansj]].agg(["mean", "count"]).round(3).to_markdown() + "\n")
ab.drop(columns=["retrieved_contexts"]).to_csv(RESULTS / "abstention_analysis.csv", index=False)

# ---------- documents never retrieved in ANY cached endpoint response (indexing check)
import glob as _glob
seen_docs = {}
for f in _glob.glob(str(RESULTS / "cache" / "*.json")):
    j = json.loads(open(f, encoding="utf-8").read()).get("json")
    if isinstance(j, dict):
        for c in j.get("contexts") or []:
            n = _docnum(c.get("source"))
            if n: seen_docs[n] = seen_docs.get(n, 0) + 1
ci = pd.read_csv(TESTSET / "corpus_index.csv")
never = ci[~ci.doc_id.isin(seen_docs)]
md.append(f"## Indexing check\nDistinct documents seen in any of {len(_glob.glob(str(RESULTS / 'cache' / '*.json')))} cached endpoint responses: {len(seen_docs)}/{len(ci)}. "
          f"Never retrieved (not even by exact title):\n" + "\n".join(f"- [{r.doc_id}] {r.title} ({r.category})" for r in never.itertuples()) + "\n")

# worst examples
for m in ("faithfulness", "factual_correctness", "context_recall"):
    if m in wide:
        w = wide.sort_values(m).head(5)
        md.append(f"## Lowest {m}\n" + "\n".join(f"- {i} ({r.type}) {r[m]:.2f}: {r.question[:140]}" for i, r in w.iterrows()) + "\n")

# charts
fig, ax = plt.subplots(figsize=(7, 3.2))
overall["mean"].plot.barh(ax=ax, color="#4C72B0"); ax.set_xlim(0, 1); ax.set_xlabel("mean score")
ax.set_title("Ragas metrics (mean over answerable questions)"); plt.tight_layout(); plt.savefig(RESULTS / "fig_overall.png", dpi=200)
fig, ax = plt.subplots(figsize=(8, 3.6))
wide.groupby("type_group")[metrics].mean().T.plot.bar(ax=ax); ax.set_ylim(0, 1); ax.set_ylabel("mean")
ax.set_title("Ragas metrics by question type"); plt.xticks(rotation=20, ha="right"); plt.tight_layout(); plt.savefig(RESULTS / "fig_by_type.png", dpi=200)
(RESULTS / "summary.md").write_text("\n".join(md))
print("\n".join(md))
