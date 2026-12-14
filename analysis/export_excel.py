"""Write the dataset as a workbook: one row per paper and one row per scenario.
Usage: python analysis/export_excel.py  ->  data/climate_scenarios_dataset.xlsx"""
import gzip, json, re
import pandas as pd
recs = [json.loads(l) for l in gzip.open('data/scenario_records.jsonl.gz', 'rt')]
BAD = re.compile(r'[\x00-\x08\x0b\x0c\x0e-\x1f]')
def txt(v, n=32000):
    if v is None: return ''
    if isinstance(v, bool): return 'yes' if v else 'no'
    if isinstance(v, list): v = '; '.join(str(x) for x in v)
    if not isinstance(v, str): return ''
    return BAD.sub(' ', v)[:n]
def part(v, k): return txt(v.get(k)) if isinstance(v, dict) else ''
# policy-target labels of the scenarios of mitigation studies
I = pd.read_csv('data/target_labels/index.csv'); lab = {}
import glob
L = {}
for f in sorted(glob.glob('data/target_labels/b*.tsv')):
    for l in open(f):
        if l.strip():
            p = [x.strip() for x in l.rstrip('\n').split('\t')]; L[p[0]] = p
NAME = {'T15': '1.5 °C goal', 'T2': '2 °C goal', 'NZ': 'net zero or carbon neutrality', 'NDC': 'NDC or pledge', 'POL': 'other official target',
        'LOWF': 'low-forcing name only', 'BASE': 'baseline', 'OTHER': 'other'}
OUT = {'E': 'emissions', 'N': 'energy mix and demand', 'C': 'cost and prices', 'J': 'economy and jobs', 'T': 'temperature and climate',
       'H': 'air quality and health', 'L': 'land, food and water', 'R': 'carbon removal', 'O': 'other'}
for sid, key, si in I.itertuples(index=False):
    p = L[sid]; lab[(key, int(si))] = ('; '.join(NAME[x] for x in p[1].split(',')), '' if p[2] == '-' else '; '.join(OUT[x] for x in p[2].split(',')), p[3] if len(p) > 3 and p[3] != '-' else '')
P = []; S = []
for r in recs:
    P.append(dict(key=r['key'], doi=r['doi'], title=txt(r['title']), year=r['year'], search=r['search'].replace('_', ' '),
                  runs_forward_scenario=r['runs_forward_scenario'], borderline_type=txt(r.get('borderline_type')), decision_quote=txt(r.get('decision_quote')),
                  study_domain=txt(r.get('study_domain')), study_location=txt(r.get('study_location')), climate_models=txt(r.get('climate_models')),
                  cmip_generation=txt(r.get('cmip_generation')), high_emission_wording=part(r.get('high_emission_framing'), 'wording'),
                  high_emission_quote=part(r.get('high_emission_framing'), 'quote'), scenario_choice_reason=part(r.get('scenario_choice_reason'), 'reason'),
                  scenario_choice_quote=part(r.get('scenario_choice_reason'), 'quote'), many_combinations=txt(r.get('many_combinations')) if isinstance(r.get('many_combinations'), bool) else '',
                  n_scenarios=len(r['scenarios']), summary=txt(r.get('summary')), decided_by=r['decided_by']))
    for i, s in enumerate(r['scenarios']):
        outs = [o for o in (s.get('outputs') or []) if isinstance(o, dict)]
        t = lab.get((r['key'], i), ('', '', ''))
        S.append(dict(key=r['key'], doi=r['doi'], scenario_no=i + 1, name=txt(s.get('name')), quote=txt(s.get('quote')), description=txt(s.get('description')),
                      scenario_source=txt(s.get('scenario_source')) if isinstance(s.get('scenario_source'), str) else '', model_name=txt(s.get('model_name')),
                      spatial_resolution=txt(s.get('spatial_resolution')), model_time_span=txt(s.get('model_time_span')), time_horizon=txt(s.get('time_horizon')),
                      n_outputs=len(outs), outputs=txt('; '.join(f"{txt(o.get('variable'))} = {txt(o.get('value'))}" if txt(o.get('value')) else txt(o.get('variable')) for o in outs)),
                      timeseries_variables=txt(s.get('timeseries_variables')),
                      net_zero_year=part(s.get('net_zero'), 'year'), net_zero_gas=part(s.get('net_zero'), 'gas'), net_zero_scope=part(s.get('net_zero'), 'scope'), net_zero_quote=part(s.get('net_zero'), 'quote'),
                      warming=part(s.get('warming'), 'value'), warming_quote=part(s.get('warming'), 'quote'),
                      carbon_budget=part(s.get('carbon_budget'), 'value'), carbon_budget_quote=part(s.get('carbon_budget'), 'quote'),
                      ar6_category=part(s.get('ar6_category'), 'value'), ar6_category_quote=part(s.get('ar6_category'), 'quote'),
                      policy_target_label=t[0], outcome_categories=t[1], label_evidence=txt(t[2])))
P = pd.DataFrame(P); S = pd.DataFrame(S)
D = [('papers', 'key', 'Identifier of the paper'), ('papers', 'doi', 'DOI'), ('papers', 'title', 'Title (first search: as stored in the archive, may be cut short)'),
     ('papers', 'year', 'Publication year'), ('papers', 'search', 'Search through which the paper entered the corpus'),
     ('papers', 'runs_forward_scenario', 'yes, borderline, no or unclear'), ('papers', 'borderline_type', 'Kind of borderline case'),
     ('papers', 'decision_quote', 'Sentence of the paper that supports the answer'), ('papers', 'study_domain', 'impact, adaptation, mitigation, land use, other'),
     ('papers', 'study_location', 'Place studied, as written'), ('papers', 'climate_models', 'Climate models named'), ('papers', 'cmip_generation', 'CMIP phase named'),
     ('papers', 'high_emission_wording / _quote', 'Words used for the highest-emission scenario, with the sentence'),
     ('papers', 'scenario_choice_reason / _quote', 'Reason given for the choice of scenarios, with the sentence'), ('papers', 'many_combinations', 'Whether the paper runs many scenario combinations'),
     ('papers', 'n_scenarios', 'Number of scenarios recorded'), ('papers', 'summary', 'Short summary of what the paper does with its scenarios'),
     ('papers', 'decided_by', 'Route by which the record was decided: agree, screened_out, debate_claude, debate_gpt, debate_either, debate_no_scenario, human'),
     ('scenarios', 'name', 'Scenario name as written in the paper'), ('scenarios', 'quote', 'Sentence of the paper that defines the scenario'),
     ('scenarios', 'description', 'Short description'), ('scenarios', 'scenario_source', 'standard, modified_standard or own'),
     ('scenarios', 'model_name, spatial_resolution, model_time_span, time_horizon', 'As stated in the paper, otherwise empty'),
     ('scenarios', 'n_outputs, outputs, timeseries_variables', 'Outputs reported under the scenario'),
     ('scenarios', 'net_zero_year, _gas, _scope, _quote', 'Only when the paper states a net-zero year'), ('scenarios', 'warming, carbon_budget, ar6_category (+ _quote)', 'Only when stated in the paper'),
     ('scenarios', 'policy_target_label, outcome_categories, label_evidence', 'Scenarios of mitigation studies only: label, outcome categories and the words that support the label')]
with pd.ExcelWriter('data/climate_scenarios_dataset.xlsx', engine='xlsxwriter', engine_kwargs={'options': {'strings_to_urls': False, 'strings_to_formulas': False}}) as w:
    pd.DataFrame(D, columns=['sheet', 'column', 'content']).to_excel(w, sheet_name='columns', index=False)
    P.to_excel(w, sheet_name='papers', index=False); S.to_excel(w, sheet_name='scenarios', index=False)
print(len(P), len(S), int((S.net_zero_year != '').sum()), int((S.policy_target_label != '').sum()))
