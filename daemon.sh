#!/bin/bash
# daemon.sh - Continuous monitoring daemon
# Polls system metrics every INTERVAL seconds, logs them, and prints alerts.
# Usage: bash daemon.sh [interval_seconds]
#        bash daemon.sh 10    (poll every 10 seconds)

INTERVAL=${1:-30}   # Default: 30 seconds
LOG_DIR="logs"
ALERT_LOG="$LOG_DIR/alerts.log"

mkdir -p "$LOG_DIR"

echo "[$(date '+%Y-%m-%d %H:%M:%S')] Daemon started. Polling every ${INTERVAL}s. Press Ctrl+C to stop."

while true; do
    TIMESTAMP=$(date '+%Y-%m-%d %H:%M:%S')

    # ── CPU ─────────────────────────────────────────────────────────────────
    # Read /proc/stat twice with 1s gap for accurate CPU %
    read_cpu() {
        awk '/^cpu / {idle=$5; total=0; for(i=2;i<=NF;i++) total+=$i; print idle, total}' /proc/stat
    }

    read -r IDLE1 TOTAL1 <<< "$(read_cpu)"
    sleep 1
    read -r IDLE2 TOTAL2 <<< "$(read_cpu)"

    DELTA_IDLE=$(( IDLE2  - IDLE1  ))
    DELTA_TOTAL=$(( TOTAL2 - TOTAL1 ))
    if [[ $DELTA_TOTAL -gt 0 ]]; then
        CPU_PCT=$(awk "BEGIN {printf \"%.1f\", (1 - $DELTA_IDLE / $DELTA_TOTAL) * 100}")
    else
        CPU_PCT="0.0"
    fi

    # ── Memory ───────────────────────────────────────────────────────────────
    MEM_TOTAL=$(awk '/^MemTotal:/ {print $2}' /proc/meminfo)
    MEM_AVAIL=$(awk '/^MemAvailable:/ {print $2}' /proc/meminfo)
    MEM_USED=$(( MEM_TOTAL - MEM_AVAIL ))
    MEM_PCT=$(awk "BEGIN {printf \"%.1f\", ($MEM_USED / $MEM_TOTAL) * 100}")

    # ── Disk ─────────────────────────────────────────────────────────────────
    DISK_INFO=$(df -h / | awk 'NR==2 {print $3, $4, $5}')
    DISK_USED=$(echo "$DISK_INFO" | awk '{print $1}')
    DISK_FREE=$(echo "$DISK_INFO" | awk '{print $2}')
    DISK_PCT=$(echo "$DISK_INFO"  | awk '{print $3}' | tr -d '%')

    # ── Uptime ───────────────────────────────────────────────────────────────
    UPTIME=$(awk '{s=$1; d=int(s/86400); h=int((s%86400)/3600); m=int((s%3600)/60); printf "%dd %dh %dm", d, h, m}' /proc/uptime)

    # ── Print status ─────────────────────────────────────────────────────────
    echo "[$TIMESTAMP] CPU: ${CPU_PCT}%  |  MEM: ${MEM_PCT}% (${MEM_USED}kB used)  |  DISK: ${DISK_PCT}% (used: ${DISK_USED}, free: ${DISK_FREE})  |  Uptime: ${UPTIME}"

    # ── Threshold alerts ─────────────────────────────────────────────────────
    ALERT=0
    if awk "BEGIN {exit !($CPU_PCT > 85)}"; then
        MSG="[$TIMESTAMP] [ALERT] HIGH CPU: ${CPU_PCT}% > 85%"
        echo "$MSG" | tee -a "$ALERT_LOG"
        ALERT=1
    fi
    if awk "BEGIN {exit !($MEM_PCT > 80)}"; then
        MSG="[$TIMESTAMP] [ALERT] HIGH MEMORY: ${MEM_PCT}% > 80%"
        echo "$MSG" | tee -a "$ALERT_LOG"
        ALERT=1
    fi
    if [[ -n "$DISK_PCT" ]] && [[ "$DISK_PCT" -gt 90 ]] 2>/dev/null; then
        MSG="[$TIMESTAMP] [ALERT] HIGH DISK: ${DISK_PCT}% > 90%"
        echo "$MSG" | tee -a "$ALERT_LOG"
        ALERT=1
    fi

    sleep $(( INTERVAL - 1 ))   # Subtract the 1s already spent on CPU sampling
done
