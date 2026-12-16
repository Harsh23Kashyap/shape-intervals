"""Independently refit models and check all saved intervals and primary arithmetic."""
from pathlib import Path
from bisect import bisect_right
from collections import Counter,defaultdict
from math import fsum,sqrt,isfinite
from statistics import NormalDist
import gzip,hashlib,json,sys
from independent_model import check_model,independent_predict
R=Path(__file__).resolve().parent

def close(a,b):assert isfinite(a) and isfinite(b) and abs(a-b)<=1e-8*max(1,abs(b)),(a,b)

def q(scores,p):
 counts=Counter(scores);ordered=sorted(counts);n=len(scores);cumulative=0;points=[]
 for z in ordered:cumulative+=counts[z];points.append((z,cumulative/n))
 if p<=points[0][1]:return points[0][0]
 for i in range(1,len(points)):
  if p<=points[i][1]:
   z0,p0=points[i-1];z1,p1=points[i];return z0+(z1-z0)*(p-p0)/(p1-p0)
 return points[-1][0]

def check(out):
 terminal=json.loads((out/'terminal.json').read_text());assert terminal['state']=='complete'
 for n,h in terminal['files'].items():assert hashlib.sha256((out/n).read_bytes()).hexdigest()==h,n
 data=json.loads((R/'data.json').read_text())['rows'];plans=json.loads((R/'SPLITS.json').read_text());assert hashlib.sha256((R/'data.json').read_bytes()).hexdigest()==plans['source_data_sha256'];runs=json.loads((out/'runs.json').read_text());assert len(runs)==20;lookup={};scores_by_run={};count_predictions=0
 for plan,run in zip(plans['runs'],runs):
  assert all(run[k]==v for k,v in plan.items());independent=check_model([data[i] for i in plan['indices']['train']],run['model'])
  for phase,indices in plan['indices'].items():
   assert [r['index'] for r in run['predictions'][phase]]==indices
   for row in run['predictions'][phase]:
    i=row['index'];mean,std=independent_predict(independent,data[i]['x']);close(row['mean'],mean);close(row['sigma'],std);assert row['truth']==data[i]['heating_load'] and row['compactness']==data[i]['x'][0];close(row['standardized_residual'],(row['truth']-row['mean'])/row['sigma']);lookup[run['id'],i]=row;count_predictions+=1
  scores_by_run[run['id']]={phase:[r['standardized_residual'] for r in run['predictions'][phase]] for phase in ['train','calibration']}
 groups=defaultdict(list);bygeometry=defaultdict(list);seen=set();total=0
 with gzip.open(out/'intervals.jsonl.gz','rt') as handle:
  for line in handle:
   r=json.loads(line);key=r['run_id'],r['index'],r['arm'],r['level'];assert key not in seen;seen.add(key);base=lookup[r['run_id'],r['index']];plan=next(p for p in plans['runs'] if p['id']==r['run_id']);assert r['index'] in plan['indices']['test'];assert r['compactness']==data[r['index']]['x'][0];level=r['level'];assert level in [50,80,90,95];tail=(100-level)/200;scores=scores_by_run[r['run_id']]
   if r['arm']=='raw_gaussian':zl,zu=NormalDist().inv_cdf(tail),NormalDist().inv_cdf(1-tail)
   elif r['arm'] in ['training_cdf','heldout_cdf']:
    values=scores['train' if r['arm']=='training_cdf' else 'calibration'];zl,zu=q(values,tail),q(values,1-tail)
   else:
    assert r['arm']=='split_conformal';values=sorted(map(abs,scores['calibration']));rank=((len(values)+1)*level+99)//100;zu=values[rank-1];zl=-zu
   lower=base['mean']+base['sigma']*zl;upper=base['mean']+base['sigma']*zu;close(r['lower'],lower);close(r['upper'],upper);assert r['lower']<=r['upper'];close(r['width'],upper-lower);assert r['covered']==(lower<=base['truth']<=upper);value=upper-lower
   if base['truth']<lower:value+=(lower-base['truth'])*200/(100-level)
   if base['truth']>upper:value+=(base['truth']-upper)*200/(100-level)
   close(r['score'],value);groups[r['run_id'],r['arm'],level].append(r);bygeometry[r['run_id'],r['arm'],level,r['compactness']].append(r);total+=1
 expected={(p['id'],i,a,l) for p in plans['runs'] for i in p['indices']['test'] for a in ['raw_gaussian','training_cdf','heldout_cdf','split_conformal'] for l in [50,80,90,95]};assert seen==expected and total==61440 and count_predictions==15360
 analysis=json.loads((out/'analysis.json').read_text());assert len(analysis['run_summaries'])==320
 def check_stats(values,saved):
  assert saved['n']==len(values) and saved['covered']==sum(r['covered'] for r in values);close(saved['coverage'],sum(r['covered'] for r in values)/len(values));close(saved['mean_width'],fsum(r['width'] for r in values)/len(values));close(saved['mean_interval_score'],fsum(r['score'] for r in values)/len(values))
 for r in analysis['run_summaries']:check_stats(groups[r['run_id'],r['arm'],r['level']],r)
 assert len(analysis['geometry_summaries'])==len(bygeometry)
 for r in analysis['geometry_summaries']:check_stats(bygeometry[r['run_id'],r['arm'],r['level'],r['compactness']],r)
 assert len(analysis['cdf_curves'])==60 and len(analysis['point_rmse'])==20
 for curve in analysis['cdf_curves']:
  run=next(r for r in runs if r['id']==curve['run_id']);test=run['predictions']['test'];arm=curve['arm'];assert arm in ['raw_gaussian','training_cdf','heldout_cdf'];values=[]
  for row in test:
   z=row['standardized_residual']
   if arm=='raw_gaussian':value=NormalDist().cdf(z)
   else:
    source=scores_by_run[run['id']]['train' if arm=='training_cdf' else 'calibration'];ordered=sorted(set(source));n=len(source)
    if z<ordered[0]:value=0.0
    elif z>=ordered[-1]:value=1.0
    else:
     j=bisect_right(ordered,z)-1;lo,hi=ordered[j:j+2];pl=sum(v<=lo for v in source)/n;ph=sum(v<=hi for v in source)/n;value=pl+(ph-pl)*(z-lo)/(hi-lo)
   values.append(value)
  assert len(curve['points'])==9
  for k,point in enumerate(curve['points'],1):
   assert point['p']==k/10 and point['n']==192 and point['count']==sum(v<=k/10 for v in values);close(point['frequency'],point['count']/192)
  close(curve['equation9_error_sum'],fsum((p['p']-p['frequency'])**2 for p in curve['points']))
 for point in analysis['point_rmse']:
  run=next(r for r in runs if r['id']==point['run_id']);assert point['n']==192;close(point['rmse'],sqrt(fsum((r['truth']-r['mean'])**2 for r in run['predictions']['test'])/192))
 differences=[]
 for p in plans['runs']:
  if p['mode']!='geometry':continue
  lhs=groups[p['id'],'heldout_cdf',90];rhs=groups[p['id'],'split_conformal',90];difference=fsum(r['score'] for r in lhs)/192-fsum(r['score'] for r in rhs)/192;differences.append(difference);saved=next(r for r in analysis['primary']['all10_splits'] if r['run_id']==p['id']);close(saved['heldout_minus_conformal_score'],difference)
 close(analysis['primary']['mean_difference'],fsum(differences)/10);assert analysis['primary']['state']=='complete' and len(differences)==10
 return {'passed':True,'independent_Cholesky_refits':20,'predictions_checked':count_predictions,'intervals_checked':total,'run_summaries_checked':320,'geometry_summaries_checked':len(bygeometry),'primary_all10_splits_checked':True,'source_model_or_calibration_imported':False,'cdf_curves_checked':60,'point_RMSE_checked':20}

if __name__=='__main__':
 out=Path(sys.argv[1]);receipt=check(out);p=out/'independent-validation.json';assert not p.exists();p.write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
