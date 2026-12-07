import numpy as np, pandas as pd, math
from .forecasting import forecast_sku
def build_kpis(tx,inv,q,ff):
 baskets=tx.basket_id.nunique() if len(tx) else 0
 entries=ff[ff.zone=="Entrance"].entries.sum() if len(ff) else 0
 conversion=100*baskets/max(entries,1)
 dwell=0.0
 if len(ff):
  f=ff[ff.zone=="Entrance"].groupby(pd.to_datetime(ff.timestamp, format="mixed", errors="coerce").dt.date).agg(entries=("entries","sum"),exits=("exits","sum"))
  dwell=float((f.entries-f.exits).clip(lower=0).sum()/max(f.entries.sum(),1)*60)
 return {"revenue":float(tx.amount.sum()),"baskets":int(baskets),"entries":int(entries),"conversion":conversion,"low_stock":int((inv.stock<=inv.reorder_level).sum()),"wait":float(q.wait_minutes.mean()) if len(q) else 0,"dwell":dwell}
def inventory_risk(inv,tx,z=1.65):
 rows=[]
 for _,r in inv.iterrows():
  f=forecast_sku(tx,r.sku,7);demand=float(f.forecast.mean()) if len(f) else float(r.daily_demand)
  hist=tx[tx.sku==r.sku].groupby(pd.to_datetime(tx[tx.sku==r.sku].timestamp, format="mixed", errors="coerce").dt.date).units.sum()
  sigma=float(hist.std()) if len(hist)>1 else max(demand*.25,1)
  lead=max(int(r.lead_time_days),1);safety=z*sigma*np.sqrt(lead);days=float(r.stock/max(demand,.01))
  target=demand*lead+safety;qty=max(0,int(np.ceil(target-r.stock)))
  rows.append({**r.to_dict(),"forecast_daily_demand":round(demand,2),"days_to_stockout":round(days,1),"safety_stock":int(np.ceil(safety)),"recommended_qty":qty,"status":"REORDER" if r.stock<=target else ("WATCH" if days<7 else "HEALTHY")})
 return pd.DataFrame(rows).sort_values(["days_to_stockout","recommended_qty"],ascending=[True,False])
def queue_prediction(q):
 if len(q)<5:return int(q.people_waiting.tail(3).mean() if len(q) else 0)
 d=q.copy();d["hour"]=pd.to_datetime(d.timestamp, format="mixed", errors="coerce").dt.hour;d["dow"]=pd.to_datetime(d.timestamp, format="mixed", errors="coerce").dt.dayofweek
 X=np.column_stack([d.hour,d.dow,d.active_desks]);y=d.people_waiting.to_numpy()
 try:
  from sklearn.ensemble import RandomForestRegressor
  m=RandomForestRegressor(n_estimators=60,random_state=7).fit(X,y)
  now=pd.Timestamp.now()+pd.Timedelta(minutes=30)
  return max(0,int(round(m.predict([[now.hour,now.dayofweek,int(d.active_desks.tail(1).iloc[0])]])[0])))
 except Exception:return max(0,int(round(y[-6:].mean())))
def desks_needed(people,target_wait,service_rate=2.0):
 # Approximate M/M/c capacity rule: utilization <= 0.80 and service throughput covers arrivals.
 target=max(float(target_wait),1)
 return max(1,int(np.ceil(max(people/0.8, people*2.2/target)/max(service_rate,0.1))))
def anomalies(series):
 x=np.asarray(series,dtype=float);mu=x.mean() if len(x) else 0;sd=x.std() if len(x) else 0
 return np.abs((x-mu)/sd)>2.5 if sd else np.zeros(len(x),dtype=bool)
