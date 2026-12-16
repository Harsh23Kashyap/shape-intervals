"""Full-shaped authored pipeline and rehashed-interval corruption check."""
from pathlib import Path
import json,tempfile,subprocess,hashlib
R=Path(__file__).resolve().parent
names=['model.py','independent_model.py','calibration.py','aggregate.py','study.py','verify.py','prepare_splits.py']
with tempfile.TemporaryDirectory() as directory:
 root=Path(directory)
 for name in names:(root/name).write_bytes((R/name).read_bytes())
 rows=[]
 for group in range(12):
  for i in range(64):
   x=[.5+group*.02,10+group,20+group%5,30+group%7,3+group%2,2+i%4,.1*(i%4),i%6];rows.append({'source_excel_row':len(rows)+2,'x':x,'heating_load':3*x[0]-.2*x[1]+.8*x[2]+i%3,'cooling_load':0})
 (root/'data.json').write_text(json.dumps({'rows':rows}));subprocess.run(['python3','prepare_splits.py'],cwd=root,check=True,capture_output=True)
 (root/'FREEZE.json').write_text(json.dumps({'files':{name:hashlib.sha256((root/name).read_bytes()).hexdigest() for name in names+['data.json','SPLITS.json']}}))
 result=subprocess.run(['python3','study.py','fixture-results'],cwd=root,capture_output=True,text=True);assert result.returncode==0,result.stderr
 result=subprocess.run(['python3','verify.py','fixture-results'],cwd=root,capture_output=True,text=True);assert result.returncode==0,result.stderr
 receipt=json.loads((root/'fixture-results/independent-validation.json').read_text());assert receipt['intervals_checked']==61440 and receipt['cdf_curves_checked']==60
 # Alter a numeric interval, then repair its outer digest. Arithmetic must still reject it.
 import gzip
 target=root/'fixture-results/intervals.jsonl.gz'
 with gzip.open(target,'rt') as handle:lines=[json.loads(line) for line in handle]
 lines[0]['lower']+=1000
 with gzip.open(target,'wt') as handle:
  for line in lines:handle.write(json.dumps(line)+'\n')
 terminal=root/'fixture-results/terminal.json';t=json.loads(terminal.read_text());t['files']['intervals.jsonl.gz']=hashlib.sha256(target.read_bytes()).hexdigest();terminal.write_text(json.dumps(t))
 result=subprocess.run(['python3','verify.py','fixture-results'],cwd=root,capture_output=True,text=True);assert result.returncode!=0,'Corrupt interval accepted'
result={'passed':True,'authored_full_pipeline_fits':20,'authored_intervals_checked':61440,'authored_independent_refits':20,'cdf_curves_checked':60,'rehashed_corrupt_interval_rejected':True,'released_source_rows_or_outcomes_used':False}
p=R/'qa/pipeline-fixture.json';assert not p.exists();p.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
