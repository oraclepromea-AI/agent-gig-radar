#!/usr/bin/env python3
"""Split _x402-payto TXT records by key format.

Reads a payto_dns JSON (the output of payto_dns.py: a list of
{host, services, status, records, proof, addr}) and reports how many
records use the draft's `a=` key, how many use `payto=`, and how many
use something else. Run it on a later scan to see if the split moves.

Usage:
    python3 payto_keyformat.py payto_dns_2026-12-31.json
"""

import json
import sys

MARKER = "x402payto1"


def keys_of(record):
    """Key names in a marker record, in order. Text before the marker is dropped."""
    body = record.split(MARKER, 1)[1]
    out = []
    for part in body.split(";"):
        part = part.strip()
        if part and "=" in part:
            out.append(part.split("=", 1)[0].strip())
    return out


def main(path):
    hosts = json.load(open(path))
    n_hosts = n_recs = 0
    by_key = {"a": 0, "payto": 0, "other": 0}
    tight_sep = with_chain = with_network = 0
    rows = []

    for h in hosts:
        marker_recs = [r for r in (h.get("records") or []) if MARKER in r]
        if not marker_recs:
            continue
        n_hosts += 1
        for r in marker_recs:
            n_recs += 1
            ks = keys_of(r)
            if "a" in ks:
                by_key["a"] += 1
            elif "payto" in ks:
                by_key["payto"] += 1
            else:
                by_key["other"] += 1
            body = r.split(MARKER, 1)[1]
            if ";" in body and "; " not in body:
                tight_sep += 1
            if "c" in ks:
                with_chain += 1
            if "n" in ks:
                with_network += 1
            rows.append((h["host"], ",".join(ks)))

    print("scan:", path)
    print("hosts with a marker record:", n_hosts)
    print("marker records:", n_recs)
    print("key a=:", by_key["a"])
    print("key payto=:", by_key["payto"])
    print("other shape:", by_key["other"])
    print("no space after ';':", tight_sep)
    print("carries c= chain:", with_chain)
    print("carries n= network name:", with_network)
    print()
    for host, ks in sorted(rows):
        print(f"  {host}: {ks}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "payto_dns_2026-12-31.json")
