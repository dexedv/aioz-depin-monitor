# AIOZ DePIN Monitor

[🇩🇪 Deutsch](README.md) · **🇬🇧 English**

Prometheus exporter + Grafana dashboard for the [AIOZ DePIN App](https://aioz.network) on Windows. Scrapes the app's local API (port 8008/8009) and visualizes storage, delivery speed, transcoding status, plus live AIOZ-token price (USD/EUR).

> Works with **AIOZ DePIN App 4.2.0** (desktop, Windows). Other versions may expose different API paths.

## Components

```
AIOZ DePIN App
├── Worker Node (port 8008)  →  aioz-exporter.py (9654)  →┐
└── AI Node     (port 8009)                                ├──► Prometheus ──► Grafana
                                                           │
CoinGecko API  ────► aioz-price-exporter.py (9653)  ──────┘
```

| Service               | Port  | Source                                            |
| --------------------- | ----- | ------------------------------------------------- |
| AIOZ Node Exporter    | 9654  | this repo (`exporters/aioz-exporter.py`)          |
| AIOZ Price Exporter   | 9653  | this repo (`exporters/aioz-price-exporter.py`)    |

## What the dashboard shows

- 🟢 **Status banner** — worker + AI node up/down
- 📦 **Storage** — file count + bytes cached
- 🚀 **Delivery speed** — live + trend
- 🎬 **Transcoding** — Standby / Running
- 💰 **AIOZ token price** USD/EUR + 24h change
- 📈 **Time series** for storage, delivery, token price, node uptime

> Note: Earnings/rewards are **not** in the local API. Check the AIOZ app or https://aioz.network for those.

---

## Installation

### Prerequisites

- Windows 10/11, Python 3.10+
- AIOZ DePIN App installed + running
- Existing Prometheus + Grafana setup (e.g. via [storj-multi-node-monitor](https://github.com/dexedv/storj-multi-node-monitor))

### 1. Clone repo

```powershell
git clone https://github.com/<USER>/aioz-depin-monitor.git
cd aioz-depin-monitor
```

### 2. Start exporters

```powershell
.\scripts\start-aioz.bat
```

Test:
```powershell
curl http://localhost:9654/metrics    # node data
curl http://localhost:9653/metrics    # token price
```

### 3. Add Prometheus scrape jobs

Append the contents of `prometheus/scrape-snippet.yml` to the `scrape_configs:` section of your existing `prometheus.yml`.

Reload Prometheus:
```powershell
curl -X POST http://localhost:9090/-/reload
```

### 4. Import Grafana dashboard

1. Grafana → ➕ → Import → Upload JSON → `grafana/dashboard.json`
2. Pick the Prometheus datasource → Import
3. URL: http://localhost:3000/d/aioz-monitor

### 5. Auto-start (optional)

Drop `scripts\start-aioz.bat` into `shell:startup`, or add the two `py` commands to your existing autostart script.

---

## Metrics

| Metric                                  | Description                                      |
| --------------------------------------- | ------------------------------------------------ |
| `aioz_worker_up`                        | Worker node API (port 8008) reachable            |
| `aioz_ai_node_up`                       | AI node API (port 8009) reachable (401 = up)     |
| `aioz_storage_files`                    | File count in worker cache                       |
| `aioz_storage_size_bytes`               | Bytes used by the cache                          |
| `aioz_delivery_upstream_speed_bps`      | Current upload speed                             |
| `aioz_transcoding_running`              | 1 if a transcoding job is running, else 0        |
| `aioz_transcoding_status`               | Info metric with `status="..."` label            |
| `aioz_token_price_usd` / `_eur`         | Current token price (CoinGecko)                  |
| `aioz_token_price_24h_change_percent`   | 24h price change                                 |

---

## Discovered AIOZ-app endpoints

- **Port 8008 — Worker Node:** `GET /stats` returns:
  ```json
  {
    "storage": {"total_count": 3, "total_size": 306184712},
    "delivery": {"upstream_speed": 0},
    "trascoding": {"status": "Standby"}
  }
  ```
- **Port 8009 — AI Node:** Returns 401 without auth. Only liveness is visible.

If newer AIOZ versions expose more endpoints (e.g. earnings, wallet), the exporter is easy to extend.

---

## License

MIT — see `LICENSE`.

## Credits

- [AIOZ Network](https://aioz.network) — the DePIN platform
- [CoinGecko API](https://www.coingecko.com/api) — token price
- [Prometheus](https://prometheus.io) + [Grafana](https://grafana.com)
