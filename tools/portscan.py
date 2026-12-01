#!/usr/bin/env python3
"""Offene Ports im eigenen Netz mit nmap ermitteln und an Home Assistant melden.

Die Karte (Browser) kann selbst keine Ports scannen. Dieses Skript läuft deshalb unsichtbar im Hintergrund
auf einem Rechner in deinem Netz (z. B. Raspberry Pi, NAS, Server) und schreibt das Ergebnis in einen
Home-Assistant-Sensor. Die Karte zeigt es im Detailfenster eines Geräts unter "Offene Ports".

Voraussetzungen: Python 3.8+ und nmap (ohne Root-Rechte, es wird ein einfacher TCP-Connect-Scan benutzt).

Beispiel:
  python3 portscan.py --targets 192.168.3.0/24 192.168.4.0/24 \\
      --ha-url http://192.168.4.50:8123 --token-file /etc/netzwerk-portscan.token

Scannen Sie nur Netze, für die Sie verantwortlich sind. Aus Sicherheitsgründen werden nur private
Adressbereiche akzeptiert, außer Sie geben --allow-public ausdrücklich an.
"""
import argparse
import datetime
import ipaddress
import json
import os
import shutil
import ssl
import subprocess
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET


def parse_args():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--targets", nargs="*", default=[], help="Netze oder Adressen, z. B. 192.168.4.0/24 192.168.4.10")
    p.add_argument("--targets-file", help="Datei mit einem Ziel pro Zeile (# beginnt einen Kommentar)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("--top-ports", type=int, default=100, help="die häufigsten N Ports prüfen (Standard 100)")
    g.add_argument("--ports", help="feste Portliste, z. B. 22,80,443,445,8123 oder 1-1024")
    p.add_argument("--timing", type=int, default=3, choices=range(0, 6), help="nmap-Tempo 0-5 (Standard 3)")
    p.add_argument("--host-timeout", default="60s", help="Zeitlimit je Gerät (Standard 60s)")
    p.add_argument("--assume-up", action="store_true", help="alle Adressen scannen, auch wenn sie nicht auf Ping antworten (langsam)")
    p.add_argument("--allow-public", action="store_true", help="auch öffentliche Adressen zulassen (nicht empfohlen)")
    p.add_argument("--ha-url", help="Adresse von Home Assistant, z. B. http://192.168.4.50:8123")
    p.add_argument("--token", help="Langzeit-Zugriffstoken (besser: --token-file oder Umgebungsvariable HA_TOKEN)")
    p.add_argument("--token-file", help="Datei, die nur das Token enthält")
    p.add_argument("--entity", default="sensor.netzwerk_ports", help="Name des Sensors (Standard sensor.netzwerk_ports)")
    p.add_argument("--insecure", action="store_true", help="Zertifikat von Home Assistant nicht prüfen")
    p.add_argument("--out", help="Ergebnis zusätzlich als JSON-Datei speichern")
    p.add_argument("--dry-run", action="store_true", help="nur scannen und ausgeben, nichts an Home Assistant senden")
    return p.parse_args()


def load_targets(args):
    raw = list(args.targets)
    if args.targets_file:
        with open(args.targets_file, encoding="utf-8") as f:
            for line in f:
                line = line.split("#", 1)[0].strip()
                if line:
                    raw.append(line)
    if not raw:
        sys.exit("Keine Ziele angegeben (--targets oder --targets-file).")
    nets = []
    for t in raw:
        try:
            net = ipaddress.ip_network(t, strict=False)
        except ValueError:
            sys.exit(f"Ungültiges Ziel: {t} (erlaubt sind Adressen und Netze, keine Namen)")
        if not args.allow_public and not (net.is_private or net.is_link_local):
            sys.exit(f"{t} ist keine private Adresse. Mit --allow-public ausdrücklich erlauben, falls gewollt.")
        nets.append(str(net))
    return nets


def run_nmap(args, targets):
    exe = shutil.which("nmap")
    if not exe:
        sys.exit("nmap wurde nicht gefunden. Installieren, z. B. mit 'apt install nmap' oder 'apk add nmap'.")
    cmd = [exe, "-sT", "--open", f"-T{args.timing}", "--host-timeout", args.host_timeout, "-oX", "-"]
    cmd += ["-p", args.ports] if args.ports else ["--top-ports", str(args.top_ports)]
    if args.assume_up:
        cmd.append("-Pn")
    cmd += targets
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0 and not res.stdout.strip():
        sys.exit(f"nmap-Fehler: {res.stderr.strip() or res.returncode}")
    return res.stdout


def parse_xml(xml_text):
    hosts = {}
    root = ET.fromstring(xml_text)
    for h in root.findall("host"):
        status = h.find("status")
        if status is not None and status.get("state") != "up":
            continue
        ip = None
        for a in h.findall("address"):
            if a.get("addrtype") == "ipv4":
                ip = a.get("addr")
        if not ip:
            continue
        ports = []
        for p in h.findall("./ports/port"):
            st = p.find("state")
            if st is None or st.get("state") != "open":
                continue
            svc = p.find("service")
            ports.append([int(p.get("portid")), p.get("protocol", "tcp"), (svc.get("name") if svc is not None else "") or ""])
        ports.sort()
        hosts[ip] = ports
    return hosts


def publish(args, payload):
    token = args.token or os.environ.get("HA_TOKEN")
    if not token and args.token_file:
        with open(args.token_file, encoding="utf-8") as f:
            token = f.read().strip()
    if not token:
        sys.exit("Kein Token angegeben (--token-file, --token oder HA_TOKEN).")
    url = args.ha_url.rstrip("/") + "/api/states/" + args.entity
    body = json.dumps(
        {
            "state": str(len(payload["hosts"])),
            "attributes": {
                "friendly_name": "Netzwerk Portscan",
                "icon": "mdi:radar",
                "unit_of_measurement": "Geräte",
                "scanned_at": payload["scanned_at"],
                "hosts": payload["hosts"],
            },
        }
    ).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"})
    ctx = ssl._create_unverified_context() if args.insecure else None
    try:
        with urllib.request.urlopen(req, timeout=30, context=ctx) as r:
            return r.status
    except urllib.error.HTTPError as e:
        sys.exit(f"Home Assistant antwortete mit {e.code}: {e.read().decode('utf-8', 'replace')[:200]}")
    except urllib.error.URLError as e:
        sys.exit(f"Home Assistant nicht erreichbar: {e.reason}")


def main():
    args = parse_args()
    targets = load_targets(args)
    hosts = parse_xml(run_nmap(args, targets))
    payload = {"scanned_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "hosts": hosts}
    open_total = sum(len(v) for v in hosts.values())
    print(f"{len(hosts)} Geräte gefunden, {open_total} offene Ports", file=sys.stderr)
    if args.out:
        with open(args.out, "w", encoding="utf-8") as f:
            json.dump(payload, f, ensure_ascii=False, indent=1)
    if args.dry_run or not args.ha_url:
        print(json.dumps(payload, ensure_ascii=False, indent=1))
        return
    status = publish(args, payload)
    print(f"An {args.entity} gesendet (HTTP {status}).", file=sys.stderr)


if __name__ == "__main__":
    main()
