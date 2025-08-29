#!/usr/bin/env python3
"""
Simple Python HTTP Server
Testing if basic Python web functionality works
"""

import http.server
import socketserver
import json
from datetime import datetime

class SimpleMusicHandler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/':
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            
            html = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>🎵 Simple Music Server</title>
                <style>
                    body { font-family: Arial, sans-serif; margin: 40px; background: #f5f5f5; }
                    .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; }
                    .header { text-align: center; color: #333; }
                    .status { background: #e8f5e8; padding: 20px; border-radius: 8px; margin: 20px 0; }
                    .test-section { margin: 20px 0; padding: 20px; border: 1px solid #ddd; border-radius: 8px; }
                </style>
            </head>
            <body>
                <div class="container">
                    <div class="header">
                        <h1>🎵 Simple Music Server</h1>
                        <p>Testing basic Python web functionality</p>
                    </div>
                    
                    <div class="status">
                        <h2>✅ Server Status</h2>
                        <p><strong>Python HTTP Server:</strong> Working</p>
                        <p><strong>Time:</strong> {}</p>
                        <p><strong>Path:</strong> {}</p>
                    </div>
                    
                    <div class="test-section">
                        <h3>🧪 Test Results</h3>
                        <p>✅ Python is working</p>
                        <p>✅ HTTP server is working</p>
                        <p>✅ Basic web functionality is working</p>
                        <p>❌ Streamlit is hanging (confirmed issue)</p>
                    </div>
                    
                    <div class="test-section">
                        <h3>🔍 Diagnosis</h3>
                        <p>The issue is NOT with Python or basic web functionality.</p>
                        <p>The issue is specifically with Streamlit.</p>
                        <p>Possible causes:</p>
                        <ul>
                            <li>Streamlit installation corrupted</li>
                            <li>System-level blocking of Streamlit processes</li>
                            <li>Port conflicts or firewall issues</li>
                            <li>Virtual environment corruption</li>
                        </ul>
                    </div>
                    
                    <div class="test-section">
                        <h3>🚀 Next Steps</h3>
                        <p>1. Reinstall Streamlit completely</p>
                        <p>2. Check system processes and ports</p>
                        <p>3. Try different virtual environment</p>
                        <p>4. Check system firewall/security settings</p>
                    </div>
                </div>
            </body>
            </html>
            """.format(datetime.now().strftime("%Y-%m-%d %H:%M:%S"), self.path)
            
            self.wfile.write(html.encode())
            
        elif self.path == '/api/status':
            self.send_response(200)
            self.send_header('Content-type', 'application/json')
            self.end_headers()
            
            status = {
                'status': 'healthy',
                'timestamp': datetime.now().isoformat(),
                'server': 'Python HTTP Server',
                'python_working': True,
                'http_working': True,
                'streamlit_issue': True
            }
            
            self.wfile.write(json.dumps(status, indent=2).encode())
            
        else:
            self.send_response(404)
            self.send_header('Content-type', 'text/plain')
            self.end_headers()
            self.wfile.write(b'Not Found')

def main():
    PORT = 8080
    
    try:
        with socketserver.TCPServer(("", PORT), SimpleMusicHandler) as httpd:
            print(f"🚀 Simple Music Server running on port {PORT}")
            print(f"🌐 Open http://localhost:{PORT} in your browser")
            print(f"📊 Status API: http://localhost:{PORT}/api/status")
            print("Press Ctrl+C to stop")
            
            httpd.serve_forever()
            
    except KeyboardInterrupt:
        print("\n🛑 Server stopped by user")
    except Exception as e:
        print(f"❌ Server error: {e}")

if __name__ == "__main__":
    main()
