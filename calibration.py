"""Fixed residual-feature CDF and normalized split-conformal interval contracts."""
from bisect import bisect_left,bisect_right
from statistics import NormalDist
from math import isfinite
NORMAL=NormalDist()
ARMS=('raw_gaussian','training_cdf','heldout_cdf','split_conformal')
LEVELS=(50,80,90,95)

def knots(scores):
 values=sorted(scores);assert values and all(isfinite(v) for v in values)
 return [[v,bisect_right(values,v)/len(values)] for v in sorted(set(values))]

def inverse_cdf(points,p):
 assert 0<p<1
 if p<=points[0][1]:return points[0][0]
 for (lo,pl),(hi,ph) in zip(points,points[1:]):
  if p<=ph:return lo+(hi-lo)*(p-pl)/(ph-pl)
 return points[-1][0]

def cdf(points,value):
 if value<points[0][0]:return 0.0
 for (lo,pl),(hi,ph) in zip(points,points[1:]):
  if value<hi:return pl+(ph-pl)*(value-lo)/(hi-lo)
 return 1.0

def interval(arm,level,mean,std,train_knots,cal_knots,absolute_scores):
 tail=(100-level)/200
 if arm=='raw_gaussian':lo,hi=NORMAL.inv_cdf(tail),NORMAL.inv_cdf(1-tail)
 elif arm in ['training_cdf','heldout_cdf']:
  points=train_knots if arm=='training_cdf' else cal_knots;lo,hi=inverse_cdf(points,tail),inverse_cdf(points,1-tail)
 elif arm=='split_conformal':
  k=((len(absolute_scores)+1)*level+99)//100;assert 1<=k<=len(absolute_scores);q=sorted(absolute_scores)[k-1];lo,hi=-q,q
 else:raise ValueError(arm)
 lower,upper=mean+std*lo,mean+std*hi;assert isfinite(lower) and isfinite(upper) and lower<=upper
 return lower,upper

def score(y,lower,upper,level):
 assert lower<=upper and level in LEVELS
 penalty=200/(100-level)
 return (upper-lower)+penalty*max(lower-y,0)+penalty*max(y-upper,0)
