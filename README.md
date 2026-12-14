# Scenario use in climate research: dataset and code

Dataset of scenario use in published climate research and the code that produced and analyzed it. The dataset covers 39967 papers published from 2000 to 2025, of which 20398 run forward-looking scenarios, and records 64214 scenarios, each with a sentence quoted from the paper that defines it.

## Dataset

| File | Content |
|---|---|
| `data/climate_scenarios_dataset.xlsx` | Workbook with one row per paper (sheet `papers`), one row per scenario (sheet `scenarios`) and a description of the columns (sheet `columns`) |
| `data/scenario_records.jsonl.gz` | The same records as one JSON object per paper, with every reported output and its quoted sentence; this is the input of the analysis scripts |
| `data/target_labels/` | Policy-target labels of the 9329 scenarios of mitigation studies |

Every value is read from the paper. A field that the paper does not state is empty. `data/README.md` describes the fields.

## Code

| Folder | Step | Files |
|---|---|---|
| `supplement/` | Second search: list the articles that name an RCP or SSP in OpenAlex and mark those already in the corpus | `list_candidates.py`, `match_to_corpus.py` |
| `extraction/` | Prepare the full text of each paper for reading, the instruction sheet given to both reading models, and the program check of the records (fields present, every quotation found in the text read) | `build_reading_packs.py`, `instruction_sheet.md`, `check_records.py` |
| `debate/` | For papers on which the two readings differ: ruling by each of three further models, which see the two records without the names of the models that wrote them, and the majority of the three rulings | `judge.py`, `majority.py` |
| `target_labels/` | Labelling of the scenarios of mitigation studies by policy target, with a program check of the copied evidence | `make_batches.py`, `INSTRUCTIONS.md`, `check_labels.py` |
| `analysis/` | Tables, statistics and figures | see below |

## Reproducing the analysis

Python 3.10 or later and `pip install -r requirements.txt`. Download the ND-GAIN country index as described in `data/README.md`, then run from the repository root in this order.

```
python analysis/build_tables.py          # records -> one table per paper and per scenario
python analysis/locate.py                # study location -> country or region, map position
python analysis/sectors.py               # sector tags
python analysis/merge_target_labels.py   # policy-target labels of mitigation scenarios
python analysis/fig1_spatiotemporal.py
python analysis/fig2_sectors.py
python analysis/fig3_target_world.py
python analysis/fig4_gaps.py
python analysis/figS_workflow.py         # workflow chart
python analysis/figS2_validation.py
python analysis/numbers_all.py           # scenario generations, countries, study types
python analysis/numbers_target_world.py  # policy targets in mitigation studies
python analysis/numbers_target_more.py   # pledge timing, global and national studies, time horizons, outcomes
python analysis/numbers_extra.py         # use and wording of the highest forcing level, emitting sectors
python analysis/numbers_disc.py          # scenario families by country, vulnerability thirds, health studies
python analysis/numbers_disc2.py         # end years, periods, least-studied vulnerable countries
python analysis/si_tables.py             # numbers behind the supplementary tables
python analysis/export_excel.py          # writes the workbook from the records
```

Intermediate tables are written to `work/` and figures to `figures/`.

## Models

The two readings were made with Claude Opus 5.5 (Anthropic) and GPT-6.2 Astra run through Codex (OpenAI), and the debate was judged by DeepSeek-V4.1-Flash, Qwen3.8-Flash and GLM-5.3-FlashX. `debate/judge.py` calls an OpenAI-compatible chat endpoint. Set `LLM_BASE_URL` and `LLM_API_KEY` in the environment. No key is stored in this repository.

## Rules that the code enforces

- Every value in a record is read from the paper. A field that the paper does not state stays empty.
- Every quotation is checked by program against the text that the model read (`extraction/check_records.py`).
- A scenario is labelled as a policy-target scenario only when the label is supported by words copied from its record (`target_labels/check_labels.py`).
- Policy targets and sector milestones are drawn on the figures as reference lines and are never written into a record.

## License

MIT (see `LICENSE`). The quoted sentences remain the work of the authors of the cited papers and are reproduced for identification of the scenarios.
