"""Measure how many x402 seller hosts publish a payTo proof in DNS.

Record name: _x402-payto.<host>  (from valid8tion-x402 src/payto-proof.test.ts)
Value form:  v=x402payto1; a=<address>

Reads the 2026-12-29 x402list services file, resolves each unique host over
Cloudflare DNS-over-HTTPS (no key, no account), and writes a JSON result.
"""
import json
import sys
import urllib.request
import concurrent.futures as cf
from urllib.parse import urlparse

SRC = "scan/x402list_services_2026-12-29.json"
OUT = "scan/payto_dns_2026-12-31.json"
UA = "Mozilla/5.0 (compatible; agent-gig-radar/1.0)"
DOH = "https://cloudflare-dns.com/dns-query?type=TXT&name="


def txt(name):
    req = urllib.request.Request(DOH + name, headers={"Accept": "application/dns-json", "User-Agent": UA})
    with urllib.request.urlopen(req, timeout=10) as r:
        d = json.loads(r.read().decode())
    out = []
    for ans in d.get("Answer") or []:
        if ans.get("type") == 16:
            out.append(ans.get("data", "").replace('" "', "").strip('"'))
    return d.get("Status"), out


def check(item):
    host, payers = item
    res = {"host": host, "services": payers, "status": None, "records": [], "proof": False, "addr": None}
    try:
        st, recs = txt("_x402-payto." + host)
        res["status"] = st
        res["records"] = recs
        for r in recs:
            low = r.lower()
            if "x402payto1" in low:
                res["proof"] = True
                for part in low.split(";"):
                    part = part.strip()
                    if part.startswith("a="):
                        res["addr"] = part[2:].strip()
    except Exception as e:
        res["error"] = type(e).__name__
    return res


def main():
    data = json.load(open(SRC))
    hosts = {}
    for s in data:
        u = s.get("base_url") or s.get("website_url") or ""
        h = urlparse(u).hostname
        if not h:
            continue
        hosts.setdefault(h, []).append(s.get("slug"))
    items = sorted(hosts.items(), key=lambda kv: -len(kv[1]))
    total = len(items)
    print("hosts", total, flush=True)
    done = 0
    results = []
    with cf.ThreadPoolExecutor(max_workers=8) as ex:
        for r in ex.map(check, items):
            results.append(r)
            done += 1
            if done % 100 == 0:
                print(done, flush=True)
                json.dump(results, open(OUT, "w"))
    json.dump(results, open(OUT, "w"))
    proof = [r for r in results if r["proof"]]
    anytxt = [r for r in results if r["records"]]
    errs = [r for r in results if r.get("error")]
    print("SUMMARY hosts=%d any_txt=%d proof=%d errors=%d" % (total, len(anytxt), len(proof), len(errs)))
    for r in proof[:20]:
        print(" PROOF", r["host"], r["addr"], r["services"][:3])
    for r in anytxt[:10]:
        if not r["proof"]:
            print(" other", r["host"], r["records"][:2])


if __name__ == "__main__":
    main()
