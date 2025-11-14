# PhonePe Transaction Insights — Local runnable package

## Goal
This package is prepared so you can run the Streamlit app locally **without requiring Postgres**. It uses a local SQLite database initialized from sample PhonePe JSONs.

## Quickstart (local)
1. Create a virtual environment and activate it (recommended).
2. Install dependencies:
   ```
   python -m pip install -r requirements.txt
   ```
3. Initialize local DB and load sample data:
   ```
   python init_local.py
   ```
   This creates `data/sample.db` and loads a few sample JSONs into tables.

4. Run the Streamlit app:
   ```
   streamlit run streamlit_app/app.py
   ```

5. In the app, choose views (Overview, Top Entities, Map, Time Series). Map requires placing a GeoJSON at `streamlit_app/india_states.geojson` — if not present, map view will show a warning.

## Notes
- The app auto-connects to the SQLite DB at `data/sample.db` by default.
- To connect to your own Postgres, set environment variables as per `.env.example` or export DB_DRIVER=postgresql and related vars.
