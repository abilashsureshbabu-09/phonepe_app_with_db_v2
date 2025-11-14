#!/bin/bash
set -e
echo "Entrypoint: ensuring sample DB exists..."
if [ ! -f /app/data/sample.db ]; then
  echo "No sample.db found; running init_local.py"
  python init_local.py
else
  echo "sample.db present"
fi
# Optionally run ETL sample-run to refresh data
echo "Running ETL sample-run (commit)..."
python etl/etl.py --sample-run --commit || true
echo "Starting Streamlit..."
exec streamlit run streamlit_app/app.py --server.address 0.0.0.0 --server.port 8501
