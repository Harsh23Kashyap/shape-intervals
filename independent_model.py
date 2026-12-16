"""Independent Cholesky solve and predictive-variance verification."""
from math import sqrt,fsum

def cholesky(a):
 n=len(a);l=[[0.0]*n for _ in range(n)]
 for i in range(n):
  for j in range(i+1):
   value=a[i][j]-fsum(l[i][k]*l[j][k] for k in range(j));l[i][j]=sqrt(value) if i==j else value/l[j][j]
 return l

def solve(l,b):
 n=len(b);forward=[0.0]*n
 for i in range(n):forward[i]=(b[i]-fsum(l[i][j]*forward[j] for j in range(i)))/l[i][i]
 result=[0.0]*n
 for i in range(n-1,-1,-1):result[i]=(forward[i]-fsum(l[j][i]*result[j] for j in range(i+1,n)))/l[i][i]
 return result

def basis(x,means,stds):return [1.0]+[(x[k]-means[i])/stds[i] for i,k in enumerate([0,1,2,3,4,6])]+[int(x[5]==k) for k in [3,4,5]]+[int(x[7]==k) for k in [1,2,3,4,5]]

def check_model(rows,saved):
 n=len(rows);means=[fsum(r['x'][j] for r in rows)/n for j in [0,1,2,3,4,6]];stds=[sqrt(fsum((r['x'][j]-means[i])**2 for r in rows)/n) for i,j in enumerate([0,1,2,3,4,6])];x=[basis(r['x'],means,stds) for r in rows];ymean=fsum(r['heating_load'] for r in rows)/n;y=[r['heating_load']-ymean for r in rows];a=[[fsum(v[i]*v[j] for v in x)+int(i==j) for j in range(15)] for i in range(15)];b=[fsum(v[i]*y0 for v,y0 in zip(x,y)) for i in range(15)];l=cholesky(a);coef=solve(l,b);noise=max(fsum((y0-fsum(v0*b0 for v0,b0 in zip(v,coef)))**2 for v,y0 in zip(x,y))/(n-15),1e-8)
 def close(actual,expected):assert abs(actual-expected)<=1e-8*max(1,abs(expected)),(actual,expected)
 for actual,expected in zip(saved['feature_means'],means):close(actual,expected)
 for actual,expected in zip(saved['feature_stds'],stds):close(actual,expected)
 for actual,expected in zip(saved['coefficient'],coef):close(actual,expected)
 close(saved['target_mean'],ymean);close(saved['noise_variance'],noise)
 for j in range(15):
  column=solve(l,[float(i==j) for i in range(15)])
  for i in range(15):close(saved['covariance_proxy'][i][j],column[i])
 return {'means':means,'stds':stds,'coef':coef,'noise':noise,'target_mean':ymean,'cholesky':l}

def independent_predict(model,x):
 v=basis(x,model['means'],model['stds']);mean=model['target_mean']+fsum(a*b for a,b in zip(v,model['coef']));solution=solve(model['cholesky'],v);std=sqrt(model['noise']*(1+fsum(a*b for a,b in zip(v,solution))));return mean,std
