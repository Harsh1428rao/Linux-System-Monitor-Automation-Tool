# Linux System Monitor & Automation Tool

A Python-based system monitoring tool for Linux that collects CPU, memory, disk, and process metrics directly from the `/proc` filesystem and exposes them via a REST API.

## Project Structure

```
linux-monitor/
├── monitor.py        # Core metrics collector (reads /proc)
├── logger.py         # Structured JSON logging + threshold alerts
├── app.py            # Flask REST API server
├── cli.py            # One-shot CLI snapshot tool
├── daemon.sh         # Bash continuous monitoring daemon
├── setup.sh          # Automated provisioning script
├── requirements.txt
└── logs/
    ├── metrics.log   # JSON log of all snapshots
    └── alerts.log    # Threshold breach alerts
```

## Setup

```bash
bash setup.sh
```

Or manually:
```bash
pip install -r requirements.txt
mkdir -p logs
```

## Usage

### 1. One-shot CLI snapshot
```bash
python3 cli.py
```
Prints a formatted report and saves to `logs/metrics.log`.

### 2. REST API server
```bash
python3 app.py
```
Server runs on `http://localhost:5000`

#### Endpoints

| Method | Endpoint                  | Description                        |
|--------|---------------------------|------------------------------------|
| GET    | `/api/metrics`            | Full live snapshot (all metrics)   |
| GET    | `/api/metrics/cpu`        | CPU usage %                        |
| GET    | `/api/metrics/memory`     | Memory stats (MB + %)              |
| GET    | `/api/metrics/disk`       | Disk stats (GB + %)                |
| GET    | `/api/metrics/processes`  | Top 10 processes by memory         |
| GET    | `/api/logs`               | Last 50 logged snapshots           |
| GET    | `/api/alerts`             | Last 20 threshold alerts           |
| GET    | `/health`                 | Health check                       |

Example:
```bash
curl http://localhost:5000/api/metrics | python3 -m json.tool
curl http://localhost:5000/api/metrics/cpu
curl http://localhost:5000/api/alerts
```

### 3. Continuous daemon (Bash)
```bash
bash daemon.sh          # Default: polls every 30s
bash daemon.sh 10       # Poll every 10 seconds
```
Prints live metrics to stdout. Writes alerts to `logs/alerts.log` when thresholds are breached.

## Alert Thresholds

| Metric | Threshold |
|--------|-----------|
| CPU    | > 85%     |
| Memory | > 80%     |
| Disk   | > 90%     |

## Data Sources

All metrics are read directly from the Linux `/proc` filesystem — no third-party monitoring libraries used:

| Metric    | Source               |
|-----------|----------------------|
| CPU       | `/proc/stat`         |
| Memory    | `/proc/meminfo`      |
| Uptime    | `/proc/uptime`       |
| Processes | `/proc/[pid]/status` |
| Disk      | `os.statvfs()`       |

## Tech Stack
- **Python 3** — core metrics collection and API
- **Flask** — REST API layer
- **Bash** — daemon and provisioning scripts
- **Linux /proc filesystem** — raw OS-level data source
