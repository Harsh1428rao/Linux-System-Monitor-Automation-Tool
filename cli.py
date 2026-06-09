"""
cli.py - Command-line interface for a one-shot system snapshot
Usage: python3 cli.py

Prints a formatted system report to stdout and saves it to logs/.
"""

from monitor import collect_snapshot
from logger import write_log, check_alerts, write_alerts


def print_banner():
    print("=" * 55)
    print("        Linux System Monitor - Snapshot Report")
    print("=" * 55)


def print_snapshot(snap):
    print(f"\n  Timestamp : {snap['timestamp']}")
    print(f"  Uptime    : {snap['uptime']}")

    print("\n  [ CPU ]")
    print(f"    Usage     : {snap['cpu']['usage_pct']}%")

    print("\n  [ Memory ]")
    m = snap["memory"]
    print(f"    Total     : {m['total_mb']} MB")
    print(f"    Used      : {m['used_mb']} MB  ({m['usage_pct']}%)")
    print(f"    Available : {m['available_mb']} MB")

    print("\n  [ Disk  ( / ) ]")
    d = snap["disk"]
    print(f"    Total     : {d['total_gb']} GB")
    print(f"    Used      : {d['used_gb']} GB  ({d['usage_pct']}%)")
    print(f"    Free      : {d['free_gb']} GB")

    print("\n  [ Top 10 Processes by Memory ]")
    print(f"    {'PID':<8} {'NAME':<25} {'RSS (MB)'}")
    print(f"    {'-'*8} {'-'*25} {'-'*10}")
    for p in snap["processes"]:
        print(f"    {p['pid']:<8} {p['name']:<25} {p['rss_mb']}")


def print_alerts(alerts):
    if alerts:
        print("\n  [ ⚠  ALERTS ]")
        for a in alerts:
            print(f"    [{a['type']}] {a['message']}")
    else:
        print("\n  [ ✓  All metrics within normal thresholds ]")


def main():
    print_banner()
    snap   = collect_snapshot()
    alerts = check_alerts(snap)

    write_log(snap)
    write_alerts(alerts)

    print_snapshot(snap)
    print_alerts(alerts)
    print("\n" + "=" * 55)
    print("  Log saved to logs/metrics.log")
    if alerts:
        print("  Alerts saved to logs/alerts.log")
    print("=" * 55 + "\n")


if __name__ == "__main__":
    main()
