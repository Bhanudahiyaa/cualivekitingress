#!/usr/bin/env python3
"""
LiveKit Dashboard - Web interface for viewing streams and recordings
"""
import os
import json
import asyncio
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time
import subprocess

class LiveKitDashboardHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/rooms':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            try:
                # Get rooms from LiveKit
                result = subprocess.run(['lk', 'room', 'list', '--url', 'http://192.168.1.7:7880', '--dev'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    rooms_data = json.loads(result.stdout)
                    self.wfile.write(json.dumps(rooms_data).encode())
                else:
                    self.wfile.write(json.dumps({"error": "Failed to get rooms"}).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
            return
        
        elif parsed_path.path == '/api/ingress':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            try:
                # Get ingress list
                result = subprocess.run(['lk', 'ingress', 'list', '--url', 'http://192.168.1.7:7880', '--dev'], 
                                      capture_output=True, text=True, timeout=10)
                if result.returncode == 0:
                    ingress_data = json.loads(result.stdout)
                    self.wfile.write(json.dumps(ingress_data).encode())
                else:
                    self.wfile.write(json.dumps({"error": "Failed to get ingress"}).encode())
            except Exception as e:
                self.wfile.write(json.dumps({"error": str(e)}).encode())
            return
        
        elif parsed_path.path == '/api/recordings':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.end_headers()
            
            recordings = []
            recordings_dir = './recordings'
            if os.path.exists(recordings_dir):
                for file in os.listdir(recordings_dir):
                    if file.endswith('.mp4'):
                        file_path = os.path.join(recordings_dir, file)
                        stat = os.stat(file_path)
                        recordings.append({
                            'name': file,
                            'path': file_path,
                            'size': stat.st_size,
                            'modified': stat.st_mtime
                        })
            
            self.wfile.write(json.dumps(recordings).encode())
            return
        
        elif parsed_path.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
<!DOCTYPE html>
<html>
<head>
    <title>LiveKit CUA Dashboard</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #1a1a1a; color: #fff; }
        .container { max-width: 1400px; margin: 0 auto; }
        h1 { color: #4CAF50; text-align: center; margin-bottom: 30px; }
        .section { background: #2d2d2d; padding: 20px; margin: 20px 0; border-radius: 8px; }
        .section h2 { color: #4CAF50; margin-top: 0; }
        .status { display: inline-block; padding: 4px 8px; border-radius: 4px; font-size: 12px; font-weight: bold; }
        .status.active { background: #4CAF50; color: white; }
        .status.inactive { background: #f44336; color: white; }
        .stream-info { background: #3d3d3d; padding: 15px; margin: 10px 0; border-radius: 5px; }
        .video-container { margin: 20px 0; }
        video { width: 100%; max-width: 800px; border-radius: 8px; }
        .controls { margin: 10px 0; }
        button { background: #4CAF50; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; margin: 5px; }
        button:hover { background: #45a049; }
        .refresh-btn { background: #2196F3; }
        .refresh-btn:hover { background: #1976D2; }
        .recording { margin: 10px 0; padding: 15px; border: 1px solid #555; border-radius: 5px; background: #3d3d3d; }
        .recording h3 { margin: 0 0 10px 0; color: #4CAF50; }
        .recording-info { color: #ccc; font-size: 14px; margin: 5px 0; }
        .no-data { text-align: center; color: #888; font-style: italic; padding: 40px; }
        .grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
        @media (max-width: 768px) { .grid { grid-template-columns: 1fr; } }
    </style>
</head>
<body>
    <div class="container">
        <h1> LiveKit CUA Dashboard</h1>
        
        <div class="grid">
            <div class="section">
                <h2> Live Streams</h2>
                <div class="controls">
                    <button class="refresh-btn" onclick="loadIngress()"> Refresh</button>
                    <button onclick="startStream()"> Start Stream</button>
                </div>
                <div id="ingress-list"></div>
            </div>
            
            <div class="section">
                <h2> LiveKit Rooms</h2>
                <div class="controls">
                    <button class="refresh-btn" onclick="loadRooms()"> Refresh</button>
                </div>
                <div id="rooms-list"></div>
            </div>
        </div>
        
        <div class="section">
            <h2> Recordings</h2>
            <div class="controls">
                <button class="refresh-btn" onclick="loadRecordings()"> Refresh</button>
                <button onclick="startRecording()"> Record New</button>
            </div>
            <div id="recordings-list"></div>
        </div>
        
        <div class="section">
            <h2> Live Viewer</h2>
            <div class="video-container">
                <video id="liveVideo" controls style="display: none;">
                    <source src="" type="video/mp4">
                    Your browser does not support the video tag.
                </video>
                <div id="viewer-status" class="no-data">No live stream available</div>
            </div>
        </div>
    </div>

    <script>
        function formatFileSize(bytes) {
            if (bytes === 0) return '0 Bytes';
            const k = 1024;
            const sizes = ['Bytes', 'KB', 'MB', 'GB'];
            const i = Math.floor(Math.log(bytes) / Math.log(k));
            return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
        }
        
        function formatDate(timestamp) {
            return new Date(timestamp * 1000).toLocaleString();
        }
        
        function loadIngress() {
            fetch('/api/ingress')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('ingress-list');
                    if (data.items && data.items.length > 0) {
                        container.innerHTML = data.items.map(ingress => `
                            <div class="stream-info">
                                <h3>${ingress.name} <span class="status ${ingress.state.status === 'ENDPOINT_PUBLISHING' ? 'active' : 'inactive'}">${ingress.state.status || 'INACTIVE'}</span></h3>
                                <div class="recording-info">
                                    <strong>Stream Key:</strong> ${ingress.streamKey}<br>
                                    <strong>URL:</strong> ${ingress.url}<br>
                                    <strong>Room:</strong> ${ingress.roomName}<br>
                                    ${ingress.state.video ? `<strong>Video:</strong> ${ingress.state.video.width}x${ingress.state.video.height} @ ${ingress.state.video.framerate} FPS` : ''}
                                </div>
                            </div>
                        `).join('');
                    } else {
                        container.innerHTML = '<div class="no-data">No active streams</div>';
                    }
                })
                .catch(error => {
                    console.error('Error loading ingress:', error);
                    document.getElementById('ingress-list').innerHTML = '<div class="no-data">Error loading streams</div>';
                });
        }
        
        function loadRooms() {
            fetch('/api/rooms')
                .then(response => response.json())
                .then(data => {
                    const container = document.getElementById('rooms-list');
                    if (data.rooms && data.rooms.length > 0) {
                        container.innerHTML = data.rooms.map(room => `
                            <div class="stream-info">
                                <h3>${room.name} <span class="status ${room.num_participants > 0 ? 'active' : 'inactive'}">${room.num_participants} participants</span></h3>
                                <div class="recording-info">
                                    <strong>Publishers:</strong> ${room.num_publishers}<br>
                                    <strong>Room ID:</strong> ${room.sid}
                                </div>
                            </div>
                        `).join('');
                    } else {
                        container.innerHTML = '<div class="no-data">No active rooms</div>';
                    }
                })
                .catch(error => {
                    console.error('Error loading rooms:', error);
                    document.getElementById('rooms-list').innerHTML = '<div class="no-data">Error loading rooms</div>';
                });
        }
        
        function loadRecordings() {
            fetch('/api/recordings')
                .then(response => response.json())
                .then(recordings => {
                    const container = document.getElementById('recordings-list');
                    if (recordings.length === 0) {
                        container.innerHTML = '<div class="no-data">No recordings found</div>';
                        return;
                    }
                    
                    container.innerHTML = recordings.map(recording => `
                        <div class="recording">
                            <h3>${recording.name}</h3>
                            <div class="recording-info">
                                <strong>Size:</strong> ${formatFileSize(recording.size)}<br>
                                <strong>Modified:</strong> ${formatDate(recording.modified)}
                            </div>
                            <video controls>
                                <source src="${recording.path}" type="video/mp4">
                                Your browser does not support the video tag.
                            </video>
                        </div>
                    `).join('');
                })
                .catch(error => {
                    console.error('Error loading recordings:', error);
                    document.getElementById('recordings-list').innerHTML = '<div class="no-data">Error loading recordings</div>';
                });
        }
        
        function startStream() {
            alert('To start streaming, run: ./scripts/record_rtmp.sh <STREAM_KEY>');
        }
        
        function startRecording() {
            alert('To start recording, run: ./scripts/manage_recordings.sh record');
        }
        
        // Load data on page load
        loadIngress();
        loadRooms();
        loadRecordings();
        
        // Auto-refresh every 30 seconds
        setInterval(() => {
            loadIngress();
            loadRooms();
        }, 30000);
    </script>
</body>
</html>
            """
            self.wfile.write(html.encode())
            return
        
        else:
            super().do_GET()

def start_dashboard(port=8080):
    """Start the LiveKit dashboard server"""
    server = HTTPServer(('localhost', port), LiveKitDashboardHandler)
    print(f"🌐 LiveKit Dashboard started at http://localhost:{port}")
    print("📊 Viewing LiveKit streams, rooms, and recordings")
    print("Press Ctrl+C to stop")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Dashboard stopped")
        server.shutdown()

if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    start_dashboard(port)
