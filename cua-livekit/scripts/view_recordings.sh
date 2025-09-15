#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

PORT=${1:-8080}

echo "🌐 Starting CUA Recordings Web Viewer..."
echo "📁 Serving recordings from: $(pwd)/recordings/"
echo "🔗 Open your browser to: http://localhost:$PORT"
echo "Press Ctrl+C to stop the web viewer"

python3 scripts/web_viewer.py $PORT
