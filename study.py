"""One complete CPU execution of the frozen simulated-design interval audit."""
from pathlib import Path
from math import isfinite
import gzip,hashlib,json,platform,sys,time,traceback
from model import fit,predict
from calibration import ARMS,LEVELS,knots,interval,score
from aggregate import summarize
R=Path(__file__).resolve().parent

def main(out):
 out.mkdir(exist_ok=False);freeze=json.loads((R/'FREEZE.json').read_text())
 for name,h in freeze['files'].items():assert hashlib.sha256((R/name).read_bytes()).hexdigest()==h,name
 split=json.loads((R/'SPLITS.json').read_text());assert hashlib.sha256((R/'data.json').read_bytes()).hexdigest()==split['source_data_sha256'];data=json.loads((R/'data.json').read_text())['rows'];assert len(data)==768
 (out/'started.json').write_text(json.dumps({'started_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'python':sys.version,'platform':platform.platform(),'device':'CPU standard library; no neural model/MPS'},indent=2)+'\n');runs=[];intervals=[]
 for plan in split['runs']:
  train=[data[i] for i in plan['indices']['train']];model=fit(train);predictions={}
  for phase,indices in plan['indices'].items():
   predictions[phase]=[]
   for i in indices:
    row=data[i];mean,std=predict(model,row['x']);z=(row['heating_load']-mean)/std;assert all(isfinite(v) for v in [mean,std,z]);predictions[phase].append({'index':i,'truth':row['heating_load'],'mean':mean,'sigma':std,'standardized_residual':z,'compactness':row['x'][0]})
  training=knots([r['standardized_residual'] for r in predictions['train']]);calibration=knots([r['standardized_residual'] for r in predictions['calibration']]);absolute=[abs(r['standardized_residual']) for r in predictions['calibration']];run={**plan,'model':model,'predictions':predictions,'training_knots':training,'calibration_knots':calibration};runs.append(run)
  for row in predictions['test']:
   for arm in ARMS:
    for level in LEVELS:
     lower,upper=interval(arm,level,row['mean'],row['sigma'],training,calibration,absolute);value=score(row['truth'],lower,upper,level);assert isfinite(value)
     intervals.append({'run_id':plan['id'],'index':row['index'],'arm':arm,'level':level,'compactness':row['compactness'],'lower':lower,'upper':upper,'width':upper-lower,'score':value,'covered':lower<=row['truth']<=upper})
  print(json.dumps({'event':'fit_complete','run_id':plan['id'],'registered_fits_complete':len(runs)}),flush=True)
 assert len(runs)==20 and len(intervals)==61440
 (out/'runs.json').write_text(json.dumps(runs,separators=(',',':'))+'\n')
 with gzip.open(out/'intervals.jsonl.gz','wt',encoding='utf-8',newline='\n') as handle:
  for row in intervals:handle.write(json.dumps(row,separators=(',',':'))+'\n')
 (out/'analysis.json').write_text(json.dumps(summarize(runs,intervals),indent=2)+'\n');names=['started.json','runs.json','intervals.jsonl.gz','analysis.json']
 (out/'terminal.json').write_text(json.dumps({'state':'complete','fits':20,'test_design_appearances':3840,'intervals':61440,'finished_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'files':{n:hashlib.sha256((out/n).read_bytes()).hexdigest() for n in names}},indent=2)+'\n')

if __name__=='__main__':
 out=Path(sys.argv[1])
 try:main(out)
 except Exception:
  if out.exists() and not (out/'FIRST_FAILURE.txt').exists():(out/'FIRST_FAILURE.txt').write_text(traceback.format_exc())
  raise
