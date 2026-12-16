"""A declared Gaussian ridge proxy, not a reproduction of source BayesianRidge."""
from math import fsum,sqrt
CONTINUOUS=[0,1,2,3,4,6]

def inverse(matrix):
 n=len(matrix);a=[list(map(float,row))+[float(i==j) for j in range(n)] for i,row in enumerate(matrix)]
 for col in range(n):
  pivot=max(range(col,n),key=lambda r:abs(a[r][col]));assert abs(a[pivot][col])>1e-14,'Singular authored solve';a[col],a[pivot]=a[pivot],a[col];scale=a[col][col];a[col]=[v/scale for v in a[col]]
  for row in range(n):
   if row==col:continue
   factor=a[row][col];a[row]=[v-factor*w for v,w in zip(a[row],a[col])]
 return [row[n:] for row in a]

def features(x,means,stds):
 assert len(x)==8 and x[5] in [2,3,4,5] and x[7] in [0,1,2,3,4,5]
 return [1.0]+[(x[j]-mean)/std for j,mean,std in zip(CONTINUOUS,means,stds)]+[float(x[5]==v) for v in [3,4,5]]+[float(x[7]==v) for v in [1,2,3,4,5]]

def fit(rows):
 n=len(rows);means=[fsum(r['x'][j] for r in rows)/n for j in CONTINUOUS];stds=[sqrt(fsum((r['x'][j]-mean)**2 for r in rows)/n) for j,mean in zip(CONTINUOUS,means)];assert all(s>0 for s in stds)
 design=[features(r['x'],means,stds) for r in rows];dimension=len(design[0]);assert dimension==15 and n>dimension
 ymean=fsum(r['heating_load'] for r in rows)/n;target=[r['heating_load']-ymean for r in rows];gram=[[fsum(x[i]*x[j] for x in design)+float(i==j) for j in range(dimension)] for i in range(dimension)];rhs=[fsum(x[i]*y for x,y in zip(design,target)) for i in range(dimension)];covariance=inverse(gram);coef=[fsum(a*b for a,b in zip(row,rhs)) for row in covariance];sse=fsum((y-fsum(a*b for a,b in zip(x,coef)))**2 for x,y in zip(design,target));noise=max(sse/(n-dimension),1e-8)
 return {'feature_means':means,'feature_stds':stds,'target_mean':ymean,'coefficient':coef,'covariance_proxy':covariance,'noise_variance':noise,'n_train':n,'dimension':dimension,'ridge_penalty':1.0,'scope':'Plug-in Gaussian ridge proxy, not empirical-Bayes or exact posterior inference.'}

def predict(model,x):
 v=features(x,model['feature_means'],model['feature_stds']);mean=model['target_mean']+fsum(a*b for a,b in zip(v,model['coefficient']));q=fsum(v[i]*row[j]*v[j] for i,row in enumerate(model['covariance_proxy']) for j in range(len(v)));assert q>=0,'Nonpositive predictive quadratic form';std=sqrt(model['noise_variance']*(1+q));assert std>0;return mean,std
