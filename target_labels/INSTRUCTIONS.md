# Task: label scenarios of climate-mitigation studies

Input file: one batch of records taken from published papers. A line starting with `## P<n>` introduces a paper (place studied, short summary). Each following line is one scenario of that paper:
`P<n>.<i> | name: … | desc: … | quote: … | netzero: … | warming: … | outputs: …`
(`quote` is a verbatim sentence from the paper; `netzero` / `warming` appear only when the paper states them.)

For EVERY scenario line write exactly one output line, tab-separated, 4 columns:
`<sid>\t<labels>\t<outcomes>\t<evidence>`

## Column 2: labels (one or more codes, comma-separated)
Judge only from what the record says. Never infer a target from general knowledge about a scenario name.
- `T15`  the scenario is defined by limiting warming to 1.5 °C (stated in the record).
- `T2`   the scenario is defined by limiting warming to 2 °C / "well below 2 °C" / the Paris temperature goal (stated in the record). A carbon budget counts only when the record ties it to 1.5 or 2 °C.
- `NZ`   the scenario is defined by reaching net-zero emissions / carbon neutrality / climate neutrality (global, national, regional, city, sector or company) — with or without a year.
- `NDC`  the scenario implements Nationally Determined Contributions, international pledges, or announced/stated national pledges (e.g. "NDC scenario", "pledges", IEA STEPS/APS, "China's 2030 carbon peak commitment").
- `POL`  the scenario implements another officially adopted quantitative target or plan of a government or international body that is not covered above (e.g. a legislated 80 % reduction by 2050, EU Fit for 55, a national renewable-share target, IMO/ICAO goals, a five-year plan target). Policies merely proposed by the authors do NOT count.
- `LOWF` the scenario is a standard low-forcing scenario named only by its label (RCP2.6, RCP1.9, SSP1-2.6, SSP1-1.9, SSPx-2.6, SSPx-1.9) and the record does not itself state a temperature or net-zero target. If the record does state the target, use T2/T15/NZ instead of LOWF.
- `BASE` baseline, reference, business as usual, current policies, no policy, historical trend continuation.
- `OTHER` anything else: author-designed policy or technology cases, sensitivity cases, other standard scenarios (RCP4.5, SSP2-4.5, SSP5-8.5 …), impact-only cases.
Combinations are allowed for target codes (e.g. `T15,NZ`). `BASE` and `OTHER` are used alone. When in doubt between a target code and OTHER, choose OTHER.

## Column 3: outcomes (codes, comma-separated, from the `outputs` field only; `-` if empty or none fits)
`E` emissions of greenhouse gases or CO2 · `N` energy supply, demand, mix, capacity, fuels, electricity · `C` cost, price, investment, carbon price, abatement cost · `J` economy and society: GDP, welfare, employment, jobs, income, trade · `T` temperature, warming, forcing, concentrations, climate variables · `H` air pollutants, air quality, health, mortality · `L` land, forest, crops, food, water, biodiversity · `R` carbon removal: CCS, BECCS, DAC, sequestration, sinks · `O` other.

## Column 4: evidence
For any of T15, T2, NZ, NDC, POL: copy 3–15 consecutive words EXACTLY (character for character) from that scenario's own line that justify the label. It is checked by program; a snippet that is not a substring of the line voids the label. For LOWF, BASE, OTHER write `-`.

## How to work
- Read the whole batch file in consecutive parts (use offset/limit; lines are long). Do not skip lines. Do not write a script that labels by keywords: read and judge each scenario yourself.
- Append your output lines to the output file as you go (e.g. every 100–150 scenarios with a heredoc `cat >> file <<'EOF'`), in input order.
- At the end run `python target_labels/check_labels.py <batch>`; fix every reported problem (missing sid, bad code, evidence not found) and rerun until it reports OK.
- Final reply: one line with the number of scenarios labelled and the count per label. Nothing else.
