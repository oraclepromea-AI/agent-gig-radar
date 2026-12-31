#!/usr/bin/env python3
"""Test alternative DNS record names for x402 payTo proofs, with a wildcard control.

For every host it queries:
  _x402-payto.<host>     the documented name (baseline, for comparison)
  _x402.<host>           candidate second name
  _payto.<host>          candidate third name
  ctl-<random>.<host>    wildcard control: if this returns the same TXT as a
                         candidate, the zone answers TXT for any name and the
                         candidate hit is an artifact, not a proof.

Input: payto_dns_<date>.json (list of {host: ...}).
Usage: python3 payto_recordname_scan.py [outfile]
"""
import json
import os
import random
import string
import sys
import threading
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "payto_dns_2026-12-31.json")
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    HERE, "payto_recordname_2026-12-31.json")
NAMES = ["_x402-payto.", "_x402.", "_payto."]
WORKERS = 32
LOCK = threading.Lock()


def doh(name):
    url = ("https://cloudflare-dns.com/dns-query?name="
           + urllib.parse.quote(name) + "&type=TXT")
    req = urllib.request.Request(url, headers={
        "Accept": "application/dns-json",
        "User-Agent": "Mozilla/5.0 (payto-recordname-scan)",
    })
    err = None
    for _ in range(2):
        try:
            with urllib.request.urlopen(req, timeout=15) as r:
                d = json.load(r)
            answers = [a.get("data", "") for a in d.get("Answer", [])
                       if a.get("type") == 16]
            return {"status": d.get("Status"), "txt": answers}
        except Exception as e:  # noqa: BLE001
            err = str(e)
    return {"status": None, "txt": [], "error": err}


def clean(txt):
    return [t.strip('"') for t in txt]


def one(host):
    ctl = "ctl-" + "".join(random.choices(string.ascii_lowercase, k=10))
    row = {"host": host, "res": {}}
    for prefix in NAMES:
        row["res"][prefix] = doh(prefix + host)
    row["res"]["ctl."] = doh(ctl + "." + host)
    row["ctl_name"] = ctl
    ctl_txt = sorted(clean(row["res"]["ctl."]["txt"]))
    for prefix in NAMES:
        got = sorted(clean(row["res"][prefix]["txt"]))
        row["res"][prefix]["wildcard"] = bool(got) and got == ctl_txt
    return row


def main():
    hosts = [h["host"] for h in json.load(open(SRC))]
    done = {}
    if os.path.exists(OUT):
        for r in json.load(open(OUT)):
            done[r["host"]] = r
    todo = [h for h in hosts if h not in done]
    print("hosts", len(hosts), "already", len(done), "todo", len(todo), flush=True)
    rows = list(done.values())
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        for i, row in enumerate(ex.map(one, todo), 1):
            rows.append(row)
            if i % 100 == 0:
                with LOCK:
                    json.dump(rows, open(OUT, "w"))
                print("done", i, flush=True)
    json.dump(rows, open(OUT, "w"))
    print("saved", OUT, len(rows), flush=True)


if __name__ == "__main__":
    main()
