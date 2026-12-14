# Extraction instructions

Extract information from each paper independently. Do not use any earlier records of these papers.

## Input
One reading pack per paper. Most packs hold the opening of the paper (title, abstract) and the passages that mention
scenarios, projections, future periods or emissions; some packs, marked [FULL TEXT], hold the first 40,000 characters
of the paper. The reference list has been removed. In a [FULL TEXT] pack, if the text shows no future scenario or
projection, the answer is `no`.

## Task
Answer three questions about the paper, using only the text in the pack.

1. **Does the study run at least one forward-looking scenario of its own?**
   - `yes`: the study uses a named set of assumptions about future forcing, emissions, climate, policy, land use or
     socioeconomic conditions to drive its own model or calculation, and reports a result for it.
   - `no`: review papers; studies that only analyse observations or the past; palaeoclimate; experiments on other
     planets or idealised worlds; field or laboratory warming treatments; studies that mention scenarios only when
     citing other work.
   - `borderline`: the study runs its own forward-looking calculation, but of one of these kinds. Set
     `borderline_type` to the matching value and still list the runs under question 2:
     - `idealised_forcing`: idealised CO2 or forcing experiments (1% per year CO2, 2xCO2, 4xCO2, abrupt changes).
     - `sensitivity_perturbation`: uniform perturbations without a named future scenario (for example +1 °C,
       +10% precipitation, or sampled changes within projection bounds).
     - `intervention_present_climate`: planned interventions, management or technology options evaluated
       under present-day climate and with no future period.
     - `reuse_of_existing_projections`: the study only re-plots or re-tabulates projections produced by others
       (for example values read from a scenario database) without its own model or calculation.
     - `other`: any other doubtful case; explain in `note`.
   - `unclear`: the pack does not show enough to decide.
   Give one quotation that supports the answer.
   Re-analysing existing climate-model output with the study's own impact model or calculation is `yes`.

2. **Which scenarios does the study run?** List every one, in the form the paper writes it.
   - Count a scenario when the study drives its own model or calculation with it and reports a result for it.
   - Do not count scenarios that appear only in the introduction or in citations of other studies, historical
     or control runs, or the present-day baseline period used only for comparison.
   - A named reference or baseline scenario that extends into the future (for example "BAU to 2050") counts.
   - When a study combines several dimensions (for example SSP2-4.5 with three land-use variants), list each
     combination the paper reports results for; if there are more than 12, list the dimensions instead and mark
     `many_combinations: true`.
   - For each scenario give one short quotation from the pack that shows the study ran it.

3. **Where is the study located?** The country, region or "global", as the paper states it.

4. **For each scenario listed under question 2**, also record (empty string when the pack does not say):
   - `description`: one sentence on what the scenario assumes, in the paper's terms.
   - `model_name`: the model(s) the study runs with it (impact, energy, crop, hydrological model …).
   - `spatial_resolution`: the model's spatial resolution as stated (for example "0.5°", "1 km", "county").
   - `model_time_span`: the simulated period (for example "2006–2100").
   - `time_horizon`: the future period(s) the results are reported for (for example "2041–2070, 2071–2100").
   - `outputs`: up to three main results for this scenario, each `{"variable": "...", "value": "...",
     "description": "...", "quote": "..."}`; value as written with its unit, quote verbatim (≤40 words).
   - `timeseries_variables`: the key variables the study reports over time, as a short list.
   - `net_zero`: only when the pack itself states a year in which emissions reach net zero (or carbon neutrality)
     in this scenario: `{"year": "...", "gas": "CO2" | "GHG" | "unspecified", "scope": "global" | "<country or
     region>", "kind": "model result" | "target imposed as assumption", "quote": "..."}`; otherwise `null`.
     Never infer it from the scenario name.
   - `warming`: a temperature target or a warming result the pack states for this scenario, with its quote
     (`{"value": "...", "quote": "..."}`), otherwise `null`.
   - `carbon_budget`: a carbon budget or cumulative emissions the pack states for this scenario, with its quote,
     otherwise `null`.
   - `ar6_category`: an IPCC AR6 category (C1–C8) only if the pack names it, with its quote, otherwise `null`.
   These four fields record what the paper says; nothing is looked up or inferred from the scenario name.
   - `scenario_source`: `standard` (used as published: SSP, RCP, SRES, IEA, NGFS …), `modified_standard` (a
     standard scenario changed by the authors), `own` (designed by the authors), or `unclear`.

5. **Once per paper**, also record (empty string, empty list or `null` when the pack does not say):
   - `study_domain`: `mitigation` (emissions, energy or climate-policy pathways), `impact` (effects of climate
     change on a sector or system), `adaptation`, `land_use`, or `other`; when several apply, list them with the
     main one first.
   - `climate_models`: the global or regional climate models named, as a list.
   - `cmip_generation`: `CMIP3`, `CMIP5`, `CMIP6`, several, or empty, only as stated in the pack.
   - `high_emission_framing`: if the paper calls RCP8.5, SSP5-8.5 or another high-emission scenario
     "business as usual", "no policy", "current trajectory" or similar: `{"wording": "...", "quote": "..."}`,
     otherwise `null`.
   - `scenario_choice_reason`: the reason the paper gives for choosing its scenarios, with its quote
     (`{"reason": "...", "quote": "..."}`), otherwise `null`.
   And once per paper: `summary`: two or three sentences on what the study does and finds.

## Rules for frequent doubtful cases
- **Own calculation on existing model output** (indices, extremes, time of emergence, emulators, downscaled or
  bias-corrected data sets made by the authors): `yes`. Only re-plotting values produced by others is
  `reuse_of_existing_projections`.
- **Global warming levels** (for example 1.5 °C, 2 °C, 4 °C) used to report results: `yes`. List each level as a
  scenario, and also list the emission scenario the levels were taken from if the pack names it.
- **Climate models, ensemble members or time slices** are not scenarios. Under one emission scenario, list that
  emission scenario once and name the models or periods in `note`. If the paper names its runs after climate
  models and names no emission scenario, list the runs as the paper names them and say so in `note`.
- **A scenario the pack refers to but does not name** (for example "three emission scenarios"): list one entry per
  scenario as "unnamed scenario 1", "unnamed scenario 2" … with the quote, and set confidence to `medium` or `low`.
- **Laboratory, mesocosm, chamber or field treatments**, even when set to RCP or SSP levels: `no`.
- **Stories or scenarios written by stakeholders or experts** with no model or calculation: `borderline`, `other`.
- **Perspective, protocol or design papers** that propose experiments but report no result: `no`.
- **Exactly 12 combinations or fewer**: list each combination.
- **A pack holding several articles** (for example a journal issue): extract only the article whose DOI matches
  the pack header, and say so in `note`.
- **The pack is only a title page, an abstract cut short, or a different article than its DOI**: `unclear`,
  confidence `low`, and say which in `note`.

## Output
One JSON object per paper, one per line (JSONL), with exactly these fields:

```
{"key": "...", "doi": "...",
 "runs_forward_scenario": "yes" | "no" | "borderline" | "unclear",
 "borderline_type": "" | "idealised_forcing" | "sensitivity_perturbation" | "intervention_present_climate" | "reuse_of_existing_projections" | "other",
 "decision_quote": "...",
 "scenarios": [{"name": "...", "quote": "...", "description": "...", "model_name": "...",
                "spatial_resolution": "...", "model_time_span": "...", "time_horizon": "...",
                "outputs": [{"variable": "...", "value": "...", "description": "...", "quote": "..."}],
                "timeseries_variables": ["..."], "net_zero": null,
                "warming": null, "carbon_budget": null, "ar6_category": null,
                "scenario_source": "standard"}],
 "summary": "...",
 "study_domain": ["impact"], "climate_models": ["..."], "cmip_generation": "",
 "high_emission_framing": null, "scenario_choice_reason": null,
 "many_combinations": false,
 "study_location": "...",
 "confidence": "high" | "medium" | "low",
 "note": "anything the reader should know, or empty"}
```

Quotations are copied from the pack, at most 40 words each. Do not add scenarios from general knowledge.
If `runs_forward_scenario` is `no` or `unclear`, `scenarios` is an empty list and `borderline_type` is empty.

