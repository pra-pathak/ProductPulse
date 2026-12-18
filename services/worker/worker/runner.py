"""Import worker and loopback process probe."""

import argparse
from http.server import BaseHTTPRequestHandler, HTTPServer


class Health(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        # Never log arbitrary probe paths or query strings.
        pass

    def do_GET(self):
        if self.path != "/health/live":
            self.send_error(404)
            return
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"status":"ok"}')


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8001)
    with HTTPServer(("127.0.0.1", parser.parse_args().port), Health) as server:
        from threading import Thread

        from worker.job_store import consume

        Thread(target=server.serve_forever, daemon=True).start()
        consume()
