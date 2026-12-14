"""Normalise a scenario name to a family (e.g. SSP2-4.5), a generation (SRES, RCP, SSP) and a forcing level."""
import re

DASH = str.maketrans({"–": "-", "—": "-", "‐": "-", "‑": "-", "−": "-", "×": "x"})

def family(name):
    """Assign a scenario family from the scenario name as written in the paper."""
    s = str(name).lower().translate(DASH)
    t = re.sub(r"[\s_\-/]", "", s)
    m = re.search(r"ssp([1-5])(?:rcp)?(1\.?9|2\.?6|3\.?4|4\.?5|6\.?0|7\.?0|8\.?5)", t)
    if m:
        f = m.group(2).replace(".", "")
        return "SSP%s-%s.%s" % (m.group(1), f[0], f[1])
    m = re.search(r"rcp(2\.?6|4\.?5|6\.?0|8\.?5|1\.?9|3\.?4|7\.?0|3pd|6(?!\d)|3(?!\d))", t)
    if m:
        f = {"3pd": "26", "6": "60", "3": "26"}.get(m.group(1).replace(".", ""), m.group(1).replace(".", ""))
        return "RCP%s.%s" % (f[0], f[1])
    m = re.search(r"ssp([1-5])", t)
    if m:
        return "SSP%s (no forcing level)" % m.group(1)
    m = re.search(r"\b(?:sr)?(a1b|a1fi|a1f1|a1t|a2|b1|b2|a1)[a-c]?\b", s)
    if m:
        return "SRES " + m.group(1).upper().replace("A1F1", "A1FI")
    if "sres" in s:
        return "SRES other"
    if re.search(r"is92", t):
        return "IS92"
    if re.search(r"\d\s?x\s?co2|1pctco2|abrupt|doubl\w* (of )?(atmospheric )?co2|co2 doubling", s):
        return "Idealised CO2 experiment"
    if re.search(r"baseline|\bbau\b|business.?as.?usual|\bref\b|reference|no.?policy|current polic|status quo|\bcontrol\b", s):
        return "Baseline or reference (named)"
    if re.search(r"1\.5\s*°?\s*c\b|1\.5 ?degree", s):
        return "1.5C warming level"
    if re.search(r"(?<![\d.])2(\.0)?\s*°?\s*c\b|(?<![\d.])2 ?degree", s):
        return "2C warming level"
    if re.search(r"\d(\.\d)?\s*°\s*c|\d ?degree|warming|temperature (increase|rise)", s):
        return "Other warming level"
    if re.search(r"net.?zero|carbon.?neutral|\bndc\b|paris|pledge", s):
        return "Policy target (named)"
    return "Study-specific"

def generation(f):
    for g in ("SSP", "RCP", "SRES"):
        if f.startswith(g):
            return g
    return "IS92" if f == "IS92" else "Non-standard"

HIGH85 = {"RCP8.5", "SSP5-8.5"}
LEVEL = {}
for f in ("RCP8.5", "SSP5-8.5", "SSP3-8.5", "SSP2-8.5"): LEVEL[f] = "8.5"
for f in ("SSP3-7.0", "RCP7.0"): LEVEL[f] = "7.0"
for f in ("RCP6.0", "SSP4-6.0", "SSP3-6.0", "SSP2-6.0"): LEVEL[f] = "6.0"
for f in ("RCP4.5", "SSP2-4.5", "SSP1-4.5", "SSP3-4.5", "SSP5-4.5"): LEVEL[f] = "4.5"
for f in ("SSP4-3.4", "SSP5-3.4"): LEVEL[f] = "3.4"
for f in ("RCP2.6", "SSP1-2.6", "SSP2-2.6"): LEVEL[f] = "2.6"
for f in ("SSP1-1.9", "SSP2-1.9", "RCP1.9"): LEVEL[f] = "1.9"
ORDER = ["1.9", "2.6", "3.4", "4.5", "6.0", "7.0", "8.5"]
