import streamlit as st, pandas as pd, numpy as np, random
from datetime import date,timedelta,datetime
from src.database import init_db,read,add_sale,adjust_stock,queue_event,alert,ack,retention
from src.analytics import build_kpis,inventory_risk,queue_prediction,desks_needed,anomalies
from src.forecasting import forecast_sku
from src.reports import excel_report,pdf_report
import plotly.express as px
st.set_page_config(page_title="NOVA Retail Intelligence",page_icon="◈",layout="wide")
init_db()
dark=st.sidebar.toggle("Dark appearance",False)
if dark: st.markdown("<style>.stApp{background:#101522;color:#f4f5fa}.metric-card{background:#1c2638}</style>",unsafe_allow_html=True)
st.markdown("<style>@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;600;700&family=Manrope:wght@600;800&display=swap');.stApp{font-family:'DM Sans',sans-serif}.block-container{padding-top:2rem}h1,h2{font-family:Manrope}.stMetric{background:rgba(120,100,255,.07);padding:12px;border-radius:14px}</style>",unsafe_allow_html=True)
st.sidebar.markdown("# ◈ NOVA");st.sidebar.caption("LOCAL RETAIL INTELLIGENCE")
st.sidebar.markdown("---")
st.sidebar.caption(f"Today · {date.today().strftime('%d %b %Y')}")
pages=["Overview","Shopper Analytics","Inventory & Forecast","Live Camera","Data & Privacy","CSV Import"]
page=st.sidebar.radio("WORKSPACE",pages)
start,end=st.sidebar.date_input("Date range",[date.today()-timedelta(days=29),date.today()])
cats_all=read("transactions").category.dropna().unique().tolist()
selected=st.sidebar.multiselect("Categories",cats_all,default=cats_all)
@st.cache_data(ttl=3)
def data(name): return read(name)
tx=data("transactions");inv=data("inventory");q=data("queue_samples");ff=data("footfall")
tx["dt"]=pd.to_datetime(tx.timestamp, format="mixed", errors="coerce");q["dt"]=pd.to_datetime(q.timestamp, format="mixed", errors="coerce");ff["dt"]=pd.to_datetime(ff.timestamp, format="mixed", errors="coerce")
tx=tx[(tx.dt.dt.date>=start)&(tx.dt.dt.date<=end)&(tx.category.isin(selected))]
q=q[(q.dt.dt.date>=start)&(q.dt.dt.date<=end)];ff=ff[(ff.dt.dt.date>=start)&(ff.dt.dt.date<=end)]
k=build_kpis(tx,inv,q,ff);risk=inventory_risk(inv,tx)
st.title("Retail Intelligence")
clock_col, refresh_col = st.columns([5,1])
with clock_col:
 @st.fragment(run_every=1)
 def live_clock():
  now=datetime.now()
  st.markdown(f"<div style='padding:12px 16px;border-radius:14px;background:linear-gradient(110deg,rgba(118,101,255,.16),rgba(38,180,170,.10));border:1px solid rgba(118,101,255,.22)'><span style='font-size:12px;letter-spacing:1.5px;color:#8b80ff;font-weight:700'>STORE OPERATIONS · LOCAL TIME</span><div style='font-size:22px;font-weight:800'>{now.strftime('%A, %d %B %Y')} &nbsp; · &nbsp; {now.strftime('%I:%M:%S %p')}</div><span style='font-size:12px;opacity:.7'>Live local clock · auto-updates every second</span></div>",unsafe_allow_html=True)
 live_clock()
with refresh_col:
 st.write("")
 st.write("")
 if st.button("↻ Refresh",use_container_width=True):
  st.cache_data.clear();st.rerun()
st.caption("A privacy-first operational command centre · local SQLite analytics")
if page=="Overview":
 cols=st.columns(4)
 for col,label,val in zip(cols,["Revenue","Shopper baskets","Footfall entries","Conversion"],[f"₹{k['revenue']:,.0f}",k["baskets"],k["entries"],f"{k['conversion']:.1f}%"]):col.metric(label,val)
 a,b=st.columns(2)
 with a:
  st.subheader("Hourly revenue")
  hourly=tx.assign(hour=tx.dt.dt.hour).groupby("hour").amount.sum().reset_index()
  if len(hourly):st.plotly_chart(px.line(hourly,x="hour",y="amount",markers=True),use_container_width=True)
 with b:
  st.subheader("Inventory status")
  st.plotly_chart(px.bar(risk,x="product",y="stock",color="status"),use_container_width=True)
 st.subheader("Live feed simulator")
 live=st.toggle("Simulate live feed",False)
 if live:
  @st.fragment(run_every=3)
  def live_panel():
   row=inv.sample(1).iloc[0]
   add_sale(row.category,round(random.uniform(100,1200),2),1,row.sku)
   queue_event(random.randint(0,12),random.randint(2,5))
   st.cache_data.clear()
   st.success("Synthetic POS sale and anonymous queue sample received.")
   st.caption("Live simulation writes only demo transaction/count events to local SQLite. Turn the toggle off to stop.")
  live_panel()
 st.download_button("Download Excel report",excel_report(k,risk),"nova_daily_report.xlsx")
 st.download_button("Download PDF report",pdf_report(k),"nova_daily_report.pdf")
elif page=="Shopper Analytics":
 st.subheader("Shopper analytics")
 c=st.columns(4)
 for col,l,v in zip(c,["Baskets","Entries","True conversion","Estimated dwell proxy"],[k["baskets"],k["entries"],f"{k['conversion']:.1f}%",f"{k['dwell']:.1f} min"]):col.metric(l,v)
 st.caption("Conversion = distinct baskets ÷ entrance entries. Dwell proxy estimates net occupancy from entry/exit differences; it is not individual-level dwell tracking.")
 if len(ff):
  ff["hour"]=ff.dt.dt.hour;heat=ff.pivot_table(index="hour",columns="zone",values="entries",aggfunc="sum",fill_value=0)
  st.subheader("Zone footfall heatmap · hour × zone")
  st.plotly_chart(px.imshow(heat,aspect="auto",color_continuous_scale="Viridis",labels=dict(x="Zone",y="Hour",color="Entries")),use_container_width=True)
 st.subheader("Basket segments · KMeans")
 if len(tx)>=4:
  from sklearn.cluster import KMeans
  z=tx.copy();z["hour"]=z.dt.dt.hour
  X=z[["amount","units","hour"]].astype(float);X=(X-X.mean())/(X.std().replace(0,1))
  z["cluster"]=KMeans(n_clusters=min(3,len(z)),n_init=10,random_state=4).fit_predict(X)
  st.plotly_chart(px.scatter(z,x="amount",y="units",color=z.cluster.astype(str),hover_data=["category","hour"]),use_container_width=True)
elif page=="Inventory & Forecast":
 st.subheader("Demand forecast and stock-out prevention")
 st.dataframe(risk,use_container_width=True,hide_index=True)
 sku=st.selectbox("Forecast SKU",inv.sku.tolist())
 fc=forecast_sku(tx,sku)
 st.caption(f"7-day estimated demand: {fc.forecast.sum():.1f} units · Average per day: {fc.forecast.mean():.1f} units")
 po=risk[risk.recommended_qty>0].copy()
 if len(po):
  po["estimated_cost"]=po.recommended_qty*po.unit_cost
  st.download_button("Generate purchase order CSV",po.groupby("supplier",as_index=False).agg(items=("sku","count"),units=("recommended_qty","sum"),estimated_cost=("estimated_cost","sum")).to_csv(index=False),"purchase_orders_by_supplier.csv")
 sku2=st.selectbox("Adjust stock SKU",inv.sku.tolist(),key="adjust")
 delta=st.number_input("Stock change",value=10,step=1)
 if st.button("Update stock"):adjust_stock(sku2,int(delta));st.cache_data.clear();st.success("Stock movement logged.")
elif page=="Live Camera":
 st.subheader("Local camera prototype")
 st.success("NO IMAGES STORED")
 st.warning("Camera processing is optional and requires a local OpenCV installation and webcam permission. This demo intentionally does not activate a camera automatically.")
 st.markdown("Anonymous count samples are retained locally only when supplied by an integrated source. A production vision integration should process frames in memory and persist only people counts.")
 try:
  import cv2
  st.info(f"OpenCV available: {cv2.__version__}. HOG person detector can be added for a connected webcam pilot.")
 except ImportError:st.info("OpenCV is not installed in this build; no camera access is attempted.")
elif page=="Data & Privacy":
 st.subheader("Stock-aware decision workspace")
 st.caption("Enter the admin's operational requirement. NOVA evaluates it against current inventory, demand estimates, reorder levels, lead times and unit costs.")
 st.success("LOCAL PROCESSING · SQLite database · no cloud AI API")
 st.markdown("- No face recognition or identity tracking\\n- Demo data is synthetic\\n- Aggregate footfall counts only\\n- No image frames stored\\n- Operational records remain in the local SQLite database")
 inv_categories=sorted(inv.category.dropna().unique().tolist())
 with st.form("stock_decision_form"):
  objective=st.selectbox("What decision do you want to make?",["Replenishment plan","Prepare for higher demand","Reduce excess inventory","Review a category"])
  scope=st.selectbox("Product scope",["All categories"]+inv_categories)
  coverage=st.slider("Target stock coverage (days)",3,30,14)
  budget=st.number_input("Maximum purchase budget (₹)",min_value=0.0,value=25000.0,step=1000.0)
  demand_change=st.slider("Expected demand change (%)",-50,100,0,5)
  admin_note=st.text_area("Admin notes / context",placeholder="Example: prepare for weekend demand, a local promotion, or a supplier delay")
  submitted=st.form_submit_button("Generate stock-aware recommendation",type="primary")
 if submitted:
  scoped=inv.copy() if scope=="All categories" else inv[inv.category==scope].copy()
  if scoped.empty:
   st.warning("No inventory records are available for this selection.")
  else:
   scoped["expected_daily_demand"]=scoped.daily_demand.clip(lower=0)*(1+demand_change/100)
   scoped["target_units"]=(scoped.expected_daily_demand*coverage).apply(np.ceil).astype(int)
   scoped["suggested_qty"]=(scoped.target_units-scoped.stock).clip(lower=0).astype(int)
   scoped["estimated_cost"]=scoped.suggested_qty*scoped.unit_cost
   scoped["stock_cover_days"]=scoped.stock/scoped.expected_daily_demand.clip(lower=.01)
   scoped["recommendation"]=np.where(scoped.stock<=scoped.reorder_level,"Replenish soon",np.where(scoped.stock_cover_days<coverage,"Plan replenishment","Stock adequate"))
   if objective=="Reduce excess inventory":
    scoped["recommendation"]=np.where(scoped.stock_cover_days>coverage*1.5,"Review excess / pause reorder",scoped.recommendation)
    scoped["suggested_qty"]=0;scoped["estimated_cost"]=0
   scoped=scoped.sort_values(["recommendation","stock_cover_days"])
   affordable=scoped.copy()
   affordable["running_cost"]=affordable.estimated_cost.cumsum()
   affordable["within_budget"]=affordable.running_cost<=budget
   affordable["budgeted_qty"]=np.where(affordable.within_budget,affordable.suggested_qty,0)
   affordable["budgeted_cost"]=affordable.budgeted_qty*affordable.unit_cost
   st.subheader("Generated recommendation")
   m1,m2,m3=st.columns(3)
   m1.metric("SKUs assessed",len(affordable))
   m2.metric("Suggested units",int(affordable.budgeted_qty.sum()))
   m3.metric("Estimated spend",f"₹{affordable.budgeted_cost.sum():,.0f}")
   st.caption(f"Objective: {objective} · Scope: {scope} · Coverage target: {coverage} days · Demand adjustment: {demand_change:+d}%")
   if admin_note.strip(): st.info(f"Admin context: {admin_note.strip()}")
   st.dataframe(affordable[["sku","product","category","stock","reorder_level","expected_daily_demand","stock_cover_days","suggested_qty","budgeted_qty","budgeted_cost","recommendation","supplier"]],use_container_width=True,hide_index=True)
   st.download_button("Download recommendation CSV",affordable.to_csv(index=False),"nova_stock_recommendation.csv","text/csv")
   st.caption("Suggestions are planning outputs only. They do not change stock or place supplier orders. Budget allocation follows the displayed SKU order.")
 days=st.slider("Operational data retention window (days)",7,365,90)
 if st.button("Apply retention cleanup"):
  retention(days);st.cache_data.clear();st.success("Old operational records deleted.")
 st.subheader("Audit log");st.dataframe(read("audit_log").tail(100),use_container_width=True,hide_index=True)
 st.subheader("Stock movement log");st.dataframe(read("stock_movements").tail(100),use_container_width=True,hide_index=True)

elif page=="CSV Import":
 st.subheader("Import store data")
 up=st.file_uploader("Upload transactions CSV",type="csv")
 if up:
  try:
   df=pd.read_csv(up);required={"timestamp","basket_id","category","amount","units"}
   if not required.issubset(df.columns):st.error(f"Missing columns: {sorted(required-set(df.columns))}")
   else:
    df["timestamp"]=pd.to_datetime(df.timestamp,format="mixed",errors="raise");df["amount"]=pd.to_numeric(df.amount,errors="raise");df["units"]=pd.to_numeric(df.units,errors="raise")
    st.success(f"Validated {len(df)} rows");st.dataframe(df.head(20),use_container_width=True)
    if st.button("Import validated rows"):
     with __import__("src.database",fromlist=["db"]).db() as con:
      for _,r in df.iterrows():con.execute("INSERT INTO transactions(timestamp,basket_id,category,amount,units,sku) VALUES(?,?,?,?,?,?)",(r.timestamp.isoformat(),str(r.basket_id),str(r.category),float(r.amount),int(r.units),str(r.sku) if "sku" in df and pd.notna(r.get("sku")) else None))
     st.cache_data.clear();st.success("Imported.")
  except Exception as e:st.error(f"CSV validation failed: {e}")
