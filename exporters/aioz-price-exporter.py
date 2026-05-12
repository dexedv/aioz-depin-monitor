#!/usr/bin/env python3
"""
AIOZ Network Token Price Exporter
==================================
Fetches AIOZ token price from CoinGecko (USD/EUR) and exposes as Prometheus metrics.
Cached 5 minutes to respect free-tier rate limits.

Start:   py aioz-price-exporter.py
Metrics: http://localhost:9653/metrics
"""

import http.server
import socketserver
import urllib.request
import json
import sys
import time

LISTEN_PORT = 9653
LISTEN_HOST = "0.0.0.0"
CACHE_TTL = 300  # 5 minutes
API_URL = "https://api.coingecko.com/api/v3/simple/price?ids=aioz-network&vs_currencies=usd,eur&include_24hr_change=true"

_cache = {"data": None, "fetched_at": 0}


def fetch_price():
    now = time.time()
    if _cache["data"] and (now - _cache["fetched_at"]) < CACHE_TTL:
        return _cache["data"]
    try:
        req = urllib.request.Request(API_URL, headers={"User-Agent": "aioz-price-exporter/1.0"})
        with urllib.request.urlopen(req, timeout=10) as resp:
            data = json.loads(resp.read().decode("utf-8"))
        aioz = data.get("aioz-network", {})
        result = {
            "usd": float(aioz.get("usd", 0) or 0),
            "eur": float(aioz.get("eur", 0) or 0),
            "usd_24h_change": float(aioz.get("usd_24h_change", 0) or 0),
            "eur_24h_change": float(aioz.get("eur_24h_change", 0) or 0),
        }
        _cache["data"] = result
        _cache["fetched_at"] = now
        return result
    except Exception as e:
        sys.stderr.write(f"[aioz-price-exporter] fetch failed: {e}\n")
        return _cache["data"] or {"usd": 0, "eur": 0, "usd_24h_change": 0, "eur_24h_change": 0}


def render():
    p = fetch_price()
    lines = [
        "# HELP aioz_token_price_usd Current AIOZ token price in USD (CoinGecko)",
        "# TYPE aioz_token_price_usd gauge",
        f"aioz_token_price_usd {p['usd']}",
        "# HELP aioz_token_price_eur Current AIOZ token price in EUR (CoinGecko)",
        "# TYPE aioz_token_price_eur gauge",
        f"aioz_token_price_eur {p['eur']}",
        "# HELP aioz_token_price_24h_change_percent 24h price change in percent",
        "# TYPE aioz_token_price_24h_change_percent gauge",
        f'aioz_token_price_24h_change_percent{{currency="usd"}} {p["usd_24h_change"]}',
        f'aioz_token_price_24h_change_percent{{currency="eur"}} {p["eur_24h_change"]}',
        "",
    ]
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
        self.send_response(404)
        self.end_headers()


class ThreadingServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main():
    print(f"AIOZ Token Price Exporter — http://localhost:{LISTEN_PORT}/metrics")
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
