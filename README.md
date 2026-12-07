# NOVA — Retail Intelligence Platform
Python / Streamlit / Pandas / NumPy / SQLite

## Run on Windows in VS Code
1. Extract this ZIP and open the `NOVA_Retail_Intelligence` folder in VS Code.
2. Open Terminal → New Terminal.
3. Create environment: `py -m venv .venv`
4. If PowerShell blocks activation, run: `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`
5. Activate: `.\.venv\Scripts\Activate.ps1`
6. Install: `python -m pip install --upgrade pip` then `pip install -r requirements.txt`
7. Start: `streamlit run app.py`

Alternative if activation is blocked: run `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` then `.\.venv\Scripts\python.exe -m streamlit run app.py`.

## Included capabilities
- 30 days of hourly synthetic transactions, queue samples and zone-level footfall.
- Date range and category filters, conversion = unique baskets / entrance entries.
- Hour-by-zone footfall heatmap and estimated aggregate dwell proxy.
- SKU demand forecast using moving average with day-of-week seasonality.
- Stock-out days, safety stock, reorder quantities, supplier-grouped PO CSV.
- Stock movement audit when a sale or adjustment changes stock.
- KMeans basket grouping and expanded retail categories.
- Admin-driven, stock-aware planning recommendations, privacy and retention controls, audit log, CSV validation/import.
- Excel/PDF report exports and optional OpenCV availability check.

## Important prototype boundaries
This is a local retail intelligence prototype using synthetic seed data. It does not connect to a real POS, shelf sensor, CCTV or camera stream. The live feed is operator-triggered simulation. The camera page deliberately does not activate a webcam or store frames. Production deployment needs calibrated sensor feeds, security review, privacy/legal review and operational validation. The dwell metric is a store-level net occupancy proxy, not individual dwell time.

## Test
`python -m pytest -q`

## Folder structure
- `app.py`: Streamlit app and pages
- `src/database.py`: SQLite schema, seed data, operations and audit
- `src/analytics.py`: KPIs, inventory risk, inventory, queue-data and anomaly helpers
- `src/forecasting.py`: 7-day per-SKU forecast
- `src/reports.py`: Excel and PDF exports
- `data/retail.db`: seeded SQLite database
- `pages/`: reserved for future multipage expansion
- `docs/`: report and architecture notes
- `tests/`: unit tests
