"""Check all projected cases against immutable saved intervals and summaries."""
import gzip,hashlib,json
from collections import defaultdict
from pathlib import Path
R=Path(__file__).resolve().parent
read=lambda p:json.loads((R/p).read_text())
for n,h in read('SCIENCE_SEALS.json')['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
a=read('first-results/analysis.json');e=read('site/evidence.json');assert e['primary']==a['primary'] and e['summaries']==a['run_summaries'];runs=read('first-results/runs.json');source=read('data.json')['rows'];by=defaultdict(lambda:defaultdict(list))
with gzip.open(R/'first-results/intervals.jsonl.gz','rt') as f:
 for line in f:
  r=json.loads(line);by[r['run_id']][r['index']].append(r)
seen=set();cases=intervals=0
for m in e['runs']:
 assert m['id'] not in seen;seen.add(m['id']);p=R/'site'/m['path'];assert hashlib.sha256(p.read_bytes()).hexdigest()==m['sha256'];d=json.loads(p.read_text());r=next(x for x in runs if x['id']==d['id']);assert d['compactness_groups']==r['compactness_groups'];assert len(d['cases'])==192
 for c,pred in zip(d['cases'],r['predictions']['test'],strict=True):
  assert all(c[k]==v for k,v in pred.items());orig=source[c['index']];assert c['features']==orig['x'] and c['source_excel_row']==orig['source_excel_row'];assert c['intervals']==by[d['id']][c['index']];cases+=1;intervals+=len(c['intervals'])
 for key in ['summaries','geometry_summaries','cdf_curves']:
  src='run_summaries' if key=='summaries' else key;assert d[key]==[x for x in a[src] if x['run_id']==d['id']]
 assert d['point_rmse']==next(x for x in a['point_rmse'] if x['run_id']==d['id'])
assert len(seen)==20 and cases==3840 and intervals==61440
assert (R/'site/DATA_ATTRIBUTION.txt').read_text()==(R/'DATA_ATTRIBUTION.md').read_text()
assert json.loads((R/'site/integrity.js').read_text().removeprefix('export const evidenceHash=').strip().removesuffix(';'))==hashlib.sha256((R/'site/evidence.json').read_bytes()).hexdigest()
print(json.dumps({'passed':True,'science_seals':29,'runs':20,'cases':cases,'intervals':intervals,'all_summary_and_curve_projections_bound':True}))
