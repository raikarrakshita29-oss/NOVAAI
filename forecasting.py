import numpy as np, pandas as pd
def forecast_sku(tx, sku, periods=7):
 d=tx[tx.sku==sku].copy()
 if d.empty:return pd.DataFrame({"date":pd.date_range(pd.Timestamp.today().normalize()+pd.Timedelta(days=1),periods=periods),"forecast":[0.0]*periods,"lower":[0.0]*periods,"upper":[0.0]*periods})
 d["date"]=pd.to_datetime(d.timestamp, format="mixed", errors="coerce").dt.date
 daily=d.groupby("date").units.sum().sort_index()
 if len(daily)<3: avg=float(daily.mean()) if len(daily) else 0; residual=0
 else:
  avg=float(daily.tail(7).mean()); dow=daily.groupby(pd.to_datetime(pd.Series(daily.index), errors="coerce").dt.dayofweek).mean()
  residual=float(daily.std() or 0)
 future=pd.date_range(pd.Timestamp.today().normalize()+pd.Timedelta(days=1),periods=periods)
 vals=[]
 for dt in future:
  seasonal=float(dow.get(dt.dayofweek,avg)/max(float(daily.mean()),.01)) if len(daily)>=3 else 1
  vals.append(max(0,avg*seasonal))
 return pd.DataFrame({"date":future,"forecast":vals,"lower":np.maximum(0,np.array(vals)-1.96*residual),"upper":np.array(vals)+1.96*residual})
def forecast_all(tx):
 inv_skus=tx.sku.dropna().unique()
 return {s:forecast_sku(tx,s) for s in inv_skus}
