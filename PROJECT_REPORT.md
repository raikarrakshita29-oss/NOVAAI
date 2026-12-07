# NOVA — Retail Intelligence Project Report

## Abstract
NOVA is a local-first retail intelligence prototype combining shopper footfall, sales and inventory information in a Streamlit dashboard. Python, Pandas and NumPy handle analysis; SQLite stores operational records locally; scikit-learn supports shopper basket segmentation.

## Objectives
1. Estimate store conversion from transaction baskets and entrance footfall.
2. Monitor zone/hour traffic and an aggregate dwell proxy.
3. Estimate SKU demand and identify replenishment risk.
4. Generate admin-directed stock recommendations from current inventory, demand, lead times, unit costs and a purchase budget.
5. Keep the prototype local and minimize personal data.

## Architecture
Synthetic and imported store data → SQLite → Pandas/NumPy analytics and scikit-learn segmentation → Streamlit dashboard → operator decisions and reports.

## Core calculations
- Conversion = distinct basket IDs / entrance entries × 100.
- Demand forecast = recent daily moving average adjusted by weekday seasonality.
- Safety stock = z × demand standard deviation × square root of supplier lead time.
- Days to stock-out = current stock / forecast daily demand.
- Stock planning target = adjusted expected daily demand × requested coverage days.
- Suggested replenishment = maximum of zero and target stock minus current stock.
- KMeans features = basket amount, units and hour of day.

## Limitations
Synthetic data does not establish real-world accuracy. Store-level dwell is an occupancy proxy. Admin recommendations are planning suggestions and do not modify inventory or place supplier orders. No real camera, POS or shelf sensor is connected. Validate with real data and controlled pilots before operational use.
