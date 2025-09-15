#!/usr/bin/env bash
set -euo pipefail; source scripts/common.sh

echo "🔧 Optimizing Chrome for Kasm Desktop..."

# Check if CUA container is running
if ! docker ps | grep -q "cua"; then
    echo "❌ CUA container is not running. Please start it first:"
    echo "   ./scripts/up_cua.sh"
    exit 1
fi

echo "📋 Applying Chrome optimizations..."

# Create Chrome optimization script
docker exec -it --user root cua bash -c 'cat > /tmp/optimize_chrome.sh << "EOF"
#!/bin/bash

# Create Chrome user data directory with optimized settings
mkdir -p /home/kasm-user/.config/google-chrome/Default

# Create Chrome preferences file with performance optimizations
cat > /home/kasm-user/.config/google-chrome/Default/Preferences << "PREFERENCES"
{
   "profile": {
      "content_settings": {
         "pattern_pairs": {
            "https://*,*": {
               "images": 2
            }
         }
      }
   },
   "browser": {
      "enabled_labs_experiments": [
         "enable-quic@2"
      ]
   },
   "net": {
      "network_prediction_options": 2
   },
   "translate": {
      "enabled": false
   },
   "profile": {
      "default_content_setting_values": {
         "images": 2,
         "plugins": 2,
         "popups": 2,
         "geolocation": 2,
         "notifications": 2,
         "media_stream": 2
      }
   }
}
PREFERENCES

# Create Chrome flags file
cat > /home/kasm-user/.config/google-chrome/Default/launch_flags << "FLAGS"
--no-sandbox
--disable-dev-shm-usage
--disable-gpu
--disable-software-rasterizer
--disable-background-timer-throttling
--disable-backgrounding-occluded-windows
--disable-renderer-backgrounding
--disable-features=TranslateUI
--disable-ipc-flooding-protection
--disable-web-security
--disable-features=VizDisplayCompositor
--disable-extensions
--disable-plugins
--disable-images
--disable-javascript
--disable-default-apps
--disable-sync
--disable-translate
--disable-logging
--disable-gpu-logging
--disable-gpu-sandbox
--disable-software-rasterizer
--disable-background-networking
--disable-background-timer-throttling
--disable-client-side-phishing-detection
--disable-component-extensions-with-background-pages
--disable-default-apps
--disable-domain-reliability
--disable-features=TranslateUI
--disable-hang-monitor
--disable-ipc-flooding-protection
--disable-popup-blocking
--disable-prompt-on-repost
--disable-renderer-backgrounding
--disable-sync
--disable-web-resources
--no-first-run
--no-default-browser-check
--no-pings
--no-zygote
--single-process
--disable-dev-shm-usage
--memory-pressure-off
--max_old_space_size=4096
--disable-background-mode
--disable-background-networking
--disable-background-timer-throttling
--disable-client-side-phishing-detection
--disable-component-extensions-with-background-pages
--disable-default-apps
--disable-domain-reliability
--disable-features=TranslateUI
--disable-hang-monitor
--disable-ipc-flooding-protection
--disable-popup-blocking
--disable-prompt-on-repost
--disable-renderer-backgrounding
--disable-sync
--disable-web-resources
--no-first-run
--no-default-browser-check
--no-pings
--no-zygote
--single-process
--disable-dev-shm-usage
--memory-pressure-off
--max_old_space_size=4096
FLAGS

# Set proper ownership
chown -R kasm-user:kasm-user /home/kasm-user/.config/google-chrome

echo "✅ Chrome optimization completed"
EOF'

# Run the optimization script
docker exec -it --user root cua bash /tmp/optimize_chrome.sh

echo "✅ Chrome optimization applied to CUA container"
echo "📝 Chrome will now run with performance optimizations:"
echo "   - Disabled unnecessary features"
echo "   - Reduced memory usage"
echo "   - Optimized for automation"
echo "   - Single process mode for stability"

