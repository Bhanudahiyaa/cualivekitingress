#!/usr/bin/env python3

import json
import subprocess
import sys
import time
from http.server import HTTPServer, BaseHTTPRequestHandler

class SimpleDashboard(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
<!DOCTYPE html>
<html>
<head>
    <title>CUA LiveKit Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 0; padding: 20px; background: #1a1a1a; color: #fff; }
        .container { max-width: 1200px; margin: 0 auto; }
        .header { text-align: center; margin-bottom: 30px; }
        .status { background: #2d2d2d; padding: 20px; border-radius: 8px; margin-bottom: 20px; }
        .refresh-btn { background: #007bff; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; }
        .refresh-btn:hover { background: #0056b3; }
        .status-indicator { display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin-right: 8px; }
        .status-online { background: #28a745; }
        .status-offline { background: #dc3545; }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>🎥 CUA LiveKit Dashboard</h1>
            <button class="refresh-btn" onclick="location.reload()">Refresh</button>
        </div>
        
        <div class="status">
            <h3>System Status</h3>
            <div id="statusContent">Loading...</div>
        </div>
    </div>

    <script>
        function loadStatus() {
            fetch('/api/status')
                .then(response => response.json())
                .then(data => {
                    const statusDiv = document.getElementById('statusContent');
                    let statusHtml = '';
                    
                    // System status
                    statusHtml += '<p><span class="status-indicator ' + (data.livekit_running ? 'status-online' : 'status-offline') + '"></span>LiveKit Server: ' + (data.livekit_running ? 'Running' : 'Stopped') + '</p>';
                    statusHtml += '<p><span class="status-indicator ' + (data.ingress_running ? 'status-online' : 'status-offline') + '"></span>LiveKit Ingress: ' + (data.ingress_running ? 'Running' : 'Stopped') + '</p>';
                    statusHtml += '<p><span class="status-indicator ' + (data.redis_running ? 'status-online' : 'status-offline') + '"></span>Redis: ' + (data.redis_running ? 'Running' : 'Stopped') + '</p>';
                    statusHtml += '<p><span class="status-indicator ' + (data.cua_running ? 'status-online' : 'status-offline') + '"></span>CUA Container: ' + (data.cua_running ? 'Running' : 'Stopped') + '</p>';
                    
                    // Active streams
                    if (data.active_streams && data.active_streams.length > 0) {
                        statusHtml += '<h4>Active Streams:</h4>';
                        data.active_streams.forEach(stream => {
                            statusHtml += '<p><strong>' + stream.name + '</strong> - Room: ' + stream.room + ' - Status: ' + stream.status + '</p>';
                        });
                    } else {
                        statusHtml += '<p>No active streams</p>';
                    }
                    
                    statusDiv.innerHTML = statusHtml;
                })
                .catch(error => {
                    document.getElementById('statusContent').innerHTML = '<p>Error loading status: ' + error.message + '</p>';
                });
        }
        
        // Load status every 5 seconds
        setInterval(loadStatus, 5000);
        
        // Load initial data
        loadStatus();
    </script>
</body>
</html>
            """
            self.wfile.write(html.encode())
            
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            try:
                # Check LiveKit server
                livekit_running = self.check_container_running('livekit')
                
                # Check LiveKit Ingress
                ingress_running = self.check_container_running('livekit-ingress')
                
                # Check Redis
                redis_running = self.check_container_running('redis')
                
                # Check CUA
                cua_running = self.check_container_running('cua')
                
                # Get active streams
                active_streams = self.get_active_streams()
                
                status = {
                    'livekit_running': livekit_running,
                    'ingress_running': ingress_running,
                    'redis_running': redis_running,
                    'cua_running': cua_running,
                    'active_streams': active_streams
                }
                
                self.wfile.write(json.dumps(status).encode())
                
            except Exception as e:
                error_status = {
                    'livekit_running': False,
                    'ingress_running': False,
                    'redis_running': False,
                    'cua_running': False,
                    'active_streams': [],
                    'error': str(e)
                }
                self.wfile.write(json.dumps(error_status).encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def check_container_running(self, container_name):
        try:
            result = subprocess.run(['docker', 'ps', '--filter', f'name={container_name}', '--format', '{{.Names}}'], 
                                  capture_output=True, text=True, timeout=5)
            return container_name in result.stdout
        except Exception:
            return False
    
    def get_active_streams(self):
        try:
            result = subprocess.run(['lk', 'ingress', 'list', '--dev'], 
                                  capture_output=True, text=True, timeout=10)
            streams = []
            if result.returncode == 0:
                lines = result.stdout.strip().split('\n')
                for line in lines[1:]:  # Skip header
                    if line.strip():
                        parts = line.split()
                        if len(parts) >= 4:
                            streams.append({
                                'name': parts[0],
                                'room': parts[1],
                                'stream_key': parts[2],
                                'status': parts[3]
                            })
            return streams
        except Exception:
            return []

def main():
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8085
    
    print(f"🎥 CUA LiveKit Dashboard starting at http://localhost:{port}")
    print("📊 Simple system status dashboard")
    print("Press Ctrl+C to stop")
    
    server = HTTPServer(('localhost', port), SimpleDashboard)
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped")
        server.shutdown()

if __name__ == "__main__":
    main()