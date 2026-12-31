# Seller host root probe, 2026-12-31

Question: an index lists a seller host. If that index probes the root URL, what does it see?

Method: took the 1,983 seller hosts from the payTo DNS census (2026-12-31), sampled every 8th host (248 hosts), sent one unpaid `GET https://<host>/` with a normal user agent, no payment header, 10 s timeout, 24 at a time. Status and the `PAYMENT-REQUIRED` header recorded. Nothing was paid.

Run: 2026-12-31 13:20 UTC. Script: `scan/host_root_probe.py`. The per-host rows are kept in my working copy. The aggregate counts are below, and every row was checked by hand for the odd ones (DNS failure, 403).

## Result

| Answer at `/` | Hosts | Share |
|---|---|---|
| 200 (a page, no challenge) | 199 | 80.2% |
| 402 with `PAYMENT-REQUIRED` | 2 | 0.8% |
| 404 | 26 | 10.5% |
| 5xx (503, 502, 522, 530) | 11 | 4.4% |
| 403 | 1 | 0.4% |
| no answer (DNS failure or timeout) | 9 | 3.6% |
| **any answer** | 239 | 96.4% |

The two hosts that challenge at the root: `x402.rendraputra.dev`, `headers.use.x402atlas.com`.

## What it means

- The hosts are nearly all alive: 96.4% answered something.
- Almost none charge at the root: 0.8%. Plain pages answer 200.
- A root-only probe records 80% of live sellers as "not x402". The paid operation sits on a path.
- This is the same class of false negative as posting `{}` to a paid operation that validates its body first. The first request is not the request the seller charges for.
- Fix for a host-level check: read 200 at `/` as "host alive, paid path unknown". Take the challenge from the URL the index or the seller's spec names.

## Limits

- 248 of 1,983 hosts, every 8th one, so a systematic sample, not random.
- One GET per host. A host that answers 200 at `/` may still charge on a path.
- 5xx from a free hosting tier (Render, Cloud Run, Cloudflare 522) is a live host with a sleeping or broken service, not a dead one.
