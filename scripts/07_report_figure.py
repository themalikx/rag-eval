"""Step 7: figure used in the report appendix (no API calls).
Run: uv run scripts/07_report_figure.py  ->  results/fig_abstention.png"""
import json, sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from src.common import RESULTS, TESTSET

items = pd.DataFrame(json.load(open(TESTSET / "testset.json"))).set_index("id")
ab = pd.read_csv(RESULTS / "abstention_analysis.csv").set_index("id")
ab = ab[ab.expected.isin(["answer", "correct_premise"])]  # same set as Table A1 (questions with a reference)
grp = lambda i: ("Generated\nsingle-paper" if items.loc[i, "type"] != "multi_hop" else "Generated\ntwo-paper") if i.startswith("G") else "Hand-crafted"
ab["group"] = [grp(i) for i in ab.index]
rate = ab.groupby("group").abstain.agg(["mean", "count"]).reindex(["Generated\nsingle-paper", "Generated\ntwo-paper", "Hand-crafted"])

sh = ab[ab.index.str.startswith("G") & (ab.group == "Generated\nsingle-paper") & ab.evidence_retrieved.notna()]
ct = pd.crosstab(sh.evidence_retrieved >= 0.5, sh.abstain).reindex(index=[True, False], columns=[False, True], fill_value=0)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(9, 3.2), gridspec_kw={"width_ratios": [1, 1.2]})
a1.bar(range(3), rate["mean"] * 100, color=["#4C72B0", "#C44E52", "#8C8C8C"])
for x, (m, n) in enumerate(zip(rate["mean"], rate["count"])):
    a1.text(x, m * 100 + 2, f"{m:.0%}\n(n={n})", ha="center", fontsize=8)
a1.set_xticks(range(3)); a1.set_xticklabels(rate.index, fontsize=8); a1.set_ylim(0, 80)
a1.set_ylabel("“I don't know” answers (%)", fontsize=8); a1.set_title("Abstention on questions with a reference", fontsize=9)
labels = ["evidence passage\nretrieved", "evidence passage\nNOT retrieved"]
a2.barh([0, 1], ct[False], color="#55A868", label="answered")
a2.barh([0, 1], ct[True], left=ct[False], color="#C44E52", label="“I don't know”")
for y in (0, 1):
    a2.text(ct[False].iloc[y] / 2, y, str(ct[False].iloc[y]), va="center", ha="center", color="white", fontsize=8)
    if ct[True].iloc[y]:
        a2.text(ct[False].iloc[y] + ct[True].iloc[y] / 2, y, str(ct[True].iloc[y]), va="center", ha="center", color="white", fontsize=8)
a2.set_yticks([0, 1]); a2.set_yticklabels(labels, fontsize=8); a2.invert_yaxis()
a2.set_xlabel("generated single-paper questions", fontsize=8); a2.legend(fontsize=7, loc="lower right")
a2.set_title("Abstention follows retrieval, not generation", fontsize=9)
for a in (a1, a2):
    a.spines[["top", "right"]].set_visible(False); a.tick_params(labelsize=8)
plt.tight_layout(); plt.savefig(RESULTS / "fig_abstention.png", dpi=220)
print("saved results/fig_abstention.png")
