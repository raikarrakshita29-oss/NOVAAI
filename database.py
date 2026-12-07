import sqlite3, random
from pathlib import Path
from datetime import datetime,timedelta
import numpy as np, pandas as pd
DB=Path(__file__).resolve().parents[1]/"data"/"retail.db"
def db():
 DB.parent.mkdir(parents=True,exist_ok=True);c=sqlite3.connect(DB,check_same_thread=False);c.execute("PRAGMA journal_mode=WAL");return c
def log(c,event,details): c.execute("INSERT INTO audit_log(timestamp,event,details) VALUES(?,?,?)",(datetime.now().isoformat(timespec="seconds"),event,details))
def init_db():
 with db() as c:
  c.executescript("""
  CREATE TABLE IF NOT EXISTS transactions(id INTEGER PRIMARY KEY,timestamp TEXT,basket_id TEXT,category TEXT,amount REAL,units INTEGER,sku TEXT);
  CREATE TABLE IF NOT EXISTS inventory(sku TEXT PRIMARY KEY,product TEXT,category TEXT,stock INTEGER,reorder_level INTEGER,unit_cost REAL,daily_demand REAL,lead_time_days INTEGER,supplier TEXT);
  CREATE TABLE IF NOT EXISTS queue_samples(id INTEGER PRIMARY KEY,timestamp TEXT,people_waiting INTEGER,active_desks INTEGER,wait_minutes REAL);
  CREATE TABLE IF NOT EXISTS footfall(id INTEGER PRIMARY KEY,timestamp TEXT,zone TEXT,entries INTEGER,exits INTEGER);
  CREATE TABLE IF NOT EXISTS stock_movements(id INTEGER PRIMARY KEY,timestamp TEXT,sku TEXT,change_qty INTEGER,reason TEXT,reference_id TEXT);
  CREATE TABLE IF NOT EXISTS alerts(id INTEGER PRIMARY KEY,timestamp TEXT,severity TEXT,category TEXT,message TEXT,action TEXT,acknowledged INTEGER DEFAULT 0);
  CREATE TABLE IF NOT EXISTS audit_log(id INTEGER PRIMARY KEY,timestamp TEXT,event TEXT,details TEXT);
  """)
  if c.execute("SELECT COUNT(*) FROM inventory").fetchone()[0]==0: seed(c)
  ensure_extended_catalog(c)

def ensure_extended_catalog(c):
 # Add-on catalog migration for stores upgrading an existing NOVA database.
 items=[
  ("SKU-111","Yoga mat","Sports & Outdoors",26,10,520,1.8,6,"ActiveLife"),
  ("SKU-112","Water bottle","Sports & Outdoors",48,16,180,2.4,4,"ActiveLife"),
  ("SKU-113","Building blocks set","Toys & Games",31,12,390,1.6,5,"PlayHouse"),
  ("SKU-114","Board game","Toys & Games",22,9,450,1.1,7,"PlayHouse"),
  ("SKU-115","Notebook pack","Books & Stationery",75,24,95,4.0,3,"PaperPoint"),
  ("SKU-116","Ballpoint pen set","Books & Stationery",88,30,65,5.2,3,"PaperPoint"),
  ("SKU-117","Face moisturizer","Beauty",42,15,310,2.7,4,"GlowCare"),
  ("SKU-118","Pet food 1 kg","Pet Supplies",36,14,220,2.0,4,"PetWorld"),
  ("SKU-119","Car phone holder","Automotive",19,8,275,1.0,6,"AutoPlus"),
  ("SKU-120","Non-stick pan","Kitchen & Dining",29,11,640,1.5,5,"HomeHub"),
 ]
 existing={r[0] for r in c.execute("SELECT sku FROM inventory").fetchall()}
 fresh=[r for r in items if r[0] not in existing]
 if fresh:
  c.executemany("INSERT OR IGNORE INTO inventory VALUES(?,?,?,?,?,?,?,?,?)",fresh)
  now=datetime.now()
  rng=random.Random(117)
  for sku,product,category,stock,reorder,cost,demand,lead,supplier in fresh:
   for day in range(29,-1,-1):
    for _ in range(rng.randint(1,3)):
     ts=now-timedelta(days=day,hours=rng.randint(9,20),minutes=rng.randint(0,59))
     c.execute("INSERT INTO transactions(timestamp,basket_id,category,amount,units,sku) VALUES(?,?,?,?,?,?)",
      (ts.isoformat(timespec="minutes"),f"CAT-{sku}-{day}-{rng.randint(1,9999)}",category,round(rng.uniform(cost,cost*2.8),2),rng.randint(1,3),sku))
  log(c,"Catalog expanded",f"Added {len(fresh)} product SKUs across additional categories")

def seed(c):
 random.seed(42);np.random.seed(42);now=datetime.now().replace(minute=0,second=0,microsecond=0)
 inv=[("SKU-101","Wireless earbuds","Electronics",38,18,850,4.2,5,"TechSource"),("SKU-102","USB-C cable","Electronics",92,25,110,6.5,3,"TechSource"),("SKU-103","Rice 5 kg","Grocery",44,18,260,3.8,2,"FreshMart"),("SKU-104","Shampoo 650 ml","Personal Care",55,22,190,4.1,4,"DailyNeeds"),("SKU-105","Storage box","Home",64,15,145,1.7,6,"HomeHub"),("SKU-106","Cotton T-shirt","Fashion",28,16,240,3.2,7,"StyleSupply"),("SKU-107","LED bulb","Home",51,14,95,2.1,5,"HomeHub"),("SKU-108","Coffee 200 g","Grocery",39,18,175,3.6,3,"FreshMart"),("SKU-109","Power bank","Electronics",21,12,690,2.5,5,"TechSource"),("SKU-110","Hand wash","Personal Care",70,20,75,2.9,2,"DailyNeeds")]
 c.executemany("INSERT INTO inventory VALUES(?,?,?,?,?,?,?,?,?)",inv)
 cats=["Grocery","Electronics","Personal Care","Home","Fashion"];sc={"Grocery":["SKU-103","SKU-108"],"Electronics":["SKU-101","SKU-102","SKU-109"],"Personal Care":["SKU-104","SKU-110"],"Home":["SKU-105","SKU-107"],"Fashion":["SKU-106"]}
 tx=[];ff=[];q=[]
 for day in range(29,-1,-1):
  d=now-timedelta(days=day);wk=d.weekday()>=5
  for h in range(9,22):
   peak=1.9 if h in (12,13,18,19,20) else .8
   n=max(1,int(np.random.poisson((8 if wk else 5)*peak)))
   for j in range(n):
    cat=random.choice(cats);sku=random.choice(sc[cat]);ts=d.replace(hour=h,minute=random.randrange(60))
    tx.append((ts.isoformat(timespec="minutes"),f"B{d:%y%m%d}-{h}-{j//2}",cat,round(random.uniform(120,3000),2),random.randint(1,4),sku))
   desks=4 if h in (12,13,18,19,20) else 3;people=max(0,int(np.random.poisson((5 if wk else 3)*peak)))
   q.append((d.replace(hour=h).isoformat(timespec="minutes"),people,desks,round(max(0,people*2.2/desks+np.random.normal(1,.4)),1)))
   for zone,weight in [("Entrance",1),("Electronics",.45),("Grocery",.9),("Fashion",.5),("Checkout",.65)]:
    en=max(0,int(np.random.poisson((18 if wk else 13)*peak*weight)));ff.append((d.replace(hour=h).isoformat(timespec="minutes"),zone,en,int(en*random.uniform(.7,1.1))))
 c.executemany("INSERT INTO transactions(timestamp,basket_id,category,amount,units,sku) VALUES(?,?,?,?,?,?)",tx)
 c.executemany("INSERT INTO queue_samples(timestamp,people_waiting,active_desks,wait_minutes) VALUES(?,?,?,?)",q)
 c.executemany("INSERT INTO footfall(timestamp,zone,entries,exits) VALUES(?,?,?,?)",ff);log(c,"Database seeded","30 days of synthetic data")
def read(name):
 if name not in {"transactions","inventory","queue_samples","footfall","stock_movements","alerts","audit_log"}: raise ValueError(name)
 with db() as c:return pd.read_sql_query(f"SELECT * FROM {name}",c)
def add_sale(cat,amount,units,sku=None):
 with db() as c:
  bid="LIVE-"+datetime.now().strftime("%H%M%S%f");ts=datetime.now().isoformat(timespec="seconds")
  c.execute("INSERT INTO transactions(timestamp,basket_id,category,amount,units,sku) VALUES(?,?,?,?,?,?)",(ts,bid,cat,amount,units,sku))
  if sku:
   c.execute("UPDATE inventory SET stock=MAX(0,stock-?) WHERE sku=?",(units,sku));c.execute("INSERT INTO stock_movements(timestamp,sku,change_qty,reason,reference_id) VALUES(?,?,?,?,?)",(ts,sku,-units,"Live sale",bid))
  log(c,"Sale recorded",f"{bid}: {cat}, {units} units")
def adjust_stock(sku,delta,reason="Manual adjustment"):
 with db() as c:
  ts=datetime.now().isoformat(timespec="seconds");c.execute("UPDATE inventory SET stock=MAX(0,stock+?) WHERE sku=?",(delta,sku));c.execute("INSERT INTO stock_movements(timestamp,sku,change_qty,reason) VALUES(?,?,?,?)",(ts,sku,delta,reason));log(c,"Stock changed",f"{sku}: {delta}, {reason}")
def queue_event(people,desks):
 with db() as c:c.execute("INSERT INTO queue_samples(timestamp,people_waiting,active_desks,wait_minutes) VALUES(?,?,?,?)",(datetime.now().isoformat(timespec="seconds"),people,desks,round(people*2.2/max(desks,1),1)))
def alert(sev,cat,msg,action):
 with db() as c:c.execute("INSERT INTO alerts(timestamp,severity,category,message,action) VALUES(?,?,?,?,?)",(datetime.now().isoformat(timespec="seconds"),sev,cat,msg,action))
def ack(i):
 with db() as c:c.execute("UPDATE alerts SET acknowledged=1 WHERE id=?",(int(i),))
def retention(days):
 cutoff=(datetime.now()-timedelta(days=days)).isoformat()
 with db() as c:
  for t in ["transactions","queue_samples","footfall","stock_movements","alerts"]:c.execute(f"DELETE FROM {t} WHERE timestamp<?",(cutoff,))
  log(c,"Retention cleanup",f"Deleted records older than {days} days")
