"""Offline research. No refit on the test set for selection."""
import numpy as np,pandas as pd, statsmodels.api as sm, ruptures as rpt, warnings
from sklearn.cluster import KMeans,AgglomerativeClustering,HDBSCAN
from sklearn.mixture import GaussianMixture
from sklearn.preprocessing import StandardScaler
from sklearn.decomposition import PCA
from sklearn.metrics import silhouette_score,davies_bouldin_score,adjusted_rand_score
from lightgbm import LGBMRegressor
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.arima.model import ARIMA
from scipy import stats
def forecasts(y):
 y=np.array(y,float)
 def step(a):
  X=np.lib.stride_tricks.sliding_window_view(a,13)
  reg=LGBMRegressor(n_estimators=50,num_leaves=7,random_state=81,n_jobs=1,verbosity=-1)
  boost=reg.fit(X[:,:12],X[:,12]).predict(a[-12:][None])[0]
  return np.maximum(0,[a[-1],a[-12],a[-3:].mean(),ExponentialSmoothing(a,trend='add',seasonal='add',seasonal_periods=12).fit().forecast(1)[0],ARIMA(a,order=(1,1,1)).fit().forecast()[0],boost])
 with warnings.catch_warnings():
  warnings.simplefilter('ignore')
  preds=np.array([step(y[:i]) for i in range(len(y)-48,len(y)+1)])
 residuals=y[-48:,None]-preds[:-1]
 val=residuals[:24];err=residuals[24:]
 radius=np.sort(abs(val),axis=0)[19]
 mae=abs(val).mean(0); winner=mae.argmin()
 models=['Last','Seasonal','3m mean','ETS','ARIMA','LightGBM']
 rows=[]
 for i,name in enumerate(models):
  e=err[:,i];m=abs(e).mean();r=radius[i];p=preds[-1,i]
  rows.append(dict(model=name,validation=mae[i],MAE=m,RMSE=np.sqrt((e**2).mean()),MASE=m/abs(y[12:-48]-y[:-60]).mean(),WAPE=100*sum(abs(e))/sum(y[-24:]),coverage=100*np.mean(abs(e)<=r),forecast=p,low=max(0,p-r),high=p+r))
 return dict(selected=models[winner],scores=rows,actual=y[-24:].tolist(),predictions=preds[-25:-1].round(2).T.tolist())
def clusters(df):
 rows=[]
 Z=StandardScaler().fit_transform(np.log1p(df.values)).T
 # Rows are sector trajectories; columns are months.
 Z=PCA(n_components=0.9).fit_transform(Z)
 for name,model in [('K-means',KMeans(4,n_init=20,random_state=7)),('Ward',AgglomerativeClustering(4)),('GMM',GaussianMixture(4,covariance_type='diag',random_state=7)),('HDBSCAN',HDBSCAN(min_cluster_size=3))]:
  L=model.fit_predict(Z);good=L>=0
  if not 1<len(set(L[good]))<good.sum():continue
  boot=np.random.default_rng(1);ari=[]
  for _ in range(20):
   idx=boot.choice(len(Z),int(.85*len(Z)),replace=False)
   ari.append(adjusted_rand_score(L[idx],model.fit_predict(Z[idx])))
  rows.append(dict(model=name,silhouette=silhouette_score(Z[good],L[good]),DB=davies_bouldin_score(Z[good],L[good]),ARI=np.mean(ari),labels=L.tolist(),noise=int(sum(~good))))
 return dict(points=Z[:,:2].round(3).tolist(),names=df.columns.tolist(),models=rows)
def analysis(df):
 x=df[['flow','stock','seekers']].astype(float);g=x.pct_change(12).dropna()*100
 X=sm.add_constant(g[['flow','seekers']]);y=g.stock
 fit=sm.OLS(y,X).fit(cov_type='HAC',cov_kwds={'maxlags':12})
 med=sm.QuantReg(y,X).fit(q=.5,max_iter=5000)
 coeff=pd.concat([fit.params,fit.conf_int(),fit.pvalues,med.params],axis=1);coeff.columns=['OLS','lower','upper','p','median']
 coeff['ex2020']=sm.OLS(y[y.index.year!=2020],X[X.index.year!=2020]).fit().params
 st=sm.tsa.STL(x.stock,period=12,robust=True).fit()
 breaks=rpt.Binseg(model='l2',min_size=12).fit(y.to_numpy()).predict(n_bkps=3)[:-1]
 return dict(summary=x.describe().T.assign(skew=x.skew(),kurtosis=x.kurt(),missing=x.isna().sum()).to_dict('index'),corr={k:g.corr(k).to_dict() for k in ['pearson','spearman','kendall']},coeff=coeff.to_dict('index'),r2=fit.rsquared,breaks=[str(y.index[i])[:7] for i in breaks],trend=st.trend.round(2).tolist(),season=st.seasonal.round(2).tolist())
def lab():
 rng=np.random.default_rng(42); cohort=rng.integers(1,7,2400); arm=rng.integers(0,2,2400); active=rng.random(2400)<(.56+.04*arm); paid=active&(rng.random(2400)<.25);duration=rng.geometric(.13,2400); weeks=np.arange(1,9)
 rates=[active[arm==i].mean() for i in (0,1)]
 from statsmodels.stats.proportion import proportions_ztest
 p=proportions_ztest([active[arm==i].sum() for i in (0,1)],np.bincount(arm))[1]
 return dict(funnel=[len(arm),int(active.sum()),int(paid.sum())],cohorts=[[100*(duration[paid&(cohort==i)]>=w).mean() for w in weeks] for i in range(1,7)],rates=rates,p=p,revenue=int(10*np.minimum(duration[paid],8).sum()),value=10*np.minimum(duration[paid],8).mean())
