#!/usr/bin/env python3
"""Prepare the full text of each paper for reading: the reference list is removed, and the opening (title, abstract)
and every passage on scenarios, projections or future periods are brought together in one plain-text file (a pack).
Usage: python3 build_reading_packs.py <ft dir with list.csv and txt/> <out packs dir> <csv with 'File Name' column> [max_papers]
"""
import csv, gzip, os, re, sys
ft, out, sel = sys.argv[1], sys.argv[2], sys.argv[3]
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 0
KEY = re.compile(r"scenario|rcp|ssp\s*-?\d|sres|\ba1b\b|\ba2\b|\bb1\b|\bb2\b|projection|projected|future|20[3-9]\d|2100|"
                 r"warming level|1\.5\s*°|2\s*°c|baseline|business.as.usual|pathway|cmip|emission", re.I)
want = {r["File Name"] for r in csv.DictReader(open(sel, encoding="utf-8-sig"))}
rows = [r for r in csv.DictReader(open(os.path.join(ft, "list.csv"), encoding="utf-8")) if r["File Name"] in want]
os.makedirs(out, exist_ok=True); n = 0
for r in rows:
    p = os.path.join(ft, "txt", r["key"] + ".txt.gz")
    if not os.path.exists(p): continue
    t = gzip.open(p, "rt", encoding="utf-8").read().replace("­", "")
    t = re.sub(r"-\n(?=[a-z])", "", t)
    low = t.lower()
    m = [x.start() for x in re.finditer(r"\n\s*(references|bibliography|literature cited|works cited)\s*\n", low)]
    if m and m[-1] > 0.45 * len(t): t = t[:m[-1]]
    head = re.sub(r"\s+", " ", t[:2500])
    body_src = re.sub(r"\s+", " ", t[2500:])
    # windows of +-700 characters around every mention of a scenario name, a scenario word or a
    # future period, merged where they overlap; the windows nearest the strongest cues are kept first.
    NAMED = re.compile(r"scenario|rcp\s*-?\s*\d|ssp\s*-?\s*\d|\bsres\b|\ba1b\b|\ba2\b|\bb1\b|\bb2\b|warming level|"
                       r"business.as.usual|\bbau\b|baseline|pathway|projection|20[4-9]\d|2100", re.I)
    spans = []
    for m in NAMED.finditer(body_src):
        a, b = max(0, m.start() - 700), min(len(body_src), m.end() + 700)
        if spans and a <= spans[-1][1]: spans[-1][1] = max(spans[-1][1], b); spans[-1][2] += 1
        else: spans.append([a, b, 1])
    strong = re.compile(r"rcp\s*-?\s*\d|ssp\s*-?\s*\d|\bsres\b|scenario", re.I)
    ranked = sorted(spans, key=lambda z: (-len(strong.findall(body_src[z[0]:z[1]])), -z[2], z[0]))
    keep, size = [], 0
    for a, b, _ in ranked:
        if size + (b - a) > 24000: continue
        keep.append((a, b)); size += b - a
    body = "\n\n".join(body_src[a:b] for a, b in sorted(keep))
    with open(os.path.join(out, r["key"] + ".txt"), "w", encoding="utf-8") as fh:
        fh.write(f"KEY: {r['key']}\nDOI: {r['doi']}\nFILE: {r['File Name']}\n\n[OPENING]\n{head}\n\n[PASSAGES]\n{body}\n")
    n += 1
    if mx and n >= mx: break
print("packs written", n)
