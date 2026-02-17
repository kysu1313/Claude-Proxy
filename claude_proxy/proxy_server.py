"""HTTP Proxy Server for Claude Proxy."""

import requests
import time
from flask import Flask, request, Response, jsonify, send_from_directory
from flask_cors import CORS
from typing import Optional
from .logger import ProxyLogger
from .config import Config


class ProxyServer:
    """HTTP proxy server that forwards requests and logs everything."""

    def __init__(self, target_url: str, port: int, config: Config, logger: ProxyLogger):
        self.target_url = target_url.rstrip('/')
        self.port = port
        self.config = config
        self.logger = logger

        # Create Flask app
        self.app = Flask(__name__)
        CORS(self.app)  # Enable CORS for web UI

        # Register routes
        self._register_routes()

    def _register_routes(self):
        """Register Flask routes."""

        # Proxy all requests
        @self.app.route('/', defaults={'path': ''}, methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS'])
        @self.app.route('/<path:path>', methods=['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS'])
        def proxy(path):
            return self._handle_request(path)

        # Stats endpoint
        @self.app.route('/__proxy__/stats')
        def stats():
            return jsonify(self.logger.get_stats())

        # Health check
        @self.app.route('/__proxy__/health')
        def health():
            return jsonify({"status": "ok", "target": self.target_url})

    def _handle_request(self, path: str):
        """Handle and proxy a request."""
        start_time = time.time()

        # Build target URL
        target_url = f"{self.target_url}/{path}"
        if request.query_string:
            target_url += f"?{request.query_string.decode('utf-8')}"

        # Get request details
        method = request.method
        headers = dict(request.headers)

        # Remove problematic headers
        headers.pop('Host', None)
        headers.pop('Content-Length', None)

        # Get request body
        body = None
        if request.data:
            body = request.data.decode('utf-8', errors='replace')

        # Log the request
        request_id = self.logger.log_request(method, target_url, headers, body)

        try:
            # Forward the request
            resp = requests.request(
                method=method,
                url=target_url,
                headers=headers,
                data=request.data,
                allow_redirects=False,
                timeout=30
            )

            # Calculate duration
            duration_ms = (time.time() - start_time) * 1000

            # Get response details
            response_headers = dict(resp.headers)
            response_body = None
            if resp.content:
                response_body = resp.content.decode('utf-8', errors='replace')

            # Log the response
            self.logger.log_response(
                request_id,
                resp.status_code,
                response_headers,
                response_body,
                duration_ms
            )

            # Return the response
            return Response(
                resp.content,
                status=resp.status_code,
                headers=dict(resp.headers)
            )

        except Exception as e:
            # Log the error
            self.logger.log_error(request_id, str(e))

            # Return error response
            return jsonify({
                "error": "Proxy error",
                "message": str(e),
                "target": target_url
            }), 502

    def run(self):
        """Start the proxy server."""
        print(f"\n{'='*60}")
        print(f"Claude Proxy Server Starting")
        print(f"{'='*60}")
        print(f"  Proxy URL:  http://localhost:{self.port}")
        print(f"  Target URL: {self.target_url}")
        print(f"  Log File:   {self.logger.log_file}")
        print(f"{'='*60}\n")
        print("Waiting for requests... (Ctrl+C to stop)\n")

        self.app.run(
            host='0.0.0.0',
            port=self.port,
            debug=False,
            threaded=True
        )
