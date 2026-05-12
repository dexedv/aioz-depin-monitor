#!/usr/bin/env python3
"""
AIOZ DePIN Node Local Exporter
==============================
Scrapes the local AIOZ Worker Node API (port 8008) and exposes metrics
in Prometheus format.

Endpoint discovered: GET http://127.0.0.1:8008/stats
{
  "storage":  {"total_count": N, "total_size": bytes},
  "delivery": {"upstream_speed": Bps},
  "trascoding": {"status": "Standby" | "Running" | ...}
}

Start:   py aioz-exporter.py
Metrics: http://localhost:9654/metrics
"""

import http.server
import socketserver
import urllib.request
import json
import sys
import time

LISTEN_PORT = 9654
LISTEN_HOST = "0.0.0.0"
NODE_HOST = "127.0.0.1"
WORKER_PORT = 8008
AI_PORT = 8009
REQUEST_TIMEOUT = 5


def http_get_json(url):
    req = urllib.request.Request(url, headers={"Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT) as resp:
        return json.loads(resp.read().decode("utf-8"))


def fetch_worker_stats():
    try:
        data = http_get_json(f"http://{NODE_HOST}:{WORKER_PORT}/stats")
        return {"up": 1, "data": data}
    except Exception as e:
        return {"up": 0, "err": str(e)}


def check_ai_node():
    """AI node port responds with 401 (auth required) when running."""
    try:
        with urllib.request.urlopen(f"http://{NODE_HOST}:{AI_PORT}/", timeout=REQUEST_TIMEOUT) as r:
            return 1 if r.status < 500 else 0
    except urllib.error.HTTPError as e:
        # 401 / 403 means the server IS responding, just refusing without auth
        return 1 if 400 <= e.code < 500 else 0
    except Exception:
        return 0


def render():
    lines = [
        "# HELP aioz_worker_up Whether the AIOZ Worker Node API responds (1=up, 0=down)",
        "# TYPE aioz_worker_up gauge",
        "# HELP aioz_ai_node_up Whether the AIOZ AI Node API port responds (1=up, 0=down)",
        "# TYPE aioz_ai_node_up gauge",
        "# HELP aioz_storage_files Number of files stored by this worker node",
        "# TYPE aioz_storage_files gauge",
        "# HELP aioz_storage_size_bytes Total bytes stored by this worker node",
        "# TYPE aioz_storage_size_bytes gauge",
        "# HELP aioz_delivery_upstream_speed_bps Current upstream delivery speed in bytes/sec",
        "# TYPE aioz_delivery_upstream_speed_bps gauge",
        "# HELP aioz_transcoding_running Whether transcoding job is currently running (1=running, 0=standby)",
        "# TYPE aioz_transcoding_running gauge",
        "# HELP aioz_transcoding_status Transcoding status as label",
        "# TYPE aioz_transcoding_status gauge",
    ]

    worker = fetch_worker_stats()
    lines.append(f"aioz_worker_up {worker['up']}")
    lines.append(f"aioz_ai_node_up {check_ai_node()}")

    if worker["up"]:
        d = worker["data"]
        storage = d.get("storage") or {}
        delivery = d.get("delivery") or {}
        # Both 'transcoding' and 'trascoding' to handle the typo in the AIOZ API
        trans = d.get("transcoding") or d.get("trascoding") or {}

        lines.append(f"aioz_storage_files {int(storage.get('total_count', 0) or 0)}")
        lines.append(f"aioz_storage_size_bytes {int(storage.get('total_size', 0) or 0)}")
        lines.append(f"aioz_delivery_upstream_speed_bps {float(delivery.get('upstream_speed', 0) or 0)}")

        status = str(trans.get("status", "Unknown"))
        running = 1 if status.lower() in ("running", "active", "transcoding") else 0
        lines.append(f"aioz_transcoding_running {running}")
        lines.append(f'aioz_transcoding_status{{status="{status}"}} 1')

    lines.append("")
    return "\n".join(lines)


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass

    def do_GET(self):
        if self.path == "/metrics":
            body = render().encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; version=0.0.4; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/" or self.path == "/index.html":
            body = (
                "AIOZ DePIN Node Exporter\n"
                "========================\n\n"
                f"Worker: http://{NODE_HOST}:{WORKER_PORT}/stats\n"
                f"AI:     http://{NODE_HOST}:{AI_PORT}/ (auth required)\n\n"
                f"Endpoints:\n  /metrics\n"
            ).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.end_headers()
            self.wfile.write(body)
            return
        self.send_response(404)
        self.end_headers()


class ThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    print(f"AIOZ DePIN Node Exporter — http://localhost:{LISTEN_PORT}/metrics")
    try:
        with ThreadingServer((LISTEN_HOST, LISTEN_PORT), Handler) as httpd:
            httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    except OSError as e:
        print(f"Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
