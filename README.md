# AIOZ DePIN Monitor

**🇩🇪 Deutsch** · [🇬🇧 English](README.en.md)

Prometheus-Exporter + Grafana-Dashboard für die [AIOZ DePIN App](https://aioz.network) auf Windows. Scraped die lokale API der App (Port 8008/8009) und zeigt Storage, Delivery-Speed, Transcoding-Status sowie den AIOZ-Token-Preis (USD/EUR) live im Dashboard.

> Funktioniert mit **AIOZ DePIN App 4.2.0** (Desktop, Windows). Andere Versionen können andere API-Pfade haben.

## Komponenten

```
AIOZ DePIN App
├── Worker Node (Port 8008)  →  aioz-exporter.py (9654)  →┐
└── AI Node     (Port 8009)                                ├──► Prometheus ──► Grafana
                                                           │
CoinGecko API  ────► aioz-price-exporter.py (9653)  ──────┘
```

| Service               | Port  | Quelle                                            |
| --------------------- | ----- | ------------------------------------------------- |
| AIOZ Node Exporter    | 9654  | dieses Repo (`exporters/aioz-exporter.py`)        |
| AIOZ Price Exporter   | 9653  | dieses Repo (`exporters/aioz-price-exporter.py`)  |

## Was im Dashboard zu sehen ist

- 🟢 **Status-Banner** — Worker + AI-Node up/down
- 📦 **Storage** — Anzahl Files + Bytes gecached
- 🚀 **Delivery-Speed** live + Verlauf
- 🎬 **Transcoding** — Standby / Running
- 💰 **AIOZ-Token-Preis** in USD/EUR + 24h-Change
- 📈 **Verläufe** für Storage, Delivery, Token-Preis, Node-Uptime

> Hinweis: Earnings/Rewards sind **nicht** in der lokalen API. Die siehst du nur in der AIOZ-App oder auf https://aioz.network.

---

## Installation

### Voraussetzungen

- Windows 10/11, Python 3.10+
- AIOZ DePIN App installiert + läuft
- Bestehende Prometheus + Grafana Installation (z.B. via [storj-multi-node-monitor](https://github.com/dexedv/storj-multi-node-monitor))

### 1. Repo klonen

```powershell
git clone https://github.com/<USER>/aioz-depin-monitor.git
cd aioz-depin-monitor
```

### 2. Exporter starten

```powershell
.\scripts\start-aioz.bat
```

Test:
```powershell
curl http://localhost:9654/metrics    # Node-Daten
curl http://localhost:9653/metrics    # Token-Preis
```

### 3. Prometheus-Scrape-Jobs hinzufügen

In deine bestehende `prometheus.yml` den Inhalt aus `prometheus/scrape-snippet.yml` an die `scrape_configs:` anhängen.

Prometheus reload:
```powershell
curl -X POST http://localhost:9090/-/reload
```

### 4. Grafana-Dashboard importieren

1. Grafana → ➕ → Import → Upload JSON → `grafana/dashboard.json`
2. Prometheus-Datasource auswählen → Import
3. URL: http://localhost:3000/d/aioz-monitor

### 5. Autostart (optional)

`scripts\start-aioz.bat` in `shell:startup` reinziehen, oder die beiden `py`-Befehle in dein vorhandenes Autostart-Script einfügen.

---

## Metriken-Namespace

| Metric                                  | Beschreibung                                       |
| --------------------------------------- | -------------------------------------------------- |
| `aioz_worker_up`                        | Worker-Node API (Port 8008) erreichbar             |
| `aioz_ai_node_up`                       | AI-Node API (Port 8009) erreichbar (401 = laufend) |
| `aioz_storage_files`                    | Anzahl Files im Worker-Cache                       |
| `aioz_storage_size_bytes`               | Belegte Bytes im Cache                             |
| `aioz_delivery_upstream_speed_bps`      | Aktueller Upload-Speed                             |
| `aioz_transcoding_running`              | 1 wenn Transcoding-Job läuft, sonst 0              |
| `aioz_transcoding_status`               | Info-Metric mit `status="..."`-Label               |
| `aioz_token_price_usd` / `_eur`         | Aktueller Token-Preis (CoinGecko)                  |
| `aioz_token_price_24h_change_percent`   | 24h-Preisänderung                                  |

---

## API-Endpunkte der AIOZ-App (entdeckt)

- **Port 8008 — Worker Node:** `GET /stats` liefert:
  ```json
  {
    "storage": {"total_count": 3, "total_size": 306184712},
    "delivery": {"upstream_speed": 0},
    "trascoding": {"status": "Standby"}
  }
  ```
- **Port 8009 — AI Node:** Liefert 401 ohne Auth. Nur "läuft/läuft nicht" prüfbar.

Falls AIOZ in neueren Versionen mehr Endpunkte freigibt (z.B. Earnings, Wallet), kann der Exporter leicht erweitert werden.

---

## Lizenz

MIT — siehe `LICENSE`.

## Credits

- [AIOZ Network](https://aioz.network) — die DePIN-Plattform
- [CoinGecko API](https://www.coingecko.com/api) — Token-Preise
- [Prometheus](https://prometheus.io) + [Grafana](https://grafana.com)
