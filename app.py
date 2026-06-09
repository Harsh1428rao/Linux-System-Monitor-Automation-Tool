"""
app.py - Flask REST API server
Exposes system metrics as JSON endpoints for third-party integration.

Endpoints:
  GET /api/metrics          - Live snapshot of all system metrics
  GET /api/metrics/cpu      - CPU usage only
  GET /api/metrics/memory   - Memory stats only
  GET /api/metrics/disk     - Disk stats only
  GET /api/metrics/processes - Top 10 processes by memory
  GET /api/logs             - Last 50 logged snapshots
  GET /api/alerts           - Last 20 alerts
  GET /health               - Health check
"""

from flask import Flask, jsonify
from monitor import collect_snapshot, get_cpu_usage, get_memory_info, get_disk_info, get_top_processes
from logger import write_log, check_alerts, write_alerts, read_recent_logs, read_recent_alerts

app = Flask(__name__)


def snapshot_and_log():
    """Helper: collect snapshot, log it, check alerts, return snapshot."""
    snap = collect_snapshot()
    write_log(snap)
    alerts = check_alerts(snap)
    write_alerts(alerts)
    return snap


# ── Live metric endpoints ─────────────────────────────────────────────────────

@app.route("/api/metrics", methods=["GET"])
def metrics_all():
    """Returns a full live snapshot of all system metrics."""
    snap = snapshot_and_log()
    return jsonify({"status": "ok", "data": snap}), 200


@app.route("/api/metrics/cpu", methods=["GET"])
def metrics_cpu():
    """Returns current CPU usage percentage."""
    usage = get_cpu_usage()
    return jsonify({"status": "ok", "data": {"cpu_usage_pct": usage}}), 200


@app.route("/api/metrics/memory", methods=["GET"])
def metrics_memory():
    """Returns memory stats: total, used, free, available (MB) and usage %."""
    mem = get_memory_info()
    return jsonify({"status": "ok", "data": mem}), 200


@app.route("/api/metrics/disk", methods=["GET"])
def metrics_disk():
    """Returns disk stats for / mount: total, used, free (GB) and usage %."""
    disk = get_disk_info("/")
    return jsonify({"status": "ok", "data": disk}), 200


@app.route("/api/metrics/processes", methods=["GET"])
def metrics_processes():
    """Returns top 10 processes sorted by memory (RSS) in MB."""
    procs = get_top_processes(10)
    return jsonify({"status": "ok", "data": procs}), 200


# ── Log and alert endpoints ───────────────────────────────────────────────────

@app.route("/api/logs", methods=["GET"])
def get_logs():
    """Returns last 50 logged metric snapshots from disk."""
    logs = read_recent_logs(50)
    return jsonify({"status": "ok", "count": len(logs), "data": logs}), 200


@app.route("/api/alerts", methods=["GET"])
def get_alerts():
    """Returns last 20 triggered threshold alerts from disk."""
    alerts = read_recent_alerts(20)
    return jsonify({"status": "ok", "count": len(alerts), "data": alerts}), 200


# ── Health check ──────────────────────────────────────────────────────────────

@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "linux-system-monitor"}), 200


# ── Error handlers ────────────────────────────────────────────────────────────

@app.errorhandler(404)
def not_found(e):
    return jsonify({"status": "error", "message": "Endpoint not found"}), 404


@app.errorhandler(500)
def server_error(e):
    return jsonify({"status": "error", "message": "Internal server error"}), 500


if __name__ == "__main__":
    print("Starting Linux System Monitor API on http://localhost:5000")
    app.run(host="0.0.0.0", port=5000, debug=False)
