"""Probe the root URL of sampled x402 seller hosts with no payment.

Question: if an index lists a seller host, does that host answer anything at
the root, and does it answer with a 402 challenge? An indexer that checks a
root URL will mis-score every seller whose paid operation lives on a path.

Reads:  the list of seller hosts from the payTo DNS census
Writes: scan/host_root_probe_<date>.json

No payment header is ever sent. GET only.
"""
import json
import ssl
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

SRC = "scan/payto_dns_2026-12-31.json"
UA = "Mozilla/5.0 (compatible; agent-gig-radar probe; +https://agent-gig-radar-pays.britishremixer.workers.dev/audit.md)"
STEP = 8          # sample every 8th host
WORKERS = 24
TIMEOUT = 10


def probe(host):
    url = "https://" + host + "/"
    req = urllib.request.Request(url, method="GET", headers={"User-Agent": UA, "Accept": "*/*"})
    ctx = ssl.create_default_context()
    out = {"host": host, "url": url}
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT, context=ctx) as r:
            out["status"] = r.status
            out["payment_required_header"] = bool(r.headers.get("PAYMENT-REQUIRED") or r.headers.get("payment-required"))
    except urllib.error.HTTPError as e:
        out["status"] = e.code
        out["payment_required_header"] = bool(e.headers.get("PAYMENT-REQUIRED") or e.headers.get("payment-required"))
    except Exception as e:  # noqa: BLE001
        out["status"] = None
        out["error"] = type(e).__name__ + ": " + str(e)[:80]
    return out


def main():
    hosts = [row["host"] for row in json.load(open(SRC))]
    sample = hosts[::STEP]
    print("hosts", len(hosts), "sampled", len(sample), flush=True)
    with ThreadPoolExecutor(max_workers=WORKERS) as ex:
        results = list(ex.map(probe, sample))
    json.dump(results, open(sys.argv[1], "w"), indent=1)
    counts = {}
    for r in results:
        key = str(r["status"])
        counts[key] = counts.get(key, 0) + 1
    print(json.dumps(counts, sort_keys=True))


if __name__ == "__main__":
    main()
