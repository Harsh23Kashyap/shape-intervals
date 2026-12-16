"""All-split interval and CDF diagnostics; no outcome-dependent selection."""
from collections import defaultdict
from math import fsum,sqrt
from statistics import NormalDist
from calibration import cdf

def stats(rows):
 n=len(rows);assert n>0
 return {'n':n,'covered':sum(r['covered'] for r in rows),'coverage':sum(r['covered'] for r in rows)/n,'mean_width':fsum(r['width'] for r in rows)/n,'mean_interval_score':fsum(r['score'] for r in rows)/n}

def summarize(runs,intervals):
 groups=defaultdict(list);geometry=defaultdict(list)
 for r in intervals:groups[r['run_id'],r['arm'],r['level']].append(r);geometry[r['run_id'],r['arm'],r['level'],r['compactness']].append(r)
 summaries=[{'run_id':run,'arm':arm,'level':level,**stats(rows)} for (run,arm,level),rows in sorted(groups.items())];bygeometry=[{'run_id':run,'arm':arm,'level':level,'compactness':group,**stats(rows)} for (run,arm,level,group),rows in sorted(geometry.items())];lookup={(r['run_id'],r['arm'],r['level']):r for r in summaries};primary=[];curves=[];point=[]
 for run in runs:
  if run['mode']=='geometry':primary.append({'run_id':run['id'],'seed':run['seed'],'heldout_minus_conformal_score':lookup[run['id'],'heldout_cdf',90]['mean_interval_score']-lookup[run['id'],'split_conformal',90]['mean_interval_score']})
  test=run['predictions']['test'];point.append({'run_id':run['id'],'n':len(test),'rmse':sqrt(fsum((r['truth']-r['mean'])**2 for r in test)/len(test))})
  for arm in ['raw_gaussian','training_cdf','heldout_cdf']:
   values=[NormalDist().cdf(r['standardized_residual']) if arm=='raw_gaussian' else cdf(run['training_knots'] if arm=='training_cdf' else run['calibration_knots'],r['standardized_residual']) for r in test];rows=[]
   for k in range(1,10):p=k/10;count=sum(v<=p for v in values);rows.append({'p':p,'count':count,'n':len(test),'frequency':count/len(test)})
   curves.append({'run_id':run['id'],'arm':arm,'points':rows,'equation9_error_sum':fsum((r['p']-r['frequency'])**2 for r in rows)})
 assert len(runs)==20 and len(primary)==10 and len(intervals)==61440 and len(summaries)==320
 differences=[r['heldout_minus_conformal_score'] for r in primary]
 return {'primary':{'state':'complete','endpoint':'Mean geometry-holdout90percent interval score difference, heldoutCDFminusSplitConformal','mean_difference':fsum(differences)/10,'min_difference':min(differences),'max_difference':max(differences),'lower':sum(v<0 for v in differences),'higher':sum(v>0 for v in differences),'ties':sum(v==0 for v in differences),'all10_splits':primary,'inference_scope':'Ten reused-data splits, conditional fixed simulated dataset; no populationconfidenceinterval.'},'run_summaries':summaries,'geometry_summaries':bygeometry,'cdf_curves':curves,'point_rmse':point,'total_test_design_appearances':3840,'total_intervals':len(intervals)}
