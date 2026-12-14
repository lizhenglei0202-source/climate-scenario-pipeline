#!/usr/bin/env python3
"""Check extraction output: every line parses, required fields exist, every quotation occurs in its pack.
Usage: python3 check_records.py <result.jsonl> <packs dir>
Prints one line per problem and a final count; exit code 1 if any problem.
"""
import json, os, re, sys

PAPER = ["key", "doi", "runs_forward_scenario", "borderline_type", "decision_quote", "scenarios",
         "many_combinations", "study_location", "confidence", "note", "summary", "study_domain",
         "climate_models", "cmip_generation", "high_emission_framing", "scenario_choice_reason"]
SCEN = ["name", "quote", "description", "model_name", "spatial_resolution", "model_time_span", "time_horizon",
        "outputs", "timeseries_variables", "net_zero", "warming", "carbon_budget", "ar6_category", "scenario_source"]
norm = lambda s: re.sub(r"[^0-9a-z]+", "", (s or "").lower())


def quotes(o):
    yield "decision_quote", o.get("decision_quote")
    for i, s in enumerate(o.get("scenarios") or []):
        yield f"scenario{i}.quote", s.get("quote")
        for j, x in enumerate(s.get("outputs") or []):
            yield f"scenario{i}.output{j}.quote", x.get("quote")
        for f in ("net_zero", "warming", "carbon_budget", "ar6_category"):
            if isinstance(s.get(f), dict): yield f"scenario{i}.{f}.quote", s[f].get("quote")
    for f in ("high_emission_framing", "scenario_choice_reason"):
        if isinstance(o.get(f), dict): yield f"{f}.quote", o[f].get("quote")


res, packs = sys.argv[1], sys.argv[2]
bad = n = 0
for ln, line in enumerate(open(res, encoding="utf-8"), 1):
    if not line.strip(): continue
    n += 1
    try: o = json.loads(line)
    except Exception as e:
        print(f"line {ln}: does not parse ({e})"); bad += 1; continue
    k = o.get("key", "?")
    miss = [f for f in PAPER if f not in o]
    miss += [f"scenario{i}.{f}" for i, s in enumerate(o.get("scenarios") or []) for f in SCEN if f not in s]
    if miss: print(f"{k}: missing {', '.join(miss)}"); bad += 1
    p = os.path.join(packs, k + ".txt")
    if not os.path.exists(p): print(f"{k}: no pack"); bad += 1; continue
    pack = norm(open(p, encoding="utf-8").read())
    for where, q in quotes(o):
        if q and norm(q) not in pack: print(f"{k}: {where} not found in pack"); bad += 1
print(f"{n} records, {bad} problems")
sys.exit(1 if bad else 0)
