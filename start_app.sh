#!/bin/bash
cd "$(dirname "$0")"
pkill -f streamlit || true
sleep 2
if [ -x ".venv/bin/python" ]; then
	.venv/bin/python -m streamlit run streamlit_app/app.py --logger.level=error
else
	streamlit run streamlit_app/app.py --logger.level=error
fi
