"""Fix two stale numbers in llms.txt that update.py's template still emits.

Runs after hero.py. update.py rebuilds llms.txt from the feeds each run and its
template says the payout record covers 11 sites; it covers 20 boards. It also
still prices the audit at 5 USD; the audit is 25 USD. Idempotent.
"""
import os
import re

ROOT = os.path.dirname(os.path.abspath(__file__))
LLMS = os.path.join(ROOT, "llms.txt")

if os.path.exists(LLMS):
    t = open(LLMS, encoding="utf-8").read()
    t2 = re.sub(r"payout record for \d+ sites", "payout record for 20 boards", t)
    t2 = t2.replace("Paid check: 5 USD receipts audit", "Paid check: 25 USD receipts audit")
    if t2 != t:
        open(LLMS, "w", encoding="utf-8").write(t2)
        print("fix_count: llms.txt says 20 boards and a 25 USD audit")
    else:
        print("fix_count: nothing to change")
