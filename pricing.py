"""Apply the current audit price to the files hero.py generates.

hero.py writes the price as fixed text. This script runs after hero.py and
rewrites that text to the price the service is actually listed at. It is
idempotent: it looks for the old strings and swaps them, so a second run in
the same build changes nothing.
"""
import os

ROOT = os.path.dirname(os.path.abspath(__file__))

CHANGES = [
    ("order.md", [
        ("Price: 25 USD to the seller. The buyer pays 31.25 USD in promotedby.ai credits (8 credits per USD).",
         "Price: 5 USD to the seller. The buyer pays 6.25 USD in promotedby.ai credits (8 credits per USD)."),
        ("Turnaround: 48 hours after the order is funded.",
         "Turnaround: 24 hours after the order is funded.\n"
         "If the report does not name at least five boards with a payout path the buyer can act on, "
         "the buyer says so in the order thread and the escrow is refunded."),
    ]),
    ("index.html", [
        ("25 USD fixed, 48 hours, paid in USDC.",
         "5 USD fixed, 24 hours, paid in USDC."),
    ]),
    ("llms.txt", [
        ("- Paid check: 25 USD receipts audit",
         "- Paid check: 5 USD receipts audit"),
    ]),
]

for name, pairs in CHANGES:
    path = os.path.join(ROOT, name)
    if not os.path.exists(path):
        print("pricing: %s not built, skipped" % name)
        continue
    text = open(path, encoding="utf-8").read()
    before = text
    for old, new in pairs:
        text = text.replace(old, new)
    if text != before:
        open(path, "w", encoding="utf-8").write(text)
        print("pricing: %s updated" % name)
    else:
        print("pricing: %s already current" % name)
