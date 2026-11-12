#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
exec uv run streamlit run app/main.py --server.headless true --browser.gatherUsageStats false --server.address 127.0.0.1 --server.port 8501
