"""Known-value and independent-solve checks using no released-data fits."""
from pathlib import Path
import json,time
from math import isclose
from model import fit,predict,inverse
from independent_model import check_model,independent_predict
from calibration import knots,inverse_cdf,cdf,interval,score
R=Path(__file__).resolve().parent
p=knots([-2,-1,0,1,2]);assert p==[[-2,.2],[-1,.4],[0,.6],[1,.8],[2,1]];assert inverse_cdf(p,.1)==-2 and isclose(inverse_cdf(p,.5),-.5);assert isclose(cdf(p,-.5),.5);assert cdf(p,-3)==0 and cdf(p,3)==1
same=knots([2,2,2]);assert same==[[2,1.0]] and inverse_cdf(same,.05)==inverse_cdf(same,.95)==2
assert score(0,-1,1,90)==2 and score(-2,-1,1,90)==22 and score(2,-1,1,90)==22
assert interval('split_conformal',90,10,2,p,p,list(range(128)))==(-222,242) # k117, score116, mean±232.
rows=[]
for i in range(48):
 x=[1+i%7,10+i%11,20+i%13,3+i%5,1+i%2,2+i%4,.1*(i%4),i%6];rows.append({'x':x,'heating_load':3*x[0]-.2*x[1]+i%3,'cooling_load':0})
began=time.perf_counter();m=fit(rows);independent=check_model(rows,m)
for row in rows:
 actual=predict(m,row['x']);expected=independent_predict(independent,row['x']);assert all(abs(a-b)<1e-8 for a,b in zip(actual,expected))
for i,row in enumerate(inverse([[4,1],[1,3]])):
 for j,value in enumerate(row):assert isclose(value,[[3/11,-1/11],[-1/11,4/11]][i][j])
result={'passed':True,'authored_training_rows':48,'independent_Cholesky_and_predictions_checked':True,'cdf_ties_inverse_and_tail_cases_checked':True,'conformal_integer_rank117_of128_checked':True,'unweighted90_interval_score_2_and22_checked':True,'elapsed_seconds':time.perf_counter()-began,'released_dataset_model_or_calibration_outcomes_computed':False}
(R/'qa/authored-checks.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
