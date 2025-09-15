#!/usr/bin/env python3
"""
Simple Live Stream Viewer - Shows active streams without LiveKit CLI dependency
"""
import json
import subprocess
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler

class SimpleViewerHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
<!DOCTYPE html>
<html>
<head>
    <title>CUA Live Stream Viewer</title>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { 
            font-family: Arial, sans-serif; 
            margin: 0; 
            padding: 20px; 
            background: #1a1a1a; 
            color: white; 
        }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { text-align: center; margin-bottom: 30px; }
        .status { 
            background: #2a2a2a; 
            padding: 20px; 
            border-radius: 10px; 
            margin-bottom: 20px; 
        }
        .stream-info { 
            background: #333; 
            padding: 15px; 
            border-radius: 8px; 
            margin: 10px 0; 
        }
        .video-container { 
            background: #000; 
            border-radius: 10px; 
            padding: 20px; 
            text-align: center; 
            margin: 20px 0; 
        }
        .refresh-btn { 
            background: #007bff; 
            color: white; 
            border: none; 
            padding: 10px 20px; 
            border-radius: 5px; 
            cursor: pointer; 
            margin: 10px; 
        }
        .refresh-btn:hover { background: #0056b3; }
        .status-indicator { 
            display: inline-block; 
            width: 12px; 
            height: 12px; 
            border-radius: 50%; 
            margin-right: 8px; 
        }
        .status-active { background: #28a745; }
        .status-inactive { background: #dc3545; }
        .auto-refresh { 
            background: #28a745; 
            color: white; 
            border: none; 
            padding: 8px 16px; 
            border-radius: 5px; 
            cursor: pointer; 
        }
        .instructions {
            background: #444;
            padding: 20px;
            border-radius: 10px;
            margin: 20px 0;
        }
    </style>
    <script>
        let autoRefresh = true;
        let refreshInterval;
        
        function toggleAutoRefresh() {
            autoRefresh = !autoRefresh;
            const btn = document.getElementById('autoRefreshBtn');
            if (autoRefresh) {
                btn.textContent = 'Auto Refresh: ON';
                btn.style.background = '#28a745';
                startAutoRefresh();
            } else {
                btn.textContent = 'Auto Refresh: OFF';
                btn.style.background = '#dc3545';
                clearInterval(refreshInterval);
            }
        }
        
        function startAutoRefresh() {
            if (refreshInterval) clearInterval(refreshInterval);
            refreshInterval = setInterval(loadData, 3000);
        }
        
        function loadData() {
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    updateStatus(data);
                })
                .catch(error => {
                    console.error('Error:', error);
                });
        }
        
        function updateStatus(data) {
            const statusDiv = document.getElementById('status');
            const streamsDiv = document.getElementById('streams');
            
            // Update status
            statusDiv.innerHTML = `
                <h3>System Status</h3>
                <p><span class="status-indicator ${data.livekit_running ? 'status-active' : 'status-inactive'}"></span>LiveKit Server: ${data.livekit_running ? 'Running' : 'Stopped'}</p>
                <p><span class="status-indicator ${data.ingress_running ? 'status-active' : 'status-inactive'}"></span>LiveKit Ingress: ${data.ingress_running ? 'Running' : 'Stopped'}</p>
                <p><span class="status-indicator ${data.redis_running ? 'status-active' : 'status-inactive'}"></span>Redis: ${data.redis_running ? 'Running' : 'Stopped'}</p>
                <p><span class="status-indicator ${data.cua_running ? 'status-active' : 'status-inactive'}"></span>CUA Container: ${data.cua_running ? 'Running' : 'Stopped'}</p>
            `;
            
            // Update streams
            if (data.active_streams && data.active_streams.length > 0) {
                streamsDiv.innerHTML = '<h3>Active Streams</h3>';
                data.active_streams.forEach(stream => {
                    streamsDiv.innerHTML += `
                        <div class="stream-info">
                            <h4>${stream.name}</h4>
                            <p>Room: ${stream.room}</p>
                            <p>Stream Key: ${stream.stream_key}</p>
                            <p>Status: <span class="status-indicator ${stream.status === 'ENDPOINT_PUBLISHING' ? 'status-active' : 'status-inactive'}"></span>${stream.status}</p>
                        </div>
                    `;
                });
            } else {
                streamsDiv.innerHTML = '<h3>No Active Streams</h3><p>Start a stream to see live video here.</p>';
            }
        }
        
        // Start auto-refresh on page load
        window.onload = function() {
            loadData();
            startAutoRefresh();
        };
    </script>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎥 CUA Live Stream Viewer</h1>
            <button class="refresh-btn" onclick="loadData()">Refresh Now</button>
            <button id="autoRefreshBtn" class="auto-refresh" onclick="toggleAutoRefresh()">Auto Refresh: ON</button>
        </div>
        
        <div id="status" class="status">
            <h3>System Status</h3>
            <p>Loading...</p>
        </div>
        
        <div id="streams" class="status">
            <h3>Active Streams</h3>
            <p>Loading...</p>
        </div>
        
        <div class="instructions">
            <h3>How to Start Streaming</h3>
            <p>1. Make sure all containers are running</p>
            <p>2. Run: <code>./scripts/start_live_stream.sh</code></p>
            <p>3. The stream will automatically appear in this dashboard</p>
            <p>4. Press 'q' in the terminal to stop streaming</p>
        </div>
    </div>
</body>
</html>
            """
            self.wfile.write(html.encode())
            return
            
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            try:
                # Check container status
                containers = subprocess.run(['docker', 'ps', '--format', '{{.Names}}'], 
                                          capture_output=True, text=True).stdout.strip().split('\n')
                
                status = {
                    'livekit_running': 'livekit' in containers,
                    'ingress_running': 'livekit-ingress' in containers,
                    'redis_running': 'redis' in containers,
                    'cua_running': 'cua' in containers,
                    'active_streams': []
                }
                
                # Get active streams by checking FFmpeg processes
                try:
                    ffmpeg_processes = subprocess.run(['docker', 'exec', 'cua', 'pgrep', '-f', 'x11grab'], 
                                                    capture_output=True, text=True).stdout.strip()
                    if ffmpeg_processes:
                        status['active_streams'] = [{
                            'name': 'CUA Desktop Stream',
                            'room': 'Active Room',
                            'stream_key': 'Active',
                            'status': 'ENDPOINT_PUBLISHING'
                        }]
                except Exception:
                    pass
                
                self.wfile.write(json.dumps(status).encode())
            except Exception as e:
                self.wfile.write(json.dumps({'error': str(e)}).encode())
            return
            
        else:
            self.send_response(404)
            self.end_headers()

def start_viewer(port=8082):
    print(f"🌐 Simple Live Stream Viewer starting at http://localhost:{port}")
    print("📊 Auto-refreshing stream viewer")
    print("Press Ctrl+C to stop")
    
    server = HTTPServer(('localhost', port), SimpleViewerHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Viewer stopped")
        server.shutdown()

if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8082
    start_viewer(port)
