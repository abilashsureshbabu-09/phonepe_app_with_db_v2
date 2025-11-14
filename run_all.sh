#!/bin/bash
# Master automation: reset DB, reload data, and start app
set -e

echo "Resetting and reloading database..."
bash reset_and_reload.sh

echo "Starting Streamlit app..."
bash start_app.sh
