#!/bin/bash
# st.sh <команда> [json]: вызвать команду Studio в окне этой игры. Studio открыта заново: python -I find_studio.py --new
cd "$(dirname "$0")"
[ -f studio.id ] || python -I find_studio.py >/dev/null || exit 1
STUDIO=${STUDIO:-$(cat studio.id)} PYTHONIOENCODING=utf-8 timeout ${T:-240} python -I mcp.py call "$@" 2>&1
