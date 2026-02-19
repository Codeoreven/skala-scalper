"""
Optional: Local HTTP server to auto-capture Fyers auth code from redirect URL.
Use this if Fyers accepts localhost redirect URLs like http://127.0.0.1:8000/callback
"""

import http.server
import socketserver
import urllib.parse
import threading
from queue import Queue


class AuthCodeHandler(http.server.SimpleHTTPRequestHandler):
    """HTTP handler to capture auth code from redirect"""
    
    def __init__(self, *args, auth_queue=None, **kwargs):
        self.auth_queue = auth_queue
        super().__init__(*args, **kwargs)
    
    def do_GET(self):
        """Handle GET request from Fyers redirect"""
        parsed_url = urllib.parse.urlparse(self.path)
        query_params = urllib.parse.parse_qs(parsed_url.query)
        
        # Extract auth_code from query string
        auth_code = query_params.get('auth_code', [None])[0]
        
        if auth_code:
            # Send auth code to main thread via queue
            if self.auth_queue:
                self.auth_queue.put(auth_code)
            
            # Send success response
            self.send_response(200)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"""
            <html>
            <head><title>Authorization Successful</title></head>
            <body style="font-family: Arial; text-align: center; padding: 50px;">
                <h1 style="color: #28a745;">✓ Authorization Successful!</h1>
                <p>You can close this window and return to the application.</p>
                <p>The auth code has been captured automatically.</p>
            </body>
            </html>
            """)
        else:
            # No auth code - send error
            self.send_response(400)
            self.send_header('Content-type', 'text/html')
            self.end_headers()
            self.wfile.write(b"""
            <html>
            <head><title>Authorization Failed</title></head>
            <body style="font-family: Arial; text-align: center; padding: 50px;">
                <h1 style="color: #dc3545;">✗ Authorization Failed</h1>
                <p>No auth code received. Please try again.</p>
            </body>
            </html>
            """)
    
    def log_message(self, format, *args):
        """Suppress server logs"""
        pass


def start_auth_server(port=8000, timeout=300):
    """
    Start local HTTP server to capture auth code.
    
    Args:
        port: Port to listen on (default 8000)
        timeout: Seconds to wait for auth code (default 300 = 5 minutes)
    
    Returns:
        Queue object - check queue.get(timeout=timeout) for auth_code
        None if server fails to start
    """
    auth_queue = Queue()
    
    def handler_factory(*args, **kwargs):
        return AuthCodeHandler(*args, auth_queue=auth_queue, **kwargs)
    
    try:
        server = socketserver.TCPServer(("127.0.0.1", port), handler_factory)
        server.timeout = timeout
        
        # Start server in background thread
        server_thread = threading.Thread(target=server.serve_forever, daemon=True)
        server_thread.start()
        
        return auth_queue, server
    except OSError as e:
        print(f"Failed to start auth server on port {port}: {e}")
        return None, None


if __name__ == "__main__":
    # Test the server
    print("Starting auth callback server on http://127.0.0.1:8000/callback")
    auth_queue, server = start_auth_server(port=8000)
    
    if auth_queue:
        print("Waiting for auth code...")
        try:
            auth_code = auth_queue.get(timeout=60)
            print(f"Received auth code: {auth_code}")
        except:
            print("Timeout - no auth code received")
        finally:
            if server:
                server.shutdown()
