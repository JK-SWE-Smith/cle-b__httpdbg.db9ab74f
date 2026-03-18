from collections.abc import Callable
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler
import json
from pathlib import Path
import re
from urllib.parse import ParseResult
from urllib.parse import parse_qs
from urllib.parse import urlparse

from httpdbg.log import logger
from httpdbg.webapp.api import RequestListPayload, RequestPayload
from httpdbg.records import HTTPRecords


@contextmanager
def silently_catch_error():
    try:
        yield
    except Exception as ex:
        logger().info(
            f"HttpbgHTTPRequestHandler - silently_catch_error - {str(ex)}",
            exc_info=True,
        )


class HttpbgHTTPRequestHandler(BaseHTTPRequestHandler):

    def __init__(self: 'HttpbgHTTPRequestHandler', records: HTTPRecords, *
        args, **kwargs):
        """Initialize the HTTP request handler with records storage."""
        self.records = records
        super().__init__(*args, **kwargs)

    @silently_catch_error()
    def do_GET(self):
        """Handle GET requests and route to appropriate handler."""
        url = urlparse(self.path)
        
        if url.path == '/' or url.path == '/requests':
            self.serve_requests(url)
        elif url.path.startswith('/request/'):
            self.serve_request(url)
        elif url.path.startswith('/request/') and url.path.endswith('/up'):
            self.serve_request_content_up(url)
        elif url.path.startswith('/request/') and url.path.endswith('/down'):
            self.serve_request_content_down(url)
        elif url.path.startswith('/static/'):
            self.serve_static(url)
        else:
            self.serve_not_found(url)

    def serve_static(self, url: ParseResult):
        """Serve static files (CSS, JS, etc.) from the static directory."""
        static_path = url.path.lstrip('/')
        
        # Determine MIME type based on file extension
        mime_types = {
            '.html': 'text/html',
            '.css': 'text/css',
            '.js': 'application/javascript',
            '.json': 'application/json',
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.gif': 'image/gif',
            '.svg': 'image/svg+xml',
            '.ico': 'image/x-icon',
        }
        
        ext = Path(static_path).suffix.lower()
        content_type = mime_types.get(ext, 'application/octet-stream')
        
        # Try to find the static file
        # Look in the package's static directory
        static_dir = Path(__file__).parent / 'static'
        file_path = static_dir / static_path.lstrip('static/')
        
        if file_path.exists() and file_path.is_file():
            self.send_response(200)
            self.send_header('Content-Type', content_type)
            self.send_header_with_cache(3600)
            self.end_headers()
            with open(file_path, 'rb') as f:
                self.wfile.write(f.read())
        else:
            self.serve_not_found(url)

    def serve_requests(self, url: ParseResult):
        """Serve the list of all recorded HTTP requests as JSON."""
        requests_list = self.records.get_requests()
        
        payload = RequestListPayload(requests_list)
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header_no_cache()
        self.end_headers()
        self.wfile.write(json.dumps(payload.to_dict()).encode())

    def serve_request(self, url: ParseResult):
        """Serve details of a specific HTTP request as JSON."""
        # Extract request ID from URL path like /request/<id>
        match = re.match(r'/request/([^/]+)', url.path)
        if not match:
            self.serve_not_found(url)
            return
        
        request_id = match.group(1)
        request_data = self.records.get_request(request_id)
        
        if request_data is None:
            self.serve_not_found(url)
            return
        
        payload = RequestPayload(request_data)
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.send_header_no_cache()
        self.end_headers()
        self.wfile.write(json.dumps(payload.to_dict()).encode())

    def serve_request_content_up(self, url: ParseResult):
        """Serve the request body (upload) content."""
        # Extract request ID from URL path like /request/<id>/up
        match = re.match(r'/request/([^/]+)/up', url.path)
        if not match:
            self.serve_not_found(url)
            return
        
        request_id = match.group(1)
        request_data = self.records.get_request(request_id)
        
        if request_data is None:
            self.serve_not_found(url)
            return
        
        content = request_data.get('content_up', b'')
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/octet-stream')
        self.send_header_no_cache()
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def serve_request_content_down(self, url: ParseResult):
        """Serve the response body (download) content."""
        # Extract request ID from URL path like /request/<id>/down
        match = re.match(r'/request/([^/]+)/down', url.path)
        if not match:
            self.serve_not_found(url)
            return
        
        request_id = match.group(1)
        request_data = self.records.get_request(request_id)
        
        if request_data is None:
            self.serve_not_found(url)
            return
        
        content = request_data.get('content_down', b'')
        
        self.send_response(200)
        self.send_header('Content-Type', 'application/octet-stream')
        self.send_header_no_cache()
        self.send_header('Content-Length', str(len(content)))
        self.end_headers()
        self.wfile.write(content)

    def serve_not_found(self, url: ParseResult):
        """Serve a 404 Not Found response."""
        self.send_response(404)
        self.send_header('Content-Type', 'text/html')
        self.send_header_no_cache()
        self.end_headers()
        self.wfile.write(b'<html><body><h1>404 Not Found</h1></body></html>')

    def log_message(self, format, *args):
        """Suppress default logging to avoid cluttering output."""
        # Optionally log to our custom logger instead
        logger().debug(f"HTTP: {format % args}")

    def send_header_no_cache(self):
        """Send HTTP headers that prevent caching."""
        self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
        self.send_header('Pragma', 'no-cache')
        self.send_header('Expires', '0')

    def send_header_with_cache(self, seconds: int):
        """Send HTTP headers that allow caching for specified seconds."""
        self.send_header('Cache-Control', f'public, max-age={seconds}')
