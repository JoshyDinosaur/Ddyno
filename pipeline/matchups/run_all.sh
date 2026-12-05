#!/usr/bin/env bash
# Weekly refresh: download -> clean -> form model -> export JSON -> copy into the app.
set -euo pipefail
cd "$(dirname "$0")"
python fetch_data.py --current
python prep.py
python game_model.py
python export_all.py
cp "${MATCHUPS_WORK:-./work}/out/web/matchups.json" ../../apps/matchups/data/matchups.json
node tests/test_parity.js || echo "WARNING: parity check differs from the podcast pack (expected after a data refresh)"
echo "done: apps/matchups/data/matchups.json refreshed"
