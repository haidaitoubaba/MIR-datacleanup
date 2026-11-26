#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export MPLCONFIGDIR="${MPLCONFIGDIR:-$PWD/.matplotlib-cache}"

if [[ ! -x .venv/bin/python ]]; then
    found_python=""
    for candidate in /opt/homebrew/bin/python3 /usr/local/bin/python3 /Library/Frameworks/Python.framework/Versions/Current/bin/python3 python3; do
        if "$candidate" -c 'import sys; raise SystemExit(sys.version_info < (3, 11))' 2>/dev/null; then
            found_python="$candidate"
            break
        fi
    done
    if [[ -z "$found_python" ]]; then
        echo "Install Python 3.11 or newer and reopen this launcher."
        exit 1
    fi
    "$found_python" -m venv .venv
fi
if ! .venv/bin/python -B -c 'import numpy, scipy, sklearn, streamlit, threadpoolctl, openpyxl, matplotlib, lxml, brukeropusreader; assert streamlit.__version__ == "1.67.0"' 2>/dev/null; then
    .venv/bin/python -m pip install -r requirements.txt
fi

port="${MIR_PCA_PORT:-8515}"
url="http://127.0.0.1:$port"
if /usr/bin/curl --silent --fail --max-time 2 "$url/_stcore/health" >/dev/null; then
    echo "Port $port is already serving Streamlit. If that is this prototype, use its open tab."
    echo "To start another instance, set MIR_PCA_PORT to a free port."
    exit 1
fi

echo "MIR Cleanup Web  $url"
if [[ "${MIR_PCA_OPEN_BROWSER:-1}" == 1 ]]; then
    (
        for ((attempt=0; attempt<50; attempt++)); do
            if /usr/bin/curl --silent --fail --max-time 1 "$url/_stcore/health" >/dev/null; then
                /usr/bin/open "$url"
                break
            fi
            sleep 0.2
        done
    ) &
fi
exec .venv/bin/python -B -m streamlit run app.py --server.address 127.0.0.1 --server.port "$port" \
    --server.headless true --server.fileWatcherType none --browser.gatherUsageStats false
