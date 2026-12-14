# Data

## Released dataset

`scenario_records.jsonl.gz` holds one JSON object per paper. `climate_scenarios_dataset.xlsx` holds the same records as two sheets and is written by `analysis/export_excel.py`.

| Level | Field | Content |
|---|---|---|
| Paper | `key`, `doi`, `title`, `year` | Identifier, DOI, title and publication year (titles of the first search are taken from the archive and may be cut short) |
| Paper | `search` | `first_search` or `second_search` |
| Paper | `runs_forward_scenario` | `yes`, `borderline`, `no` or `unclear` |
| Paper | `borderline_type`, `decision_quote` | Kind of borderline case and the sentence of the paper that supports the answer |
| Paper | `study_domain`, `study_location` | impact, adaptation, mitigation, land use, other (one or more) and the place studied, as written |
| Paper | `climate_models`, `cmip_generation` | Climate models and CMIP phase named in the paper |
| Paper | `high_emission_framing`, `scenario_choice_reason` | Words used for the highest-emission scenario and the reason given for the choice of scenarios, each with its sentence |
| Paper | `summary` | Short summary of what the paper does with its scenarios |
| Paper | `decided_by` | Route by which the record was decided: `agree`, `screened_out`, `debate_claude`, `debate_gpt`, `debate_either`, `debate_no_scenario`, `human` |
| Scenario | `name`, `quote`, `description` | Name as written, the sentence that defines the scenario, short description |
| Scenario | `scenario_source` | `standard`, `modified_standard` or `own` |
| Scenario | `model_name`, `spatial_resolution`, `model_time_span`, `time_horizon` | As stated in the paper, otherwise empty |
| Scenario | `outputs`, `timeseries_variables` | Variables reported under the scenario, with value and sentence |
| Scenario | `net_zero` (year, gas, scope, quote) | Only when the paper states a net-zero year |
| Scenario | `warming`, `carbon_budget`, `ar6_category` | Only when stated in the paper, each with its sentence |

`target_labels/` holds the labels of the scenarios of mitigation studies (`bNN.tsv`: scenario identifier, labels, outcome categories, supporting words) and `index.csv`, which maps each scenario identifier to the key of the paper and the position of the scenario in its record. The label codes are T15 (1.5 °C goal), T2 (2 °C goal), NZ (net zero or carbon neutrality), NDC (NDC or pledge), POL (other official target), LOWF (low-forcing name only), BASE (baseline) and OTHER.

## Public reference files

| File | Content | Source |
|---|---|---|
| `ne_110m_countries.gpkg` | Natural Earth 1:110m countries (public domain), included | https://www.naturalearthdata.com |
| `ndgain_country_index.csv` | ND-GAIN country index; save `gain/gain.csv` of the official download under this name | https://gain.nd.edu/our-work/country-index/download-data/ |
