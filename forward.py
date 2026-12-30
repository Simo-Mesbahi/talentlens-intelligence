"""Three time blocks; no holdout values enter calibration or model selection."""
from pathlib import Path
import numpy as np, json, warnings
from statsmodels.tsa.holtwinters import ExponentialSmoothing
from statsmodels.tsa.statespace.sarimax import SARIMAX
from xgboost import XGBRegressor
from lightgbm import LGBMRegressor
from sklearn.linear_model import Ridge
from threadpoolctl import threadpool_limits
names=['Last','Seasonal','Moving 3','ETS','SARIMA','Ridge','LightGBM','XGBoost','Median ensemble']
def predict(a):
 z=np.lib.stride_tricks.sliding_window_view(a,13)
 train=z[:,:12];test=a[-12:][None,:];target=z[:,12]
 def reg(model):return float(model.fit(train,target).predict(test)[0])
 scale=max(1.,np.mean(a))
 ets=scale*ExponentialSmoothing(a/scale,trend='add',seasonal='add',seasonal_periods=12).fit().forecast()[0]
 sar=SARIMAX(a/scale,order=(1,0,0),seasonal_order=(0,1,0,12),simple_differencing=True).fit(disp=False,method='powell',maxiter=120)
 ar=scale*sar.forecast()[0]+a[-12]
 lgb=reg(LGBMRegressor(n_estimators=50,num_leaves=7,n_jobs=1,random_state=81,verbosity=-1))
 xgb=reg(XGBRegressor(n_estimators=60,max_depth=3,learning_rate=.08,n_jobs=1,random_state=81))
 ridge=reg(Ridge(alpha=1.))
 return np.maximum(0,[a[-1],a[-12],a[-3:].mean(),ets,ar,ridge,lgb,xgb,np.median([ets,ar,lgb,xgb,ridge])])
def evaluate(y):
 y=np.array(y,float)
 with warnings.catch_warnings(record=True) as w,threadpool_limits(limits=1):
  warnings.simplefilter('always')
  pred=np.vstack([predict(y[:i]) for i in range(len(y)-72,len(y)+1)])
  flags=sum('converge' in str(t.message).lower() for t in w)
 errors=y[-72:,None]-pred[:-1]
 val,cal,test=np.split(errors,3)
 radius=np.sort(abs(cal),axis=0)[19]
 mae=abs(val).mean(axis=0)
 rows=[]
 for i,n in enumerate(names):
  e=test[:,i]; delta=abs(test[:,0])-abs(e)
  idx=(np.random.default_rng(314).integers(0,24,(4000,6,1))+np.arange(4))%24
  ci=np.quantile(delta[idx].mean(axis=(1,2)),[.025,.975])
  lo,hi=np.maximum(0,pred[-25:,i]-radius[i]),pred[-25:,i]+radius[i]
  def pin(bound,tau):
   r=y[-24:]-bound[:-1]
   return np.maximum(r*tau,r*(tau-1)).mean()
  rows.append(dict(model=n,validation=mae[i],MAE=abs(e).mean(),RMSE=np.sqrt(np.mean(e**2)),MASE=abs(e).mean()/abs(y[12:-72]-y[:-84]).mean(),WAPE=100*sum(abs(e))/sum(y[-24:]),coverage=100*np.mean(abs(e)<=radius[i]),forecast=pred[-1,i],low=lo[-1],high=hi[-1],pin10=pin(lo,.1),pin90=pin(hi,.9),gain=delta.mean(),gainLow=ci[0],gainHigh=ci[1]))
 return dict(selected=names[mae.argmin()],scores=rows,actual=y[-24:].tolist(),predictions=pred[-25:-1].round(3).T.tolist(),warnings=flags,fitEnd='2020-11',selectionEnd='2022-11',calibrationEnd='2024-11',testEnd='2026-11',trace=pred.round(4).tolist())
def main():
 p=Path('public');d=json.load(open(p/'data.json'));sec=json.load(open(p/'sectors.json'))
 ids={'Vacancies':2,'Jobseekers':3,'New positions':1}
 result={}
 for name in d['models']:
  y=[r[ids[name]] for r in d['market']] if name in ids else [x[2] for x in sorted(sec) if x[1]==name]
  a=evaluate(y);result[name]=a
  print(name,a['selected'],a['warnings'],[round(r['MAE'],2) for r in a['scores']],flush=True)
 (p/'forward.json').write_text(json.dumps(result,ensure_ascii=False,separators=(',',':'),allow_nan=False))
if __name__=='__main__':main()
