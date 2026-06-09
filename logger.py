"""
logger.py - Structured logging and threshold alerting
Writes JSON logs to disk and triggers alerts when thresholds are breached.
"""

import json
import os
from datetime import datetime

LOG_DIR      = "logs"
LOG_FILE     = os.path.join(LOG_DIR, "metrics.log")
ALERT_FILE   = os.path.join(LOG_DIR, "alerts.log")

# Alert thresholds
THRESHOLDS = {
    "cpu_pct":    85.0,   # Alert if CPU > 85%
    "memory_pct": 80.0,   # Alert if RAM > 80%
    "disk_pct":   90.0,   # Alert if Disk > 90%
}


def ensure_log_dir():
    os.makedirs(LOG_DIR, exist_ok=True)


def write_log(snapshot: dict):
    """Appends a JSON snapshot to the metrics log file."""
    ensure_log_dir()
    with open(LOG_FILE, "a") as f:
        f.write(json.dumps(snapshot) + "\n")


def check_alerts(snapshot: dict) -> list:
    """
    Compares snapshot values against thresholds.
    Returns a list of alert dicts for any breaches.
    """
    alerts = []
    ts = snapshot["timestamp"]

    cpu_pct = snapshot["cpu"]["usage_pct"]
    if cpu_pct > THRESHOLDS["cpu_pct"]:
        alerts.append({
            "timestamp": ts,
            "type":      "CPU",
            "message":   f"HIGH CPU: {cpu_pct}% (threshold: {THRESHOLDS['cpu_pct']}%)"
        })

    mem_pct = snapshot["memory"]["usage_pct"]
    if mem_pct > THRESHOLDS["memory_pct"]:
        alerts.append({
            "timestamp": ts,
            "type":      "MEMORY",
            "message":   f"HIGH MEMORY: {mem_pct}% (threshold: {THRESHOLDS['memory_pct']}%)"
        })

    disk_pct = snapshot["disk"]["usage_pct"]
    if disk_pct > THRESHOLDS["disk_pct"]:
        alerts.append({
            "timestamp": ts,
            "type":      "DISK",
            "message":   f"HIGH DISK: {disk_pct}% (threshold: {THRESHOLDS['disk_pct']}%)"
        })

    return alerts


def write_alerts(alerts: list):
    """Appends triggered alerts to the alerts log file."""
    if not alerts:
        return
    ensure_log_dir()
    with open(ALERT_FILE, "a") as f:
        for alert in alerts:
            f.write(json.dumps(alert) + "\n")


def read_recent_logs(n=50) -> list:
    """Reads the last N log entries from the metrics log. Returns list of dicts."""
    ensure_log_dir()
    if not os.path.exists(LOG_FILE):
        return []
    with open(LOG_FILE, "r") as f:
        lines = f.readlines()
    recent = lines[-n:] if len(lines) >= n else lines
    result = []
    for line in recent:
        line = line.strip()
        if line:
            try:
                result.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return result


def read_recent_alerts(n=20) -> list:
    """Reads the last N alerts from the alerts log."""
    ensure_log_dir()
    if not os.path.exists(ALERT_FILE):
        return []
    with open(ALERT_FILE, "r") as f:
        lines = f.readlines()
    recent = lines[-n:] if len(lines) >= n else lines
    result = []
    for line in recent:
        line = line.strip()
        if line:
            try:
                result.append(json.loads(line))
            except json.JSONDecodeError:
                continue
    return result
