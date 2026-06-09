"""
monitor.py - Core system metrics collector
Reads CPU, memory, disk, and process data from /proc filesystem
"""

import os
import time
from datetime import datetime


def get_cpu_usage():
    """
    Reads /proc/stat twice with a 0.5s gap to calculate real CPU usage %.
    Returns a float representing CPU usage percentage.
    """
    def read_stat():
        with open("/proc/stat", "r") as f:
            line = f.readline()  # First line: cpu aggregate
        fields = line.split()
        user    = int(fields[1])
        nice    = int(fields[2])
        system  = int(fields[3])
        idle    = int(fields[4])
        iowait  = int(fields[5])
        irq     = int(fields[6])
        softirq = int(fields[7])
        total   = user + nice + system + idle + iowait + irq + softirq
        busy    = total - idle - iowait
        return busy, total

    busy1, total1 = read_stat()
    time.sleep(0.5)
    busy2, total2 = read_stat()

    delta_busy  = busy2  - busy1
    delta_total = total2 - total1

    if delta_total == 0:
        return 0.0
    return round((delta_busy / delta_total) * 100, 2)


def get_memory_info():
    """
    Reads /proc/meminfo and returns a dict with total, used, free, and usage %.
    All values in MB.
    """
    meminfo = {}
    with open("/proc/meminfo", "r") as f:
        for line in f:
            parts = line.split()
            key   = parts[0].rstrip(":")
            value = int(parts[1])  # kB
            meminfo[key] = value

    total     = meminfo.get("MemTotal", 0)
    free      = meminfo.get("MemFree", 0)
    buffers   = meminfo.get("Buffers", 0)
    cached    = meminfo.get("Cached", 0)
    available = meminfo.get("MemAvailable", 0)
    used      = total - available

    return {
        "total_mb":     round(total / 1024, 2),
        "used_mb":      round(used  / 1024, 2),
        "free_mb":      round(free  / 1024, 2),
        "available_mb": round(available / 1024, 2),
        "usage_pct":    round((used / total) * 100, 2) if total else 0.0
    }


def get_disk_info(path="/"):
    """
    Uses os.statvfs to get disk usage for the given mount path.
    Returns total, used, free in GB and usage %.
    """
    stat = os.statvfs(path)
    total = stat.f_blocks * stat.f_frsize
    free  = stat.f_bfree  * stat.f_frsize
    used  = total - free

    return {
        "mount":     path,
        "total_gb":  round(total / (1024 ** 3), 2),
        "used_gb":   round(used  / (1024 ** 3), 2),
        "free_gb":   round(free  / (1024 ** 3), 2),
        "usage_pct": round((used / total) * 100, 2) if total else 0.0
    }


def get_top_processes(n=10):
    """
    Reads /proc/[pid]/stat and /proc/[pid]/status for each process.
    Returns top N processes sorted by memory usage (RSS).
    """
    processes = []

    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue

        try:
            # Get process name from /proc/[pid]/comm
            comm_path = f"/proc/{pid}/comm"
            with open(comm_path, "r") as f:
                name = f.read().strip()

            # Get memory RSS from /proc/[pid]/status
            status_path = f"/proc/{pid}/status"
            rss_kb = 0
            with open(status_path, "r") as f:
                for line in f:
                    if line.startswith("VmRSS:"):
                        rss_kb = int(line.split()[1])
                        break

            processes.append({
                "pid":    int(pid),
                "name":   name,
                "rss_mb": round(rss_kb / 1024, 2)
            })
        except (FileNotFoundError, PermissionError, ValueError):
            continue

    # Sort by RSS descending, return top N
    processes.sort(key=lambda x: x["rss_mb"], reverse=True)
    return processes[:n]


def get_uptime():
    """
    Reads /proc/uptime and returns uptime in human-readable string.
    """
    with open("/proc/uptime", "r") as f:
        seconds = float(f.read().split()[0])

    days    = int(seconds // 86400)
    hours   = int((seconds % 86400) // 3600)
    minutes = int((seconds % 3600) // 60)
    secs    = int(seconds % 60)

    return f"{days}d {hours}h {minutes}m {secs}s"


def collect_snapshot():
    """
    Collects all metrics into a single snapshot dict with a timestamp.
    """
    return {
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "cpu":       {"usage_pct": get_cpu_usage()},
        "memory":    get_memory_info(),
        "disk":      get_disk_info("/"),
        "uptime":    get_uptime(),
        "processes": get_top_processes(10)
    }
