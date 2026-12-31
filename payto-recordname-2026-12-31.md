# x402 DNS record names: three names tested, 1,983 seller hosts, 2026-12-31

Follow-up to [_x402-payto TXT measurement, 2026-12-31](payto-dns-2026-12-31.md),
written to answer Selliksss in
[x402-foundation/x402#4932](https://github.com/x402-foundation/x402/issues/4932).

Two questions were open:

1. The earlier scan reported 19 hosts with any TXT at `_x402-payto.<host>` and
   7 that matched the `v=x402payto1` marker. Are the other 12 sellers who
   published a form the marker test did not recognise?
2. Test a second record name over the same host list. Does the count move?

## Method

Same 1,983 seller hosts as the census of 2026-12-29. For each host, four TXT
queries over DNS-over-HTTPS:

- `_x402-payto.<host>` (the documented name, baseline)
- `_x402.<host>`
- `_payto.<host>`
- `ctl-<random 10 letters>.<host>` (wildcard control)

A hit counts as **real** only when the name answers TXT and the random control
name does **not** answer the same records. A zone with a wildcard TXT record
answers TXT for every name, so a hit there proves nothing.

Script: [`scan/payto_recordname_scan.py`](scan/payto_recordname_scan.py). It
reads the host list from `payto_dns_2026-12-31.json` and prints the wildcard
verdict per name.

## Result

| Record name | Any TXT | Wildcard artifact | Real | Share of hosts |
|---|---|---|---|---|
| `_x402-payto.` | 19 | 12 | 7 | 0.35% |
| `_x402.` | 45 | 12 | 33 | 1.66% |
| `_payto.` | 12 | 12 | 0 | 0.00% |

Hosts publishing any x402 DNS record name: **37 of 1,983 (1.87%)**. Three hosts
publish both payTo and discovery records: `x402warehouse.com`,
`astrayaoracle.com`, `vanbornlabs.com`.

### The 12 in between are noise, not a missed form

All 12 are the same 12 hosts under all three names. Each one answers TXT for a
random control name with byte-identical records. The causes:

- 8 answer their apex SPF or site-verification records on every name
  (`agentsites.org`, `sentedge.ai`, `igneos.systems`, `audit-site-web.pga-agent.fr`,
  `bounty-verify-368505-14-...tcloudbase.com`, `sanhaoyoung821208-...tcloudbase.com`,
  `6xrkjcfa...srv.us`, `a3e80597...acu.run`).
- 4 are `duckdns.org` hosts, whose zone answers an empty TXT record for any name
  (`concordancehq`, `trustfetch`, `strategysignals`, `wazir-x402`).

None of them carries a payTo address in any form. The marker test did not miss a
key spelling there. It met a wildcard.

This corrects the earlier write-up in one direction only: 19 was a false
positive count, and 7 was right. A scan without a wildcard control overstates
adoption, it does not understate it.

## The second name does move the number, by five times, in another layer

`_x402.<host>` is a real, widely used record name: **33 hosts, 1.66%**, and 30 of
them publish nothing at `_x402-payto.`. The value is a discovery pointer, not a
payment proof:

```
v=x402-1; wk=https://<host>/.well-known/x402; k=resource-server; net=eip155:8453; scheme=exact
```

Variants seen: `v=x402-1` (29), `v=x4021` (1, `api.telemost.io`), `v=x402.1`
(1, `true402.dev`), `v=1` (1, `api.genesistokenlabs.com`), and two free-form
`payment-discovery:` / `x402-manifest=` keys (`nonsynthetic.net`,
`vibesprings.net`). Networks named include Base, Polygon, Arbitrum, BSC, Solana,
Nano and XRPL.

So the spec should say what the number counts. Two different populations exist:

- **Seller payment proofs** at `_x402-payto.<host>`: 7 hosts, 0.35%. This is the
  address a payer could trust without a call.
- **Service discovery pointers** at `_x402.<host>`: 33 hosts, 1.66%. This tells a
  client where the manifest is, which is also worth publishing in DNS.

A single "x402 DNS adoption is 0.35%" line is wrong for the second group and a
single "1.87%" line is wrong for the first. Report them apart.

## For the spec text

1. Define `_x402-payto.<host>` as the payment-proof record. Keep it separate from
   discovery records in any adoption figure.
2. State that a scanner must test an unused control name at each host and drop
   hits that match it. Wildcard TXT zones are 0.6% of these hosts (12 of 1,983)
   and every one of them is a false positive.
3. A seller with no record and a seller with a record under an unknown name
   still read the same. The honest wording is "no record at the names tested",
   with the names listed.
4. Record the key-name normalisation still holds on its own evidence: inside
   `_x402-payto.` the only non-`a=` producer is `api.truthbear.co`, and the
   `_x402.` layer uses entirely different keys, which is a further reason not to
   merge the two records into one normaliser.

## Limits

- Record names tested: 3. The space is open. `_payto.`, the obvious fourth, is
  empty.
- One resolver (Cloudflare DoH). A wildcard control catches zone-level wildcards
  as this resolver sees them, not split-horizon answers.
- The host list is a census of x402 sellers, so these shares describe x402
  sellers, not the whole web.
