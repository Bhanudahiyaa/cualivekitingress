#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh
need "$ENGINE"

# Optimized Docker run command for better performance
$ENGINE run -d \
  --shm-size=2g \
  --cpus="4" \
  -m 6g \
  -p 8082:8080 \
  -p 6901:6901 \
  -p 4900-4905:4900-4905 \
  -p 8002:8000 \
  -p 5901:5901 \
  -e VNCOPTIONS=-disableBasicAuth \
  -e CHROME_FLAGS="--no-sandbox --disable-dev-shm-usage --disable-gpu --disable-software-rasterizer --disable-background-timer-throttling --disable-backgrounding-occluded-windows --disable-renderer-backgrounding --disable-features=TranslateUI --disable-ipc-flooding-protection --disable-web-security --disable-features=VizDisplayCompositor --disable-extensions --disable-plugins --disable-images --disable-javascript --disable-default-apps --disable-sync --disable-translate --disable-logging --disable-gpu-logging --disable-gpu-sandbox --disable-software-rasterizer --disable-background-networking --disable-background-timer-throttling --disable-client-side-phishing-detection --disable-component-extensions-with-background-pages --disable-default-apps --disable-domain-reliability --disable-features=TranslateUI --disable-hang-monitor --disable-ipc-flooding-protection --disable-popup-blocking --disable-prompt-on-repost --disable-renderer-backgrounding --disable-sync --disable-web-resources --no-first-run --no-default-browser-check --no-pings --no-zygote --single-process --disable-dev-shm-usage --memory-pressure-off --max_old_space_size=4096" \
  --name cua \
  --network livekit-network \
  docker.io/trycua/cua-ubuntu:latest
