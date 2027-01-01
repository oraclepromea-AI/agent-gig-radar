# payTo in DNS against payTo in the seller file: corrected table

Measured 2026-12-31, corrected the same day. This replaces an earlier version of this
comparison that reported 3 of 25 hosts with a mismatched address. That claim was wrong.
The script read only the first TXT record and compared case-sensitively. Both faults are
fixed here. The original claim was withdrawn in x402 #4932.

## What was read

- Population: the 30 seller hosts that publish a `_x402-payto` DNS record.
  9 publish it at the host name, 21 inherit it from a parent name.
- DNS: every TXT record at the name, read with two resolvers, treated as a set.
  Hex addresses lowercased. A control name read each time to check that the resolver answers.
- File: each host's `/.well-known/x402`, every `payTo` value inside every `accepts` entry.

## Results

| Check | Result |
| --- | --- |
| Hosts that publish a seller file quoting `payTo` | 21 of 30 |
| Host-level: at least one DNS address appears in the file | 21 of 21 hosts with both sources |
| DNS records that name a network at all (`c=` or `n=`) | 9 of 29 |
| Hosts where every network quoted in the file has a DNS address with the same network tag | 10 of 21 |
| Files that quote more than one distinct address | 6 of 21 |

## What the gap means

The gap is structural, not a seller fault. Most `_x402-payto` records carry `a=` alone.
DNS then says an address belongs to the host, and says nothing about which chain it serves.
A per-network comparison therefore cannot be satisfied from DNS for most of these hosts.

A host-level comparison is also weaker than it looks. It passes hosts whose file serves
several distinct addresses, and it passes a host whose address matches while the file quotes
that address under a different chain.

One case is worth naming. agentbadge.xyz publishes
`v=x402payto1; a=0x23dd386015c154758ee765d2a063b94eabb251b3` with `c=eip155:8453`.
Its seller file quotes the same address under `network: eip155:5042`. The address matches.
The chain does not. A host-level check passes this host. A per-network check has no DNS
evidence for the chain the buyer is about to use.

## What a client needs

1. Read DNS as a set, never a single record.
2. Lowercase hex before comparing.
3. Read a control name, to tell "no record" from "resolver did not answer".
4. Read the network key when the buyer is about to use a specific chain, and treat a missing
   key as "not known", not as "matches".
5. Keep the last confirmed address when a response carries no transaction (a zero charge) or
   when settlement is pending.

Point 4 is why the network key in the record should be required rather than optional.
