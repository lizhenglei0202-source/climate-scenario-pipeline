#!/usr/bin/env python3
"""List OpenAlex articles (2000-2025) whose title or abstract names an RCP or SSP scenario.
Usage: list_candidates.py OUTDIR oa|closed
No API key is sent, so cursor paging is not available; page-number paging is used instead (10,000 results per query at most),
and the years are cut into slices that each stay under that limit.
Resumable: slice and page are kept in OUTDIR/state_<part>.json; rows are appended to OUTDIR/candidates_<part>.csv.
Stops by itself when the day's free request budget is nearly used up."""
import urllib.request, urllib.parse, urllib.error, json, time, csv, os, sys, datetime
OUT, PART = sys.argv[1], sys.argv[2]
UA = {"User-Agent": "Mozilla/5.0 (research-script)"}
Q = ('"representative concentration pathway" OR "shared socioeconomic pathway" OR "RCP8.5" OR "RCP4.5" OR "RCP2.6" OR '
     '"RCP 8.5" OR "RCP 4.5" OR "RCP 2.6" OR "SSP5-8.5" OR "SSP2-4.5" OR "SSP1-2.6" OR "SSP3-7.0" OR "SSP585" OR "SSP245" OR "SSP126"')
SLICES = ["2000-2022", "2023-2025"]
def flt(sl): return f"publication_year:{sl},type:article,open_access.is_oa:{'true' if PART == 'oa' else 'false'},title_and_abstract.search:{Q}"
SF, CF = os.path.join(OUT, f"state_{PART}.json"), os.path.join(OUT, f"candidates_{PART}.csv")
st = json.load(open(SF)) if os.path.exists(SF) else {"slice": 0, "page": 1, "n": 0, "done": False}
if st["done"]: sys.exit("already complete")
new = not os.path.exists(CF)
fh = open(CF, "a", newline="", encoding="utf-8"); w = csv.writer(fh)
if new: w.writerow(["openalex_id", "doi", "year", "title", "is_oa", "oa_status", "oa_url", "pdf_url", "journal", "field"])
print(datetime.datetime.now(), "start", PART, st["n"], flush=True)
while st["slice"] < len(SLICES):
    u = "https://api.openalex.org/works?" + urllib.parse.urlencode({"filter": flt(SLICES[st["slice"]]), "per-page": 200, "page": st["page"],
        "select": "id,doi,publication_year,title,open_access,best_oa_location,primary_location,primary_topic"})
    d = None
    for k in range(3):
        time.sleep(2.5)
        try:
            r = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=120)
            left = float(r.headers.get("x-ratelimit-remaining-usd") or 1); d = json.load(r); break
        except urllib.error.HTTPError as e:
            print("HTTP", e.code, e.read()[:200], flush=True)
            if e.code in (401, 403): sys.exit("budget used up or key required; rerun later to resume")
            time.sleep(20 * (k + 1))
        except Exception as e:
            print("retry", k, e, flush=True); time.sleep(20 * (k + 1))
    if d is None: sys.exit("gave up; rerun to resume")
    for x in d["results"]:
        oa = x.get("open_access") or {}; b = x.get("best_oa_location") or {}; p = (x.get("primary_location") or {}).get("source") or {}
        t = ((x.get("primary_topic") or {}).get("field") or {}).get("display_name") or ""
        w.writerow([x["id"].rsplit("/", 1)[-1], (x.get("doi") or "").replace("https://doi.org/", "").lower(), x.get("publication_year"),
                    (x.get("title") or "").replace("\n", " "), oa.get("is_oa"), oa.get("oa_status"), oa.get("oa_url") or "", b.get("pdf_url") or "", p.get("display_name") or "", t])
    fh.flush()
    st["n"] += len(d["results"]); cnt = d["meta"]["count"]; st.setdefault("counts", {})[SLICES[st["slice"]]] = cnt
    if cnt > 10000: sys.exit(f"slice {SLICES[st['slice']]} has {cnt} results, over the 10,000 limit; cut it finer")
    if st["page"] * 200 >= cnt or not d["results"]: st["slice"] += 1; st["page"] = 1
    else: st["page"] += 1
    json.dump(st, open(SF, "w"))
    if st["n"] % 2000 == 0: print(st["n"], st["counts"], "budget left", left, flush=True)
    if left < 0.003 and st["slice"] < len(SLICES): sys.exit(f"stopped at {st['n']} ({st['counts']}): daily budget nearly used; rerun tomorrow to resume")
st["done"] = True; json.dump(st, open(SF, "w")); print("done", PART, st["n"], flush=True)
