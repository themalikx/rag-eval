"""Step 1: download the document list + source files and extract plain text.
Writes data/doc_list.csv, data/papers/, data/texts/*.txt, testset/corpus_index.csv.
Makes NO requests to the RAG endpoint. Run: uv run scripts/01_prepare_corpus.py"""
import csv, difflib, io, re, sys, pathlib, zipfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import requests
from tqdm import tqdm
from src.common import DATA, TESTSET, env

DATA.mkdir(exist_ok=True)
# 1) document list
import argparse
ap = argparse.ArgumentParser(); ap.add_argument("--refresh", action="store_true", help="re-download list/zip and re-extract text")
args = ap.parse_args()
if args.refresh or not (DATA / "doc_list.csv").exists():
    r = requests.get(env("DOC_LIST_CSV_URL"), timeout=60); r.raise_for_status()
    (DATA / "doc_list.csv").write_bytes(r.content)
lines = (DATA / "doc_list.csv").read_text(encoding="utf-8-sig").splitlines()
start = next(i for i, l in enumerate(lines) if l.startswith("Num,"))  # sheet has a title row above the header
docs = list(csv.DictReader(io.StringIO("\n".join(lines[start:]))))
print(f"Document list: {len(docs)} rows")

# 2) papers.zip (resumable)
zp = DATA / "papers.zip"
url = env("PAPERS_ZIP_URL")
total = 0 if (DATA / "papers").exists() and not args.refresh else int(requests.head(url, timeout=60).headers.get("Content-Length", 0))
have = zp.stat().st_size if zp.exists() else 0
if (DATA / "papers").exists() and not args.refresh:
    total = have = 0  # already downloaded and extracted
if have < total:
    hdr = {"Range": f"bytes={have}-"} if have else {}
    with requests.get(url, stream=True, headers=hdr, timeout=120) as resp, open(zp, "ab") as f, \
         tqdm(total=total, initial=have, unit="B", unit_scale=True, desc="papers.zip", mininterval=20) as bar:
        resp.raise_for_status()
        for chunk in resp.iter_content(1 << 20):
            f.write(chunk); bar.update(len(chunk))
out = DATA / "papers"
if not out.exists():
    with zipfile.ZipFile(zp) as z:
        z.extractall(out)
files = sorted(p for p in out.rglob("*") if p.is_file() and not p.name.startswith(".") and "__MACOSX" not in p.parts)
print(f"Extracted files: {len(files)}")

# 3) text extraction
from pypdf import PdfReader
tdir = DATA / "texts"; tdir.mkdir(exist_ok=True)
rows = []
def norm(s): return re.sub(r"[^a-z0-9 ]", " ", s.lower())
titles = [norm(d.get("Title", "")) for d in docs]
for p in tqdm(files, desc="extract", mininterval=20):
    txt, pages = "", None
    cached = tdir / (p.stem + ".txt")
    if cached.exists() and cached.stat().st_size > 0 and not args.refresh:
        txt = cached.read_text(encoding="utf-8")
    else:
      try:
        if p.suffix.lower() == ".pdf":
            rd = PdfReader(str(p)); pages = len(rd.pages)
            txt = "\n".join((pg.extract_text() or "") for pg in rd.pages)
        elif p.suffix.lower() in (".txt", ".md", ".html", ".htm", ".json", ".xml"):
            txt = p.read_text(errors="ignore")
            if p.suffix.lower() in (".html", ".htm"):
                txt = re.sub(r"<script.*?</script>|<style.*?</style>", " ", txt, flags=re.S)
                txt = re.sub(r"<[^>]+>", " ", txt)
      except Exception as e:
        print("  could not read", p.name, e)
      txt = re.sub(r"[ \t]+", " ", txt)
      # PDFs with math fonts yield lone UTF-16 surrogates -> drop them
      txt = txt.encode("utf-8", errors="replace").decode("utf-8").replace("\ufffd", "")
      cached.write_text(txt, encoding="utf-8")
    # match file "NNN - Title.pdf" to a sheet row by title (sheet numbering has a duplicate 92)
    fnum = int(m.group(1)) if (m := re.match(r"(\d+)\s*-\s*", p.stem)) else None
    ftitle = norm(re.sub(r"^\d+\s*-\s*", "", p.stem))
    best, score = None, 0.0
    for i, t in enumerate(titles):
        if not t.strip(): continue
        a, b = " ".join(t.split()), " ".join(ftitle.split())
        s_ = 1.0 if (a.startswith(b) or b.startswith(a)) else difflib.SequenceMatcher(None, a, b).ratio()
        if s_ > score: best, score = i, s_
    d = docs[best] if best is not None else {}
    rows.append({"doc_id": fnum, "file": str(p.relative_to(out)), "ext": p.suffix.lower(), "pages": pages, "chars": len(txt),
                 "num": d.get("Num"), "title": d.get("Title"), "category": d.get("Category"), "match_score": round(score, 2)})

with open(TESTSET / "corpus_index.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys())); w.writeheader(); w.writerows(rows)
(TESTSET / "doc_list.csv").write_bytes((DATA / "doc_list.csv").read_bytes())
empty = [r["file"] for r in rows if r["chars"] < 500]
print(f"Wrote testset/corpus_index.csv ({len(rows)} files). Files with <500 chars of text: {len(empty)}")
for e in empty: print("   ", e)
