"""Mark which candidate articles are already in the archive (by DOI, then by title).
Usage: python match_to_corpus.py <folder with corpus/corpus_papers.csv> <candidates csv> [...]"""
import pandas as pd, re, sys, unicodedata, collections
S = sys.argv[1]; cands = sys.argv[2:]
c = pd.read_csv(f"{S}/corpus/corpus_papers.csv", dtype=str)
def norm(t):
    if not isinstance(t, str): return ""
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", t)
def fn_parts(fn):
    b = re.sub(r"\.pdf$", "", fn, flags=re.I); p = b.split(" - ")
    if len(p) >= 3 and re.fullmatch(r"\d{4}", p[1].strip()): return p[1].strip(), " - ".join(p[2:])
    return None, b
fp = c["File Name"].map(fn_parts); c["fn_year"] = [a for a, b in fp]; c["fn_title"] = [b for a, b in fp]
c["nt"] = c.title.map(norm); c["nft"] = c.fn_title.map(norm)
c["year2"] = c.year.where(c.year.fillna("").str.fullmatch(r"\d{4}"), c.fn_year)
dois = set(c.doi_norm.dropna()); full = set(x for x in c.nt if len(x) >= 25)
pref = collections.defaultdict(set)
for x in c.nft:
    if len(x) >= 25: pref[len(x)].add(x)
Ls = sorted(pref)
def hit(doi, title):
    if isinstance(doi, str) and doi in dois: return "doi"
    n = norm(title)
    if len(n) >= 25:
        if n in full: return "title"
        for L in Ls:
            if L > len(n): break
            if n[:L] in pref[L]: return "file-name title"
    return ""
print("corpus", len(c), "year known (metadata or file name)", c.year2.notna().sum())
c[["File Name", "title", "doi_norm", "year2", "journal", "screen", "field", "n_scen"]].to_csv(f"{S}/corpus/corpus_list_clean.csv", index=False)
for f in cands:
    d = pd.read_csv(f, dtype=str).drop_duplicates("openalex_id")
    d["in_corpus"] = [hit(a, b) for a, b in zip(d.doi, d.title)]
    print(f, len(d), d.in_corpus.replace("", "not in corpus").value_counts().to_dict())
    t = d.assign(inc=d.in_corpus != "").groupby("year").inc.agg(["size", "sum"]); t["share"] = (t["sum"] / t["size"]).round(3); print(t.to_string())
    d.to_csv(f.replace(".csv", "_matched.csv"), index=False)
