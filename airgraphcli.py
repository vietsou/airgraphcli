#!/usr/bin/env python3
"""airgraphCLI - a terminal replacement for airgraph-ng (text output, no PNG).

Reads an airodump-ng CSV and prints:
  - CAPR : Client-AP Relationship  (which clients are associated to which AP)
  - CPG  : Client Probe Graph      (which SSIDs each client probes for)

Examples:
    airgraphCLI capture-01.csv            # both views
    airgraphCLI capture-01.csv --capr     # CAPR only
    airgraphCLI capture-01.csv --cpg      # CPG only
    airgraphCLI capture-01.csv --no-color # no colors
"""
import argparse
import re
import sys

NOT_ASSOC = "(not associated)"

# C0/C1 control chars + DEL: a rogue SSID can embed ANSI escapes (ESC = 0x1b)
# to tamper with the terminal. Neutralize them before printing.
_CTRL = re.compile(r"[\x00-\x1f\x7f-\x9f]")


def san(s):
    """Strip control characters from an untrusted string (e.g. an SSID)."""
    return _CTRL.sub("\ufffd", s)


class C:
    """ANSI color helpers (toggleable)."""
    enabled = True

    @classmethod
    def _w(cls, code, s):
        return f"\033[{code}m{s}\033[0m" if cls.enabled else s

    @classmethod
    def bold(cls, s):   return cls._w("1", s)
    @classmethod
    def title(cls, s):  return cls._w("1;38;5;141", s)  # bold light purple
    @classmethod
    def ap(cls, s):     return cls._w("1;36", s)   # bold cyan
    @classmethod
    def client(cls, s): return cls._w("32", s)     # green
    @classmethod
    def probe(cls, s):  return cls._w("33", s)     # yellow
    @classmethod
    def dim(cls, s):    return cls._w("2", s)       # dim


def parse_csv(path):
    """Return (aps, stations).

    aps      : dict BSSID -> {essid, channel, privacy}
    stations : list of dicts {mac, bssid, power, probes:[...]}
    """
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as f:
            lines = f.read().splitlines()
    except OSError as e:
        sys.exit(f"Error reading {path}: {e}")

    aps, stations = {}, []
    section = None  # None -> "ap" -> "station"
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if line.startswith("BSSID, First time seen"):
            section = "ap"
            continue
        if line.startswith("Station MAC, First time seen"):
            section = "station"
            continue

        parts = [p.strip() for p in line.split(",")]
        if section == "ap":
            # Columns: BSSID(0)..ID-length(12), ESSID(13), Key(last).
            # An ESSID may contain commas, so do not truncate it: rebuild
            # everything between index 13 and the trailing Key field.
            if len(parts) < 15:
                continue
            bssid = parts[0]
            essid = ",".join(parts[13:-1]).strip()
            aps[bssid] = {
                "essid": san(essid) if essid else "<hidden>",
                "channel": parts[3],
                "privacy": parts[5] or "?",
            }
        elif section == "station":
            # 6 fixed fields, then the probed SSIDs.
            # NOTE: airodump separates probes with commas AND an SSID may
            # itself contain a comma -> this ambiguity is unsolvable here
            # (airodump CSV format limitation, not a parser bug).
            if len(parts) < 6:
                continue
            probes = [san(p) for p in parts[6:] if p]
            stations.append({
                "mac": san(parts[0]),
                "power": san(parts[3]),
                "bssid": san(parts[5]),
                "probes": probes,
            })
    return aps, stations


def print_capr(aps, stations):
    print(C.title("=== CAPR - Client-AP Relationship ==="))
    # clients grouped by associated BSSID
    assoc = {}
    for st in stations:
        if st["bssid"] and st["bssid"] != NOT_ASSOC:
            assoc.setdefault(st["bssid"], []).append(st)

    if not assoc:
        print(C.dim("  No associated client."))
    for bssid, clients in assoc.items():
        ap = aps.get(bssid)
        if ap:
            head = f"{bssid}  {C.ap(ap['essid'])}  [{C.dim('ch ' + ap['channel'] + ' / ' + ap['privacy'])}]"
        else:
            head = f"{bssid}  {C.dim('(AP not seen in capture)')}"
        print(f"\n{C.ap('AP')} {head}")
        for i, cl in enumerate(clients):
            branch = "└─" if i == len(clients) - 1 else "├─"
            print(f"  {branch} {C.client(cl['mac'])}  {C.dim(cl['power'] + ' dBm')}")

    # APs seen but with no associated client
    lonely = [b for b in aps if b not in assoc]
    if lonely:
        print(f"\n{C.dim('APs with no associated client:')}")
        for b in lonely:
            print(f"  {C.dim('·')} {b}  {C.dim(aps[b]['essid'])}")


def print_cpg(aps, stations):
    print(C.title("\n=== CPG - Client Probe Graph ==="))
    essids = {a["essid"] for a in aps.values()}
    any_probe = False
    for st in stations:
        if not st["probes"]:
            continue
        any_probe = True
        print(f"\n{C.client('CLIENT')} {C.client(st['mac'])}  {C.dim(st['power'] + ' dBm')}")
        for i, pr in enumerate(st["probes"]):
            branch = "└─" if i == len(st["probes"]) - 1 else "├─"
            # flag probes that match an AP seen in the capture
            seen = C.dim(" (AP present)") if pr in essids else ""
            print(f"  {branch} {C.probe(pr)}{seen}")
    if not any_probe:
        print(C.dim("  No probe captured."))


def main():
    ap = argparse.ArgumentParser(
        prog="airgraphCLI",
        description="Terminal replacement for airgraph-ng (CAPR / CPG) from an airodump-ng CSV.",
        epilog="Example: airgraphCLI capture-01.csv --cpg",
    )
    ap.add_argument("csv", help="airodump-ng CSV file")
    ap.add_argument("--capr", action="store_true", help="show CAPR only (client-AP relationship)")
    ap.add_argument("--cpg", action="store_true", help="show CPG only (client probe graph)")
    ap.add_argument("--no-color", action="store_true", help="disable colored output")
    ap.add_argument("-V", "--version", action="version", version="airgraphCLI 1.0.0")
    args = ap.parse_args()

    if args.no_color or not sys.stdout.isatty():
        C.enabled = False

    aps, stations = parse_csv(args.csv)
    print(C.dim(f"{len(aps)} APs · {len(stations)} stations - {args.csv}"))

    show_both = not (args.capr or args.cpg)
    if args.capr or show_both:
        print_capr(aps, stations)
    if args.cpg or show_both:
        print_cpg(aps, stations)


if __name__ == "__main__":
    main()
