import os
import sys
from pathlib import Path

# Add the current directory to the path so we can import etl module
sys.path.insert(0, str(Path(__file__).parent))

os.makedirs('data', exist_ok=True)
# create empty sqlite file if not exists (SQLAlchemy will create tables on insert)
dbpath = Path('data/sample.db')
if not dbpath.exists():
    dbpath.write_text('', encoding='utf-8')
# run ETL sample-run and commit
print('Running ETL sample-run to populate data/sample.db ...')
from etl.etl import run_etl
run_etl(Path('tests'), commit=True)
print('Done. Now run: streamlit run streamlit_app/app.py') 
