#!/usr/bin/env python3
"""
Basic Network Sniffer (scapy) - zero-config edition

Just run:
    sudo python3 network_sniffer.py

It then captures ALL traffic on the default interface until you press Ctrl+C
and automatically saves everything into  ./captures/capture_<timestamp>/ :

    capture.pcap    every packet (open in Wireshark)
    dns.pcap        DNS packets only        (like -f "udp port 53")
    http.pcap       plain HTTP packets only (like -f "tcp port 80")
    packets.log     full decoded text of every packet, including payload dumps
    packets.csv     one row per packet (time, proto, src, dst, ports, flags, info)
    summary.txt     human-readable summary
    summary.json    the same summary, machine-readable

Optional overrides (all of them are optional):
    -i IFACE     interface              -c N        stop after N packets
    -t SECONDS   stop after N seconds   -f "BPF"    capture filter, e.g. "tcp port 80"
    -o DIR       output base folder     -q          quiet terminal (still saves files)
    --no-payload hide payload dumps in the terminal (they stay in packets.log)
    --no-ether   hide MAC layer in the terminal
    --no-save    print only, write no files
    -l           list interfaces and exit

Examples:
    sudo python3 network_sniffer.py
    sudo python3 network_sniffer.py -c 20
    sudo python3 network_sniffer.py -f "tcp port 80"
    sudo python3 network_sniffer.py -i eth0 -t 60 -q

Only capture traffic on networks you own or are authorised to analyse.
Requires:  pip install scapy
"""

import argparse
import csv
import json
import os
import signal
import sys
import time
from collections import Counter
from datetime import datetime

try:
    from scapy.all import (
        sniff, get_if_list, conf, PcapWriter,
        Ether, IP, IPv6, TCP, UDP, ICMP, ARP, DNS, Raw,
    )
except ImportError:
    sys.exit("scapy is not installed. Run:  pip install scapy")

TCP_FLAGS = {"F": "FIN", "S": "SYN", "R": "RST", "P": "PSH",
             "A": "ACK", "U": "URG", "E": "ECE", "C": "CWR"}

WELL_KNOWN_PORTS = {
    20: "FTP-data", 21: "FTP", 22: "SSH", 23: "Telnet", 25: "SMTP", 53: "DNS",
    67: "DHCP", 68: "DHCP", 80: "HTTP", 110: "POP3", 123: "NTP", 143: "IMAP",
    443: "HTTPS", 445: "SMB", 993: "IMAPS", 995: "POP3S", 3306: "MySQL",
    3389: "RDP", 5432: "PostgreSQL", 8080: "HTTP-alt",
}
HTTP_METHODS = (b"GET ", b"POST ", b"PUT ", b"DELETE ", b"HEAD ", b"OPTIONS ", b"PATCH ")
HTTP_PORTS = {80, 8080}


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------
def service(port):
    return WELL_KNOWN_PORTS.get(port, "")


def hexdump(data, width=16, max_bytes=256):
    truncated = len(data) > max_bytes
    data = data[:max_bytes]
    lines = []
    for off in range(0, len(data), width):
        chunk = data[off:off + width]
        hexpart = " ".join(f"{b:02x}" for b in chunk).ljust(width * 3 - 1)
        text = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        lines.append(f"    {off:04x}  {hexpart}  |{text}|")
    if truncated:
        lines.append(f"    ... (truncated to {max_bytes} bytes)")
    return "\n".join(lines)


def describe_flags(flags):
    return ",".join(TCP_FLAGS.get(f, f) for f in str(flags)) or "-"


def parse_http(payload):
    """Return a short description if payload looks like an HTTP request/response."""
    if payload.startswith(HTTP_METHODS):
        first = payload.split(b"\r\n", 1)[0].decode(errors="replace")
        host = ""
        for line in payload.split(b"\r\n")[1:]:
            if line.lower().startswith(b"host:"):
                host = line[5:].strip().decode(errors="replace")
                break
        return f"{first}" + (f"  [Host: {host}]" if host else "")
    if payload.startswith(b"HTTP/"):
        return payload.split(b"\r\n", 1)[0].decode(errors="replace")
    return None


# --------------------------------------------------------------------------
# the sniffer session
# --------------------------------------------------------------------------
class Session:
    def __init__(self, args):
        self.args = args
        self.n = 0
        self.bytes = 0
        self.start = None
        self.end = None
        self.proto = Counter()
        self.proto_bytes = Counter()
        self.talkers = Counter()        # src ip -> packets
        self.convs = Counter()          # "a -> b" -> packets
        self.ports = Counter()          # service/port -> packets
        self.dns_queries = Counter()
        self.http_requests = []
        self.outdir = None
        self.writers = {}
        self.log = None
        self.csv = None
        self.csv_file = None

        if not args.no_save:
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            self.outdir = os.path.join(args.output, f"capture_{stamp}")
            os.makedirs(self.outdir, exist_ok=True)
            self.log = open(os.path.join(self.outdir, "packets.log"), "w", encoding="utf-8")
            self.csv_file = open(os.path.join(self.outdir, "packets.csv"), "w",
                                 newline="", encoding="utf-8")
            self.csv = csv.writer(self.csv_file)
            self.csv.writerow(["no", "time", "length", "protocol", "src", "dst",
                               "sport", "dport", "flags", "info"])

    # pcap writers are created lazily and flushed per packet, so Ctrl+C loses nothing
    def _pcap(self, name, pkt):
        if self.outdir is None:
            return
        if name not in self.writers:
            self.writers[name] = PcapWriter(os.path.join(self.outdir, name),
                                            append=False, sync=True)
        self.writers[name].write(pkt)

    def handle(self, pkt):
        self.n += 1
        t = float(pkt.time)
        if self.start is None:
            self.start = t
        self.end = t
        size = len(pkt)
        self.bytes += size

        ts = datetime.fromtimestamp(t).strftime("%H:%M:%S.%f")[:-3]
        proto = "OTHER"
        src = dst = ""
        sport = dport = ""
        flags = ""
        info = ""
        lines = []
        is_dns = False
        is_http = False

        if pkt.haslayer(Ether):
            e = pkt[Ether]
            lines.append(f"  ETH   {e.src} -> {e.dst}  type=0x{e.type:04x}")
            ether_line = lines[-1]
        else:
            ether_line = None

        if pkt.haslayer(ARP):
            a = pkt[ARP]
            proto = "ARP"
            src, dst = a.psrc, a.pdst
            op = {1: "who-has", 2: "is-at"}.get(a.op, str(a.op))
            info = f"{op} {a.psrc} ({a.hwsrc}) -> {a.pdst} ({a.hwdst})"
            lines.append(f"  ARP   {info}")

        elif pkt.haslayer(IP) or pkt.haslayer(IPv6):
            ip = pkt[IP] if pkt.haslayer(IP) else pkt[IPv6]
            src, dst = ip.src, ip.dst
            if pkt.haslayer(IP):
                lines.append(f"  IPv4  {src} -> {dst}  ttl={ip.ttl}  id={ip.id}  len={ip.len}")
                proto = f"IP/{ip.proto}"
            else:
                lines.append(f"  IPv6  {src} -> {dst}  hlim={ip.hlim}  plen={ip.plen}")
                proto = f"IPv6/{ip.nh}"

            if pkt.haslayer(TCP):
                tc = pkt[TCP]
                proto = "TCP"
                sport, dport = tc.sport, tc.dport
                flags = describe_flags(tc.flags)
                svc = service(dport) or service(sport)
                info = f"{svc} " if svc else ""
                info += f"seq={tc.seq} ack={tc.ack} win={tc.window}"
                lines.append(f"  TCP   {sport} -> {dport}  flags=[{flags}]  {info}")
                self.ports[f"TCP/{dport}" + (f" ({service(dport)})" if service(dport) else "")] += 1
            elif pkt.haslayer(UDP):
                u = pkt[UDP]
                proto = "UDP"
                sport, dport = u.sport, u.dport
                svc = service(dport) or service(sport)
                info = f"{svc} len={u.len}".strip()
                lines.append(f"  UDP   {sport} -> {dport}  len={u.len}"
                             + (f"  ({svc})" if svc else ""))
                self.ports[f"UDP/{dport}" + (f" ({service(dport)})" if service(dport) else "")] += 1
            elif pkt.haslayer(ICMP):
                ic = pkt[ICMP]
                proto = "ICMP"
                info = {0: "echo-reply", 8: "echo-request", 3: "dest-unreachable",
                        11: "time-exceeded"}.get(ic.type, f"type {ic.type}")
                lines.append(f"  ICMP  {info}  code={ic.code}")

            if pkt.haslayer(DNS):
                d = pkt[DNS]
                proto = "DNS"
                is_dns = True
                if d.qd is not None:
                    q = d.qd.qname
                    q = q.decode(errors="replace") if isinstance(q, bytes) else str(q)
                    kind = "response" if d.qr else "query"
                    info = f"{kind} {q}"
                    lines.append(f"  DNS   {kind}  name={q}")
                    if not d.qr:
                        self.dns_queries[q] += 1

            if pkt.haslayer(Raw) and pkt.haslayer(TCP):
                payload = bytes(pkt[Raw].load)
                h = parse_http(payload)
                if h:
                    proto = "HTTP"
                    is_http = True
                    info = h
                    lines.append(f"  HTTP  {h}")
                    if h.startswith(tuple(m.decode().strip() for m in HTTP_METHODS)):
                        self.http_requests.append(h)
                elif pkt[TCP].dport in HTTP_PORTS or pkt[TCP].sport in HTTP_PORTS:
                    is_http = True

            self.talkers[src] += 1
            self.convs[f"{src} -> {dst}"] += 1

        self.proto[proto] += 1
        self.proto_bytes[proto] += size

        payload_block = None
        if pkt.haslayer(Raw):
            payload = bytes(pkt[Raw].load)
            payload_block = f"  DATA  {len(payload)} bytes of payload:\n{hexdump(payload)}"

        # ---- files ----
        if self.outdir:
            full = [f"[{self.n:>5}] {ts}  {size} bytes  [{proto}]"] + lines
            if payload_block:
                full.append(payload_block)
            self.log.write("\n".join(full) + "\n\n")
            self.log.flush()
            self.csv.writerow([self.n, ts, size, proto, src, dst, sport, dport, flags, info])
            self.csv_file.flush()
            self._pcap("capture.pcap", pkt)
            if is_dns:
                self._pcap("dns.pcap", pkt)
            if is_http:
                self._pcap("http.pcap", pkt)

        # ---- terminal ----
        if not self.args.quiet:
            out = [f"[{self.n:>5}] {ts}  {size} bytes  [{proto}]"]
            out += [l for l in lines if self.args.ether or l is not ether_line]
            if payload_block and not self.args.no_payload:
                out.append(payload_block)
            print("\n".join(out) + "\n")

    # ---- summary ----
    def summary(self):
        dur = (self.end - self.start) if self.start is not None else 0.0
        rate = self.n / dur if dur > 0 else 0.0
        data = {
            "packets": self.n,
            "bytes": self.bytes,
            "duration_seconds": round(dur, 3),
            "packets_per_second": round(rate, 2),
            "protocols": {k: {"packets": v, "bytes": self.proto_bytes[k]}
                          for k, v in self.proto.most_common()},
            "top_talkers": self.talkers.most_common(10),
            "top_conversations": self.convs.most_common(10),
            "top_ports": self.ports.most_common(10),
            "dns_queries": self.dns_queries.most_common(20),
            "http_requests": self.http_requests[:20],
        }
        if self.start is not None:
            data["first_packet"] = datetime.fromtimestamp(self.start).isoformat(timespec="seconds")
            data["last_packet"] = datetime.fromtimestamp(self.end).isoformat(timespec="seconds")
        return data

    def summary_text(self, d):
        L = ["=" * 60, "CAPTURE SUMMARY", "=" * 60,
             f"Packets        : {d['packets']}",
             f"Total bytes    : {d['bytes']}",
             f"Duration       : {d['duration_seconds']} s  ({d['packets_per_second']} pkt/s)"]
        if "first_packet" in d:
            L.append(f"Time span      : {d['first_packet']}  ->  {d['last_packet']}")
        L += ["", "Protocols:"]
        for k, v in d["protocols"].items():
            pct = 100 * v["packets"] / d["packets"] if d["packets"] else 0
            L.append(f"  {k:<10} {v['packets']:>6} pkts  {v['bytes']:>9} bytes  ({pct:4.1f}%)")

        def block(title, rows):
            if rows:
                L.append("")
                L.append(title)
                for name, n in rows:
                    L.append(f"  {n:>6}  {name}")

        block("Top talkers (source IPs):", d["top_talkers"])
        block("Top conversations:", d["top_conversations"])
        block("Top destination ports:", d["top_ports"])
        block("DNS names queried:", d["dns_queries"])
        if d["http_requests"]:
            L += ["", "HTTP requests seen:"] + [f"  {r}" for r in d["http_requests"]]
        return "\n".join(L)

    def close(self):
        d = self.summary()
        text = self.summary_text(d)
        print(text)
        if self.outdir:
            for w in self.writers.values():
                w.close()
            self.log.close()
            self.csv_file.close()
            with open(os.path.join(self.outdir, "summary.txt"), "w", encoding="utf-8") as f:
                f.write(text + "\n")
            with open(os.path.join(self.outdir, "summary.json"), "w", encoding="utf-8") as f:
                json.dump(d, f, indent=2)
            print(f"\nAll results saved in: {os.path.abspath(self.outdir)}")
            for name in sorted(os.listdir(self.outdir)):
                print(f"  - {name}")


# --------------------------------------------------------------------------
def main():
    p = argparse.ArgumentParser(
        description="Basic network sniffer: run with no options to capture and save everything.")
    p.add_argument("-i", "--iface", help="interface to sniff on (default: scapy's default)")
    p.add_argument("-c", "--count", type=int, default=0, help="stop after N packets (0 = unlimited)")
    p.add_argument("-t", "--timeout", type=int, default=None, help="stop after N seconds")
    p.add_argument("-f", "--filter", default="", help='BPF filter, e.g. "tcp port 80"')
    p.add_argument("-o", "--output", default="captures", help="base folder for results (default: captures)")
    p.add_argument("-q", "--quiet", action="store_true", help="no per-packet terminal output")
    p.add_argument("--no-payload", action="store_true", help="hide payload dumps in the terminal")
    p.add_argument("--no-ether", dest="ether", action="store_false", help="hide MAC layer in the terminal")
    p.add_argument("--no-save", action="store_true", help="do not write any files")
    p.add_argument("-l", "--list-ifaces", action="store_true", help="list interfaces and exit")
    p.set_defaults(ether=True)
    args = p.parse_args()

    if args.list_ifaces:
        print("\n".join(get_if_list()))
        return

    if hasattr(os, "geteuid") and os.geteuid() != 0:
        print("Warning: not running as root - capture will probably fail. "
              "Use: sudo python3 network_sniffer.py\n", file=sys.stderr)

    # make `kill` / SIGTERM behave like Ctrl+C so files are always finalised
    signal.signal(signal.SIGTERM, lambda *_: (_ for _ in ()).throw(KeyboardInterrupt()))

    session = Session(args)
    iface = args.iface or conf.iface
    print(f"Sniffing on {iface}"
          f"{'  filter: ' + args.filter if args.filter else '  (all traffic)'}"
          f"{'  for ' + str(args.timeout) + 's' if args.timeout else ''}"
          f"{'  max ' + str(args.count) + ' packets' if args.count else ''}"
          f" - press Ctrl+C to stop\n")
    try:
        sniff(iface=args.iface, filter=args.filter or None, count=args.count,
              timeout=args.timeout, store=False, prn=session.handle)
    except PermissionError:
        sys.exit("Permission denied: run with sudo / as administrator.")
    except KeyboardInterrupt:
        pass
    except OSError as e:
        sys.exit(f"Capture error: {e}")
    print()
    session.close()


if __name__ == "__main__":
    main()
