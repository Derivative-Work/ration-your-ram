#!/usr/bin/env python3
"""Log APC UPS power statistics to CSV, once per interval.

The UPS is plugged into the VM's host, not the VM, so this talks to a UPS
daemon over the network instead of USB:

  apcupsd  NIS protocol, default port 3551   (--proto apcupsd, the default)
  NUT      upsd protocol, default port 3493  (--proto nut, --ups NAME)

Pure stdlib; no apcaccess/upsc needed on the machine running it.

Columns (blank when the UPS doesn't report a field):
  timestamp         ISO 8601 local time with offset, taken when the reply arrives
  status            e.g. ONLINE, ONBATT, ONLINE OVERLOAD (apcupsd) / OL, OB, OL OVER (NUT)
  load_pct          output load, % of nominal real power
  power_w           real power in watts: reported directly by NUT if available,
                    else load_pct/100 * nominal_power_w (the same figure APC's display shows)
  nominal_power_w   UPS rated real power (NOMPOWER / ups.realpower.nominal)
  line_v            input voltage
  output_v          output voltage
  battery_pct       battery charge
  runtime_min       estimated runtime left on battery, minutes
  alarm             NUT ups.alarm text, if any
  error             why this sample is empty (daemon unreachable etc.); logging continues

Usage:
  scripts/ups_log.py --host 192.168.122.1 -o logs/ups/$(date +%F_%H%M%S).csv
  scripts/ups_log.py --host 192.168.122.1 --once      # print one reading and exit
Stop with Ctrl-C or SIGTERM; the file is flushed every row.
"""
import argparse
import csv
import datetime as dt
import signal
import socket
import sys
import time

FIELDS = ["timestamp", "status", "load_pct", "power_w", "nominal_power_w",
          "line_v", "output_v", "battery_pct", "runtime_min", "alarm", "error"]


def _num(s):
    """'23.0 Percent' -> 23.0; None/'' -> None."""
    if not s:
        return None
    try:
        return float(s.split()[0])
    except (ValueError, IndexError):
        return None


# ---- apcupsd NIS -----------------------------------------------------------

def _recv_exact(sock, n):
    buf = b""
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise ConnectionError("apcupsd closed the connection")
        buf += chunk
    return buf


def read_apcupsd(host, port, timeout):
    with socket.create_connection((host, port), timeout=timeout) as s:
        s.sendall(len(b"status").to_bytes(2, "big") + b"status")
        raw = {}
        while True:
            n = int.from_bytes(_recv_exact(s, 2), "big")
            if n == 0:
                break
            line = _recv_exact(s, n).decode("ascii", "replace")
            if ":" in line:
                k, v = line.split(":", 1)
                raw[k.strip()] = v.strip()
    load = _num(raw.get("LOADPCT"))
    nom = _num(raw.get("NOMPOWER"))
    return {
        "status": raw.get("STATUS", ""),
        "load_pct": load,
        "power_w": round(load / 100 * nom, 1) if load is not None and nom else None,
        "nominal_power_w": nom,
        "line_v": _num(raw.get("LINEV")),
        "output_v": _num(raw.get("OUTPUTV")),
        "battery_pct": _num(raw.get("BCHARGE")),
        "runtime_min": _num(raw.get("TIMELEFT")),
        "alarm": "",
    }


# ---- NUT upsd --------------------------------------------------------------

def read_nut(host, port, ups, timeout):
    with socket.create_connection((host, port), timeout=timeout) as s:
        f = s.makefile("rw", encoding="ascii", newline="\n")
        f.write(f"LIST VAR {ups}\n")
        f.flush()
        raw = {}
        for line in f:
            line = line.rstrip("\n")
            if line.startswith("ERR"):
                raise RuntimeError(f"upsd: {line}")
            if line.startswith("END LIST"):
                break
            if line.startswith("VAR "):
                _, _, rest = line.split(" ", 2)
                k, v = rest.split(" ", 1)
                raw[k] = v.strip('"')
        f.write("LOGOUT\n")
        f.flush()
    load = _num(raw.get("ups.load"))
    nom = _num(raw.get("ups.realpower.nominal"))
    real = _num(raw.get("ups.realpower"))
    if real is None and load is not None and nom:
        real = round(load / 100 * nom, 1)
    return {
        "status": raw.get("ups.status", ""),
        "load_pct": load,
        "power_w": real,
        "nominal_power_w": nom,
        "line_v": _num(raw.get("input.voltage")),
        "output_v": _num(raw.get("output.voltage")),
        "battery_pct": _num(raw.get("battery.charge")),
        "runtime_min": round(_num(raw["battery.runtime"]) / 60, 1) if raw.get("battery.runtime") else None,
        "alarm": raw.get("ups.alarm", ""),
    }


# ---- main ------------------------------------------------------------------

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--host", default="192.168.122.1", help="host running the UPS daemon (default: VM host on libvirt default net)")
    ap.add_argument("--proto", choices=["apcupsd", "nut"], default="apcupsd")
    ap.add_argument("--port", type=int, help="default 3551 for apcupsd, 3493 for nut")
    ap.add_argument("--ups", default="ups", help="NUT UPS name (nut only)")
    ap.add_argument("-i", "--interval", type=float, default=1.0, help="seconds between samples (default 1)")
    ap.add_argument("-o", "--output", help="CSV path (default: stdout)")
    ap.add_argument("--once", action="store_true", help="print one reading and exit (non-zero if it failed)")
    ap.add_argument("--timeout", type=float, default=5.0,
                    help="seconds to wait for the daemon per reading (default 5; it was tied to --interval, 0.9 s at "
                         "the default 1 s, and apcupsd on the host sometimes takes 1-2 s, production log 41)")
    args = ap.parse_args()
    port = args.port or (3551 if args.proto == "apcupsd" else 3493)
    timeout = args.timeout

    def sample():
        row = {k: "" for k in FIELDS}
        try:
            if args.proto == "apcupsd":
                vals = read_apcupsd(args.host, port, timeout)
            else:
                vals = read_nut(args.host, port, args.ups, timeout)
            row.update({k: ("" if v is None else v) for k, v in vals.items()})
        except Exception as e:  # keep logging through daemon hiccups
            row["error"] = f"{type(e).__name__}: {e}"
        row["timestamp"] = dt.datetime.now().astimezone().isoformat(timespec="milliseconds")
        return row

    if args.once:
        row = sample()
        for k in FIELDS:
            print(f"{k:16} {row[k]}")
        sys.exit(1 if row["error"] else 0)

    out = open(args.output, "a", newline="") if args.output else sys.stdout
    w = csv.DictWriter(out, fieldnames=FIELDS)
    if not args.output or out.tell() == 0:
        w.writeheader()
    signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
    next_t = time.monotonic()
    try:
        while True:
            w.writerow(sample())
            out.flush()
            next_t += args.interval
            time.sleep(max(0.0, next_t - time.monotonic()))
    except KeyboardInterrupt:
        pass
    finally:
        if out is not sys.stdout:
            out.close()


if __name__ == "__main__":
    main()
