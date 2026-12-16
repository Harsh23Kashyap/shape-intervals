"""Project validated results into one overview and twenty bounded review files."""
import gzip,hashlib,json
from collections import defaultdict
from pathlib import Path
R=Path(__file__).resolve().parent
for n,h in json.loads((R/'SCIENCE_SEALS.json').read_text())['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
site=R/'site';(site/'runs').mkdir(parents=True,exist_ok=True)
runs=json.loads((R/'first-results/runs.json').read_text());data=json.loads((R/'data.json').read_text());a=json.loads((R/'first-results/analysis.json').read_text());group=defaultdict(lambda:defaultdict(list))
with gzip.open(R/'first-results/intervals.jsonl.gz','rt') as f:
 for line in f:
  r=json.loads(line);group[r['run_id']][r['index']].append(r)
manifest=[]
for run in runs:
 cases=[]
 for p in run['predictions']['test']:
  row=data['rows'][p['index']];cases.append({**p,'source_excel_row':row['source_excel_row'],'features':row['x'],'intervals':group[run['id']][p['index']]})
 out={k:run[k] for k in ('id','seed','mode','compactness_groups')};out.update(cases=cases,summaries=[r for r in a['run_summaries'] if r['run_id']==run['id']],geometry_summaries=[r for r in a['geometry_summaries'] if r['run_id']==run['id']],cdf_curves=[r for r in a['cdf_curves'] if r['run_id']==run['id']],point_rmse=next(r for r in a['point_rmse'] if r['run_id']==run['id']))
 p=site/'runs'/f"{run['id']}.json";p.write_text(json.dumps(out,separators=(',',':'))+'\n');manifest.append({'id':run['id'],'seed':run['seed'],'mode':run['mode'],'path':str(p.relative_to(site)),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
limits=['768 simulated building designs, not observed meter readings. UCI does not supply physical units here.','Ten seeds reuse the same data. Counts are test-design appearances, not distinct households or a population confidence interval.','Only two compactness groups calibrate each geometry-holdout split. Split mode is a declared stress test, not a randomly assigned real-world treatment.','The paper already warns about distribution shift and assumes sufficient i.i.d. data. This audit does not overturn that result.','Fixed 15-column Gaussian ridge is a proxy, not the paper’s empirical-Bayes or neural model; no tuning or discarded split.','Normalized conformal is a stronger control here but still misses nominal coverage under geometry holdout. No exchangeability guarantee is asserted.','The four arms share one point model. Interval selection changes no prediction or measured study result.','No energy-management certification, new physical simulation, causal effect or generally improved calibrator is demonstrated.']
out={'name':'Shape Intervals','primary':a['primary'],'summaries':a['run_summaries'],'runs':manifest,'feature_names':data['feature_names'],'limits':limits,'source':'https://proceedings.mlr.press/v80/kuleshov18a.html','dataset':'https://archive.ics.uci.edu/dataset/242/energy+efficiency','freeze_sha256':hashlib.sha256((R/'FREEZE.json').read_bytes()).hexdigest(),'analysis_sha256':hashlib.sha256((R/'first-results/analysis.json').read_bytes()).hexdigest(),'total_intervals':61440,'total_test_appearances':3840}
p=site/'evidence.json';p.write_text(json.dumps(out,separators=(',',':'))+'\n');(site/'integrity.js').write_text('export const evidenceHash='+json.dumps(hashlib.sha256(p.read_bytes()).hexdigest())+';\n');(site/'DATA_ATTRIBUTION.txt').write_text((R/'DATA_ATTRIBUTION.md').read_text());print({'runs':len(runs),'cases':sum(len(r['predictions']['test']) for r in runs),'intervals':61440})
