# LiteratureExplorer RAG endpoint: evaluation with Ragas

Black-box evaluation of XYZ Inc.'s LiteratureExplorer RAG endpoint (AI Engineering IC00BD87-3002, Assignment 2).

It has two parts:

1. **Ragas evaluation of the outputs** (retrieval and generation quality).
2. **System tests of the endpoint** (latency, error handling, consistency, coverage of the document collection).

The report is in `report/`. The test set, the raw endpoint responses and all scores are included, so the results can be checked without calling the endpoint again.

## Where to find things

| Path | Content |
|---|---|
| `report/` | The evaluation report (DOCX and PDF) |
| `testset/testset.json`, `testset.csv` | **Final test set, 100 questions**: id, type, question, reference answer, source document(s) |
| `results/raw_responses.jsonl` | **Raw endpoint responses** for the 100 questions (both routes, with latency) |
| `results/system_tests.json` | Raw responses and results of the system tests |
| `results/summary.md` | All result tables |
| `results/ragas_scores_*.jsonl`, `behaviour_judgements.jsonl` | Judge scores per question |
| `results/cache/`, `request_log.jsonl` | Every endpoint request and response (465 requests in total) |
| `scripts/` | The evaluation steps, run in order (see below) |
| `src/` | Shared code: endpoint client with cache and rate limit, judge setup, parsing |

Other files in `testset/` show how the test set was built: the generated candidates, the excluded questions with reasons, and the rewrites.

## Setup

You need Python 3.11 or newer and [uv](https://docs.astral.sh/uv/). The judge models (Lehmus AI) are only reachable from the University of Oulu network or VPN.

```bash
cp .env.example .env      # fill in the URLs, keys and model IDs
uv sync
```

## Running the evaluation

Run the steps in order. Each step is cached and can be re-run safely: no endpoint request or judge call is repeated.

```bash
uv run scripts/00_smoke_test.py          # optional: checks endpoint, models and judge
uv run scripts/01_prepare_corpus.py      # downloads the document list and papers, extracts text
uv run scripts/02_generate_testset.py    # generates questions, adds the edge cases
uv run scripts/02b_informal_style.py     # rewrites questions in informal wording
uv run scripts/03_query_endpoint.py      # sends the 100 questions to both routes
uv run scripts/04_system_tests.py        # latency, API robustness, consistency, coverage
uv run scripts/05_ragas_eval.py          # Ragas metrics, behaviour rubric, judge agreement
uv run scripts/06_analyze.py             # builds results/summary.md, CSVs and figures
uv run scripts/07_report_figure.py       # Figure A1 of the report
```

To **re-analyse without any API access**, run only steps 06 and 07.

Optional parameters (defaults shown):

| Script | Parameters |
|---|---|
| `01_prepare_corpus.py` | `--refresh` to download and extract again |
| `02_generate_testset.py` | `--single 50 --multi 20 --seed 7 --overgen 1.4` |
| `04_system_tests.py` | `--skip B C D E` to skip test groups |
| `05_ragas_eval.py` | `--judge large --noise 30 --agreement 20 --workers 4`, and `--limit N` for a quick trial |

## Method in brief

**Test set (100 questions).**
- 70 generated questions: 50 about one paper and 20 comparing two papers, from random passages of 79 papers across all 28 categories. GPT-OSS-120B generated them and Gemma4 reviewed them. They were then rewritten in informal wording, because quoting the full paper title makes retrieval too easy.
- 30 edge-case questions (`testset/handcrafted.json`): off-topic, papers not in the collection, false premises, ambiguous questions, prompt injection, Finnish and German, typos, and questions about the collection as a whole.

**Ragas metrics** on the 87 questions that have a reference answer, with GPT-OSS-120B as judge:
- Retrieval: Context Precision (with reference), Context Recall.
- Generation: Faithfulness, Answer Relevancy, Factual Correctness (F1), and Noise Sensitivity on 30 questions.

The questions without a reference answer (refuse, clarify, resist injection) are judged with a pass/fail rubric instead.

**Judge check.** Gemma4 re-scored 20 questions. Faithfulness and Context Recall agree closely (r = 0.94 and identical); Factual Correctness agrees less (r = 0.66) and is indicative only.

**System tests.** Latency, 22 API robustness cases, repeatability (6 questions, 3 runs each), coverage (one exact-title query per document) and sensitivity to wording (15 questions in two wordings).

## Endpoint usage rules

`src/common.py` enforces the rules from the assignment: at most 2 requests in parallel, back-off on HTTP 429 and 5xx errors, and a hard cap on the total number of requests. The evaluation used 465 of the allowed 1,000.

## Known limitations

- One run per question, although the endpoint's answers vary between runs.
- Reference answers are LLM-generated and were not checked by human experts.
- The judge is an LLM. Two judges agreeing does not prove the scores are correct.
- "Evidence retrieved" is a word-overlap estimate, not an exact match.
- Ragas' disk cache ignores the model name, so this repository uses one cache folder per judge model.
