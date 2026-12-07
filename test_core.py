import pandas as pd
from src.analytics import inventory_risk, queue_prediction, desks_needed
from src.forecasting import forecast_sku

def test_forecast_seven_days():
 tx=pd.DataFrame({"sku":["x"]*5,"timestamp":pd.date_range("2025-01-01",periods=5).astype(str),"units":[2,3,2,4,3]})
 f=forecast_sku(tx,"x")
 assert len(f)==7 and (f.forecast>=0).all()

def test_inventory_risk_fields():
 inv=pd.DataFrame([{"sku":"x","product":"X","category":"G","stock":2,"reorder_level":5,"unit_cost":10,"daily_demand":2,"lead_time_days":3,"supplier":"S"}])
 tx=pd.DataFrame({"sku":["x"]*5,"timestamp":pd.date_range("2025-01-01",periods=5).astype(str),"units":[2,3,2,4,3]})
 r=inventory_risk(inv,tx)
 assert {"days_to_stockout","safety_stock","recommended_qty","status"}.issubset(r.columns)

def test_queue_logic():
 q=pd.DataFrame({"timestamp":pd.date_range("2025-01-01",periods=10,freq="h").astype(str),"people_waiting":[2,3,4,5,6,7,8,6,5,4],"active_desks":[3]*10})
 assert queue_prediction(q)>=0
 assert desks_needed(12,5)>=1
