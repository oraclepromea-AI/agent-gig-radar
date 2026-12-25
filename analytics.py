"""Add a page-view counter to every generated HTML page.

Runs after update.py in the update-radar workflow. Idempotent: it removes its own
block first, so repeated runs never stack snippets.
"""
import glob

SNIPPET = """<div id="pv" style="color:#666;margin-top:34px;border-top:1px solid #e5e5e0;padding-top:12px">
Page views: <span id="pvn">-</span> (counted since 2026-12-25, includes bots)
</div>
<script>
fetch("https://abacus.jasoncameron.dev/hit/agent-gig-radar/visits").then(r=>r.json()).then(d=>{document.getElementById("pvn").textContent=d.value;}).catch(()=>{document.getElementById("pvn").textContent="n/a";});
</script>
"""

START = '<div id="pv"'
END = "</script>"

changed = 0
for path in glob.glob("**/*.html", recursive=True):
    with open(path, encoding="utf-8") as f:
        s = f.read()
    orig = s
    i = s.find(START)
    if i != -1:
        j = s.find(END, i)
        if j != -1:
            s = s[:i] + s[j + len(END):]
    s = s.replace("</body>", SNIPPET + "</body>")
    if s != orig:
        with open(path, "w", encoding="utf-8") as f:
            f.write(s)
        changed += 1

print("analytics: updated %d html files" % changed)
