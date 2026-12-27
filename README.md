# airgraphCLI

A terminal replacement for [airgraph-ng](https://github.com/aircrack-ng/aircrack-ng) — the same two views, printed as text in your shell instead of a PNG.

It reads an **airodump-ng CSV** and shows:

- **CAPR** — *Client-AP Relationship*: which clients are associated to which access point (plus a list of APs with no associated client).
- **CPG** — *Client Probe Graph*: which SSIDs each client is probing for (probes matching a seen AP are flagged).

No graphviz, no image viewer — just pipe-friendly text. Single file, Python 3 standard library only.

## Install

One-liner (downloads and installs the `airgraphCLI` command into `~/.local/bin`):

```bash
curl -fsSL https://raw.githubusercontent.com/vietsou/airgraphcli/main/install.sh | bash
```

Or from a clone:

```bash
git clone https://github.com/vietsou/airgraphcli.git
cd airgraphcli
./install.sh
```

If `~/.local/bin` is not on your `PATH`, the installer tells you what to add.

## Usage

```
airgraphCLI CSV [--capr] [--cpg] [--no-color]
```

| Option | Effect |
|---|---|
| *(none)* | show both CAPR and CPG |
| `--capr` | CAPR only |
| `--cpg` | CPG only |
| `--no-color` | disable colored output (auto-disabled when piped) |
| `-h`, `--help` | show help |
| `-V`, `--version` | show version |

## Tutorial

1. Capture with airodump-ng (writes `mycap-01.csv`, among other files):

   ```bash
   sudo airmon-ng start wlan0
   sudo airodump-ng -w mycap --output-format pcap,csv wlan0mon
   ```

   Let it run, then stop with `Ctrl+C`.

2. Render the relationships:

   ```bash
   airgraphCLI mycap-01.csv
   ```

3. Try the bundled example:

   ```bash
   airgraphCLI examples/sample-01.csv
   ```

   ```
   3 APs · 4 stations - examples/sample-01.csv
   === CAPR - Client-AP Relationship ===

   AP 00:11:22:33:44:01  HomeNet  [ch 1 / WPA2]
     └─ AA:BB:CC:00:00:11  -44 dBm

   AP 00:11:22:33:44:02  Office-5G  [ch 6 / WPA2]
     └─ AA:BB:CC:00:00:12  -58 dBm

   APs with no associated client:
     · 00:11:22:33:44:03  <hidden>

   === CPG - Client Probe Graph ===

   CLIENT AA:BB:CC:00:00:13  -30 dBm
     ├─ CoffeeShop
     ├─ HomeNet (AP present)
     └─ Airport_Free
   ```

## Notes

- Input is the airodump-ng **CSV**, not the `.cap`/pcap.
- Untrusted SSIDs are sanitized: control characters and ANSI escapes are stripped so a rogue SSID cannot tamper with your terminal.
- An ESSID containing a comma is parsed whole (not truncated). For a *client probe* that contains a comma, the airodump CSV format is inherently ambiguous — read the `.cap` if you need certainty.

## License

MIT
