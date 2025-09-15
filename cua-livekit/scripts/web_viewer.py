#!/usr/bin/env python3
"""
Simple web-based video viewer for CUA recordings
"""
import os
import json
import webbrowser
from http.server import HTTPServer, SimpleHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import threading
import time

class RecordingHandler(SimpleHTTPRequestHandler):
    def do_GET(self):
        parsed_path = urlparse(self.path)
        
        if parsed_path.path == '/api/recordings':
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
    <title>CUA Recordings Viewer</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; background: #f5f5f5; }
        .container { max-width: 1200px; margin: 0 auto; background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
        h1 { color: #333; text-align: center; }
        .recording { margin: 10px 0; padding: 15px; border: 1px solid #ddd; border-radius: 5px; background: #f9f9f9; }
        .recording h3 { margin: 0 0 10px 0; color: #2c3e50; }
        .recording-info { color: #666; font-size: 14px; margin: 5px 0; }
        video { width: 100%; max-width: 800px; margin: 10px 0; }
        .controls { margin: 10px 0; }
        button { background: #3498db; color: white; border: none; padding: 10px 20px; border-radius: 5px; cursor: pointer; margin: 5px; }
        button:hover { background: #2980b9; }
        .refresh-btn { background: #27ae60; }
        .refresh-btn:hover { background: #229954; }
        .no-recordings { text-align: center; color: #666; font-style: italic; padding: 40px; }
    </style>
</head>
<body>
    <div class="container">
        <h1>🎬 CUA Recordings Viewer</h1>
        <div class="controls">
            <button class="refresh-btn" onclick="loadRecordings()">🔄 Refresh</button>
            <button onclick="startRecording()">🎥 Start Recording</button>
        </div>
        <div id="recordings"></div>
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
        
        function loadRecordings() {
            fetch('/api/recordings')
                .then(response => response.json())
                .then(recordings => {
                    const container = document.getElementById('recordings');
                    
                    if (recordings.length === 0) {
                        container.innerHTML = '<div class="no-recordings">No recordings found. Start recording to see videos here.</div>';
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
                    document.getElementById('recordings').innerHTML = '<div class="no-recordings">Error loading recordings.</div>';
                });
        }
        
        function startRecording() {
            alert('To start recording, run: ./scripts/manage_recordings.sh record');
        }
        
        // Load recordings on page load
        loadRecordings();
        
        // Auto-refresh every 30 seconds
        setInterval(loadRecordings, 30000);
    </script>
</body>
</html>
            """
            self.wfile.write(html.encode())
            return
        
        else:
            super().do_GET()

def start_web_viewer(port=8080):
    """Start the web viewer server"""
    server = HTTPServer(('localhost', port), RecordingHandler)
    print(f"🌐 Web viewer started at http://localhost:{port}")
    print("📁 Serving recordings from ./recordings/")
    print("Press Ctrl+C to stop")
    
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n🛑 Web viewer stopped")
        server.shutdown()

if __name__ == "__main__":
    import sys
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8080
    start_web_viewer(port)
