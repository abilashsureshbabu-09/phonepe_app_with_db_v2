#!/bin/bash
# Delete existing SQLite DB
rm -f data/sample.db

# Recreate DB using schema
sqlite3 data/sample.db < sql/schema.sql

# Run ETL/data loading script
python3 init_local.py

echo "Database reset and data loaded."
